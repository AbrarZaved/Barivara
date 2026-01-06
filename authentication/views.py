from django.contrib.auth import authenticate
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q
from .decorators import owner_required
from barivara_management.models import home, RentalRequest
from django.db.models import Count, Avg, Sum

# Create your views here.
from .forms import LoginForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth import get_user_model
from .forms import UserRegisterForm, OwnerRegisterForm, ProfileUpdateForm
from django.contrib.auth.models import User

User = get_user_model()


def register_view(request):
    role = request.POST.get("role", "user")
    form = UserRegisterForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            data = form.cleaned_data

            # Create user
            user = User.objects.create_user(
                email=data["email"],
                password=data["password"],
                name=data["full_name"],
                user_type="customer" if role == "user" else "owner",
            )

            # Add address for user registration
            if role == "user" and "address" in data:
                user.address = data["address"]
                user.save()

            messages.success(request, "Registration successful! Please log in.")
            return redirect("login")

    else:
        form = UserRegisterForm()

    return render(request, "authentication/reg.html", {"form": form})


def login_view(request):
    form = LoginForm()

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            user = authenticate(request, username=email, password=password)
            print(user)
            if user:
                login(request, user)
                # Redirect based on user type
                if user.user_type == "owner":
                    return redirect("owner_dashboard")
                else:
                    return redirect("index")
            else:
                messages.error(request, "Invalid email or password")

    return render(request, "authentication/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("index")


@login_required
@login_required
def profile_view(request):
    """Display customer profile page - Customers only"""
    user = request.user

    # Redirect owners to their dashboard
    if user.user_type == "owner":
        messages.info(request, "Owner accounts use the dashboard instead of profile.")
        return redirect("owner_dashboard")

    # Get customer's rental requests
    rental_requests = RentalRequest.objects.filter(tenant=user).order_by(
        "-requested_date"
    )

    # Get user's chat messages (both sent and received) - only active ones
    from barivara_management.models import ChatMessage, Notification, Booking

    user_rental_requests = RentalRequest.objects.filter(
        Q(tenant=user) | Q(owner=user)
    ).distinct()

    # Get latest chat message for each rental request (only active chats)
    chat_conversations = []
    for rental_req in user_rental_requests:
        latest_message = (
            ChatMessage.objects.filter(rental_request=rental_req, is_active=True)
            .order_by("-timestamp")
            .first()
        )

        if latest_message:
            # Determine the other user in the conversation
            other_user = (
                rental_req.owner if user == rental_req.tenant else rental_req.tenant
            )

            # Count unread messages from the other user
            unread_count = ChatMessage.objects.filter(
                rental_request=rental_req,
                sender=other_user,
                is_read=False,
                is_active=True,
            ).count()

            chat_conversations.append(
                {
                    "rental_request": rental_req,
                    "other_user": other_user,
                    "latest_message": latest_message,
                    "unread_count": unread_count,
                }
            )

    # Sort conversations by latest message timestamp
    chat_conversations.sort(key=lambda x: x["latest_message"].timestamp, reverse=True)

    # Calculate total unread messages count
    total_unread_messages = sum(conv["unread_count"] for conv in chat_conversations)

    # Get booking history for customer with roommate information
    booking_history = (
        Booking.objects.filter(rental_request__tenant=user)
        .select_related("rental_request__property", "rental_request__owner")
        .order_by("-booking_date")
    )

    # Add approved roommate information to each booking
    from barivara_management.models import RoommatePost, RoommateApplication

    for booking in booking_history:
        # Check if there's a roommate post for this property by the current user
        roommate_post = RoommatePost.objects.filter(
            property=booking.rental_request.property, poster=user, is_active=True
        ).first()

        if roommate_post:
            # Get approved roommate applications for this post
            approved_roommates = RoommateApplication.objects.filter(
                roommate_post=roommate_post, status="approved"
            ).select_related("applicant")
            booking.approved_roommates = list(approved_roommates)
        else:
            # Check if user is an approved roommate on someone else's post
            user_application = (
                RoommateApplication.objects.filter(
                    roommate_post__property=booking.rental_request.property,
                    applicant=user,
                    status="approved",
                )
                .select_related("roommate_post__poster")
                .first()
            )

            if user_application:
                booking.is_roommate = True
                booking.original_poster = user_application.roommate_post.poster
                # Get other approved roommates
                other_roommates = (
                    RoommateApplication.objects.filter(
                        roommate_post=user_application.roommate_post, status="approved"
                    )
                    .exclude(applicant=user)
                    .select_related("applicant")
                )
                booking.other_roommates = list(other_roommates)
            else:
                booking.approved_roommates = []

    print(booking_history)

    # Get user's transaction history
    from barivara_management.models import Transaction

    transactions = (
        Transaction.objects.filter(payer=user)
        .select_related("property", "owner", "booking")
        .order_by("-created_at")
    )

    context = {
        "user": user,
        "rental_requests": rental_requests,
        "chat_conversations": chat_conversations,
        "booking_history": booking_history,
        "transactions": transactions,
        "total_unread_messages": total_unread_messages,
    }
    return render(request, "authentication/profile.html", context)


@login_required
def edit_profile_view(request):
    """Handle profile editing with profile picture support"""
    user = request.user

    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileUpdateForm(instance=user)

    context = {"user": user, "form": form}
    return render(request, "authentication/edit_profile.html", context)


@owner_required
def owner_dashboard(request):
    """
    Owner dashboard view - Complete feature set for property owners
    """
    from barivara_management.models import (
        home,
        RentalRequest,
        ChatMessage,
        Notification,
        Booking,
    )

    user = request.user

    # Get owner's properties
    user_properties = home.objects.filter(user=user)
    available_properties = user_properties.filter(is_available=True)

    # Calculate stats
    total_properties = user_properties.count()
    avg_price = user_properties.aggregate(avg_price=Avg("price"))["avg_price"] or 0
    total_revenue = user_properties.aggregate(total=Sum("price"))["total"] or 0

    # Get recent properties (last 5)
    recent_properties = user_properties.order_by("-id")[:5]

    # Get rental requests for owner's properties
    rental_requests = (
        RentalRequest.objects.filter(property__user=user)
        .select_related("property", "tenant")
        .order_by("-requested_date")[:10]
    )

    # Get pending rental requests count
    pending_requests_count = RentalRequest.objects.filter(
        property__user=user, status="pending"
    ).count()

    # Get chat conversations for owner
    owner_rental_requests = RentalRequest.objects.filter(property__user=user).distinct()
    chat_conversations = []

    for rental_req in owner_rental_requests:
        latest_message = (
            ChatMessage.objects.filter(rental_request=rental_req, is_active=True)
            .order_by("-timestamp")
            .first()
        )

        if latest_message:
            tenant = rental_req.tenant
            unread_count = ChatMessage.objects.filter(
                rental_request=rental_req,
                sender=tenant,
                is_read=False,
                is_active=True,
            ).count()

            chat_conversations.append(
                {
                    "rental_request": rental_req,
                    "other_user": tenant,
                    "latest_message": latest_message,
                    "unread_count": unread_count,
                }
            )

    # Sort by latest message
    chat_conversations.sort(key=lambda x: x["latest_message"].timestamp, reverse=True)
    chat_conversations = chat_conversations[:10]  # Limit to 10 most recent

    # Calculate total unread messages count for owner
    total_unread_messages = sum(conv["unread_count"] for conv in chat_conversations)

    # Get booking history for owner's properties
    booking_history = (
        Booking.objects.filter(rental_request__property__user=user)
        .select_related("rental_request__property", "rental_request__tenant")
        .order_by("-booking_date")[:10]
    )
    recent_rental_requests = RentalRequest.objects.filter(property__user=user).order_by(
        "-requested_date"
    )[:3]

    # Get owner's transaction history (payments received)
    from barivara_management.models import Transaction
    from superadmin.models import FeaturedProperty

    owner_transactions = (
        Transaction.objects.filter(owner=user)
        .select_related("property", "payer", "booking")
        .order_by("-created_at")
    )

    # Get featured properties IDs for this owner
    featured_property_ids = FeaturedProperty.objects.filter(
        owner=user, is_active=True, featured_until__gte=timezone.now()
    ).values_list("home_property_id", flat=True)
    context = {
        "recent_rental_requests": recent_rental_requests,
        "user": user,
        "user_properties": user_properties,
        "available_properties": available_properties,
        "recent_properties": recent_properties,
        "rental_requests": rental_requests,
        "pending_requests_count": pending_requests_count,
        "chat_conversations": chat_conversations,
        "booking_history": booking_history,
        "avg_price": avg_price,
        "total_revenue": total_revenue,
        "total_properties": total_properties,
        "owner_transactions": owner_transactions,
        "featured_property_ids": list(featured_property_ids),
        "total_unread_messages": total_unread_messages,
    }

    return render(request, "authentication/ownerDash.html", context)


@login_required
def dashboard_redirect(request):
    """
    Redirect users to appropriate dashboard based on user type
    """
    if request.user.user_type == "owner":
        return redirect("owner_dashboard")
    else:
        return redirect("profile")
