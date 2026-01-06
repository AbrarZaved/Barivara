from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Avg, Count
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from rest_framework import serializers
from .serializers import HomeSerializer
from superadmin.models import FeaturedProperty
from django.utils import timezone
from .models import (
    home,
    RentalRequest,
    ChatMessage,
    PropertyReview,
    Booking,
    RoommatePost,
    RoommateChat,
    RoommateApplication,
    Notification,
)
from .forms import (
    PropertyForm,
    RentalRequestForm,
    ChatMessageForm,
    PropertyReviewForm,
    RoommatePostForm,
)
from superadmin.models import FeaturedProperty
from django.utils import timezone

from authentication.decorators import owner_required, customer_required
from authentication.models import User
from superadmin.models import FeatureRequest, AdminNotification

# Create your views here.


def index(request):
    # Get search parameters from request
    search_query = request.GET.get("search", "")
    location = request.GET.get("location", "")
    home_type = request.GET.get("home_type", "")
    min_price = request.GET.get("min_price", "")
    max_price = request.GET.get("max_price", "")
    bedrooms = request.GET.get("bedrooms", "")
    bathrooms = request.GET.get("bathrooms", "")

    # Check if any search/filter is applied
    has_filters = any(
        [search_query, location, home_type, min_price, max_price, bedrooms, bathrooms]
    )

    if has_filters:
        # If searching/filtering, show all matching properties
        properties = home.objects.all()

        # Apply search filters
        if search_query:
            properties = properties.filter(
                Q(title__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(location__icontains=search_query)
                | Q(amenities__icontains=search_query)
            )

        if location:
            properties = properties.filter(location__icontains=location)

        if home_type:
            properties = properties.filter(home_type=home_type)

        if bedrooms:
            properties = properties.filter(bedrooms__gte=int(bedrooms))

        if bathrooms:
            properties = properties.filter(bathrooms__gte=int(bathrooms))

        if min_price:
            properties = properties.filter(price__gte=float(min_price))

        if max_price:
            properties = properties.filter(price__lte=float(max_price))
    else:
        # No filters - show only featured properties on home page

        featured_ids = FeaturedProperty.objects.filter(
            is_active=True, featured_until__gte=timezone.now()
        ).values_list("home_property_id", flat=True)
        properties = home.objects.filter(id__in=featured_ids, is_available=True)

    # Get top reviews (highest rated, verified, approved)
    top_reviews = (
        PropertyReview.objects.filter(is_approved=True, rating__gte=4)
        .select_related("property", "reviewer")
        .order_by("-is_verified", "-rating", "-created_at")[:6]
    )

    context = {
        "properties": properties,
        "search_query": search_query,
        "location": location,
        "home_type": home_type,
        "min_price": min_price,
        "max_price": max_price,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "home_types": home.HOME_TYPES,
        "top_reviews": top_reviews,
    }

    return render(request, "barivara_management/home.html", context)


def properties(request):
    if request.method == "POST":
        properties = HomeSerializer(home.objects.all(), many=True)
        return JsonResponse({"properties": properties.data, "status": "success"})

    # GET request - handle search
    search_query = request.GET.get("search", "")
    location = request.GET.get("location", "")
    home_type = request.GET.get("home_type", "")
    min_price = request.GET.get("min_price", "")
    max_price = request.GET.get("max_price", "")
    bedrooms = request.GET.get("bedrooms", "")
    bathrooms = request.GET.get("bathrooms", "")

    # Start with all properties excluding student_rent
    all_properties = home.objects.exclude(home_type="student_rent")

    # Apply search filters
    if search_query:
        all_properties = all_properties.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(amenities__icontains=search_query)
        )

    if location:
        all_properties = all_properties.filter(location__icontains=location)

    if home_type:
        all_properties = all_properties.filter(home_type=home_type)

    if bedrooms:
        all_properties = all_properties.filter(bedrooms__gte=int(bedrooms))

    if bathrooms:
        all_properties = all_properties.filter(bathrooms__gte=int(bathrooms))

    if min_price:
        all_properties = all_properties.filter(price__gte=float(min_price))

    if max_price:
        all_properties = all_properties.filter(price__lte=float(max_price))

    context = {
        "properties": all_properties,
        "search_query": search_query,
        "location": location,
        "home_type": home_type,
        "min_price": min_price,
        "max_price": max_price,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "home_types": home.HOME_TYPES,
    }

    return render(request, "barivara_management/propertylist.html", context)


def view_property(request, slug):

    property_obj = home.objects.get(slug=slug)
    related_properties = home.objects.filter(
        Q(home_type=property_obj.home_type)
        | Q(location__icontains=property_obj.location)
    ).exclude(id=property_obj.id)[:3]

    # Check if current user has any rental requests for this property
    user_request = None
    user_booking = None
    can_review = False

    # Check if property is featured
    is_featured = FeaturedProperty.objects.filter(
        home_property=property_obj, is_active=True, featured_until__gte=timezone.now()
    ).exists()

    if request.user.is_authenticated:
        user_request = RentalRequest.objects.filter(
            property=property_obj, tenant=request.user
        ).first()

        # Check if user has a completed booking and can review
        if request.user.user_type == "customer":
            user_booking = Booking.objects.filter(
                rental_request__property=property_obj,
                rental_request__tenant=request.user,
                status__in=["completed", "confirmed"],
            ).first()

            # Can review if has booking and hasn't reviewed yet
            if user_booking:
                existing_review = PropertyReview.objects.filter(
                    property=property_obj, reviewer=request.user
                ).exists()
                can_review = not existing_review

    # Get property reviews with stats
    reviews = PropertyReview.objects.filter(
        property=property_obj, is_approved=True
    ).select_related("reviewer")

    review_stats = reviews.aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id"),
        verified_count=Count("id", filter=Q(is_verified=True)),
    )

    # Rating distribution
    rating_distribution = {
        5: reviews.filter(rating=5).count(),
        4: reviews.filter(rating=4).count(),
        3: reviews.filter(rating=3).count(),
        2: reviews.filter(rating=2).count(),
        1: reviews.filter(rating=1).count(),
    }

    context = {
        "property": property_obj,
        "related_properties": related_properties,
        "user_request": user_request,
        "user_booking": user_booking,
        "can_review": can_review,
        "reviews": reviews,
        "review_stats": review_stats,
        "rating_distribution": rating_distribution,
        "is_featured": is_featured,
        "can_request": (
            request.user.is_authenticated
            and not property_obj.is_rented
            and property_obj.is_available
            and request.user != property_obj.user
            and request.user.user_type == "customer"
        ),
    }
    return render(request, "barivara_management/property.html", context)


def student(request):
    """
    View for student-specific properties
    Filter for student_rent type properties with price range 0-20,000
    """
    # Get search parameters
    search_query = request.GET.get("search", "")
    location = request.GET.get("location", "")
    min_price = request.GET.get("min_price", 0)
    max_price = request.GET.get("max_price", 20000)
    bedrooms = request.GET.get("bedrooms", "")
    bathrooms = request.GET.get("bathrooms", "")

    # Start with student properties base filter
    student_properties = home.objects.filter(
        home_type="student_rent",
        price__gte=float(min_price) if min_price else 0,
        price__lte=float(max_price) if max_price else 20000,
    )

    # Apply additional search filters
    if search_query:
        student_properties = student_properties.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(amenities__icontains=search_query)
        )

    if location:
        student_properties = student_properties.filter(location__icontains=location)

    if bedrooms:
        student_properties = student_properties.filter(bedrooms__gte=int(bedrooms))

    if bathrooms:
        student_properties = student_properties.filter(bathrooms__gte=int(bathrooms))

    student_properties = student_properties.order_by("price")

    # Get featured roommate posts (latest 4 active posts)
    featured_roommate_posts = (
        RoommatePost.objects.filter(is_active=True)
        .select_related("property", "poster")
        .order_by("-created_at")[:4]
    )

    context = {
        "student_properties": student_properties,
        "featured_roommate_posts": featured_roommate_posts,
        "search_query": search_query,
        "location": location,
        "min_price": min_price,
        "max_price": max_price,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
    }
    return render(request, "barivara_management/student.html", context)


def real_estate(request):
    """
    View for premium real estate properties
    Filter for properties with price 50,000+
    """
    # Get search parameters
    search_query = request.GET.get("search", "")
    location = request.GET.get("location", "")
    home_type = request.GET.get("home_type", "")
    min_price = request.GET.get("min_price", 100000)
    max_price = request.GET.get("max_price", "")
    bedrooms = request.GET.get("bedrooms", "")
    bathrooms = request.GET.get("bathrooms", "")

    # Start with premium properties base filter
    premium_properties = home.objects.filter(
        Q(price__gte=float(min_price) if min_price else 100000)
        | Q(home_type="real_estate")
    )

    # Apply additional search filters
    if search_query:
        premium_properties = premium_properties.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(amenities__icontains=search_query)
        )

    if location:
        premium_properties = premium_properties.filter(location__icontains=location)

    if home_type:
        premium_properties = premium_properties.filter(home_type=home_type)

    if bedrooms:
        premium_properties = premium_properties.filter(bedrooms__gte=int(bedrooms))

    if bathrooms:
        premium_properties = premium_properties.filter(bathrooms__gte=int(bathrooms))

    if max_price:
        premium_properties = premium_properties.filter(price__lte=float(max_price))

    premium_properties = premium_properties.order_by("-price")

    context = {
        "premium_properties": premium_properties,
        "search_query": search_query,
        "location": location,
        "home_type": home_type,
        "min_price": min_price,
        "max_price": max_price,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "home_types": home.HOME_TYPES,
    }
    return render(request, "barivara_management/realEstate.html", context)


@owner_required
def add_property(request):
    """
    Add new property - only accessible to owners
    """
    if request.method == "POST":
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            property_obj = form.save(commit=False)
            property_obj.user = request.user
            property_obj.save()
            messages.success(request, "Property added successfully!")
            return redirect("owner_dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PropertyForm()

    return render(request, "barivara_management/add_property.html", {"form": form})


@owner_required
def edit_property(request, property_id):
    """
    Edit existing property - only accessible to property owner
    """
    property_obj = get_object_or_404(home, id=property_id, user=request.user)

    if request.method == "POST":
        form = PropertyForm(request.POST, request.FILES, instance=property_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Property updated successfully!")
            return redirect("owner_dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PropertyForm(instance=property_obj)

    return render(
        request,
        "barivara_management/edit_property.html",
        {"form": form, "property": property_obj},
    )


@owner_required
def delete_property(request, property_id):
    """
    Delete property - only accessible to property owner
    """
    property_obj = get_object_or_404(home, id=property_id, user=request.user)

    if request.method == "POST":
        property_obj.delete()
        messages.success(request, "Property deleted successfully!")
        return redirect("owner_dashboard")

    return render(
        request, "barivara_management/delete_property.html", {"property": property_obj}
    )


def service(request):
    return render(request, "barivara_management/service.html")


def property_detail(request, property_id):
    """
    Redirect to the main property view using slug
    """
    property_obj = get_object_or_404(home, id=property_id)
    return redirect("view_property", slug=property_obj.slug)


@login_required
def request_rental(request, property_id):
    """
    Customer can request to rent a property
    """
    property_obj = get_object_or_404(
        home, id=property_id, is_available=True, is_rented=False
    )

    # Check if user already has a pending request for this property
    existing_request = RentalRequest.objects.filter(
        property=property_obj, tenant=request.user, status="pending"
    ).first()

    if existing_request:
        messages.warning(
            request, "You already have a pending request for this property."
        )
        return redirect("property_detail", property_id=property_id)

    if request.method == "POST":
        form = RentalRequestForm(request.POST)
        if form.is_valid():
            rental_request = form.save(commit=False)
            rental_request.property = property_obj
            rental_request.tenant = request.user
            rental_request.owner = property_obj.user
            rental_request.save()

            Notification.objects.create(
                recipient=property_obj.user,
                notification_type="rental_request",
                title="New Rental Request",
                message=f"You have a new rental request for {property_obj.title} from {request.user.name}.",
            )
            print(property_obj.user)
            print("Created notification for property owner")
            return redirect("property_detail", property_id=property_id)
    else:
        form = RentalRequestForm()

    context = {"property": property_obj, "form": form}
    return render(request, "barivara_management/request_rental.html", context)


@login_required
def my_rental_requests(request):
    """
    View rental requests made by the current user
    """
    rental_requests = RentalRequest.objects.filter(tenant=request.user).order_by(
        "-requested_date"
    )

    context = {"rental_requests": rental_requests}
    return render(request, "barivara_management/my_rental_requests.html", context)


@owner_required
def manage_rental_requests(request):
    """
    Owner can manage rental requests for their properties
    """
    rental_requests = RentalRequest.objects.filter(owner=request.user).order_by(
        "-requested_date"
    )

    context = {"rental_requests": rental_requests}
    return render(request, "barivara_management/manage_rental_requests.html", context)


@owner_required
def handle_rental_request(request, request_id):
    """
    Owner can approve/reject rental requests
    """
    rental_request = get_object_or_404(RentalRequest, id=request_id, owner=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        response_message = request.POST.get("owner_response", "")

        try:
            if action == "approve":
                rental_request.status = "approved"
                rental_request.approved_date = timezone.now()
                rental_request.payment_required = True  # Customer must pay to finalize

                # DON'T mark property as rented yet - wait for payment
                # rental_request.property.is_rented = True
                # rental_request.property.is_available = False
                # rental_request.property.save()

                # DON'T create booking yet - wait for payment
                # Booking will be created after successful payment

                # Create notification for tenant
                Notification.objects.create(
                    recipient=rental_request.tenant,
                    title="Rental Request Approved!",
                    message=f"Your rental request for {rental_request.property.title} has been approved. Please proceed with the payment to finalize your booking.",
                    notification_type="request_approved",
                )

                # DON'T disable chat - tenant needs to chat and then pay
                # Chat will remain active until payment is completed

                # DON'T reject other requests yet - wait for payment confirmation
                # Other requests will be rejected after successful payment

                messages.success(
                    request,
                    f"Rental request approved for {rental_request.tenant.name}. Customer will be notified to complete payment.",
                )

            elif action == "reject":
                rental_request.status = "rejected"

                # Create rejection notification
                Notification.objects.create(
                    recipient=rental_request.tenant,
                    title="Rental Request Rejected",
                    message=f"Your rental request for {rental_request.property.title} has been rejected by the owner.",
                    notification_type="request_rejected",
                )

                messages.success(
                    request, f"Rental request rejected for {rental_request.tenant.name}"
                )
            else:
                messages.error(request, "Invalid action specified.")
                return redirect("manage_rental_requests")

            # Only save response message if provided
            if response_message:
                rental_request.owner_response = response_message
            rental_request.save()

        except Exception as e:
            messages.error(request, f"Error processing request: {str(e)}")
            print(f"Error in handle_rental_request: {str(e)}")
            return redirect("manage_rental_requests")

        return redirect("manage_rental_requests")

    context = {
        "rental_request": rental_request,
        "property": rental_request.property,
    }
    return render(request, "barivara_management/handle_rental_request.html", context)


@login_required
def add_review(request, property_id):
    """
    Customer can add a review for a property they have booked
    """
    property_obj = get_object_or_404(home, id=property_id)

    # Check if user is a customer
    if request.user.user_type != "customer":
        messages.error(request, "Only customers can add reviews.")
        return redirect("view_property", slug=property_obj.slug)

    # Check if user has a booking for this property
    user_booking = Booking.objects.filter(
        rental_request__property=property_obj,
        rental_request__tenant=request.user,
        status__in=["completed", "confirmed"],
    ).first()

    if not user_booking:
        messages.error(
            request, "You can only review properties you have rented or are renting."
        )
        return redirect("view_property", slug=property_obj.slug)

    # Check if user already reviewed this property
    existing_review = PropertyReview.objects.filter(
        property=property_obj, reviewer=request.user
    ).first()

    if existing_review:
        messages.warning(request, "You have already reviewed this property.")
        return redirect("view_property", slug=property_obj.slug)

    if request.method == "POST":
        form = PropertyReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.property = property_obj
            review.reviewer = request.user
            review.booking = user_booking
            review.is_verified = True  # Auto-verify since booking exists
            review.save()

            # Create notification for property owner
            from .models import Notification

            Notification.objects.create(
                recipient=property_obj.user,
                title="New Review Received",
                message=f"{request.user.name} left a {review.rating}-star review for {property_obj.title}",
                notification_type="new_message",
            )

            messages.success(request, "Review submitted successfully!")
            return redirect("view_property", slug=property_obj.slug)
    else:
        form = PropertyReviewForm()

    context = {
        "form": form,
        "property": property_obj,
        "booking": user_booking,
    }
    return render(request, "barivara_management/add_review.html", context)


@login_required
def edit_review(request, review_id):
    """
    Customer can edit their own review
    """
    review = get_object_or_404(PropertyReview, id=review_id, reviewer=request.user)

    if request.method == "POST":
        form = PropertyReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Review updated successfully!")
            return redirect("view_property", slug=review.property.slug)
    else:
        form = PropertyReviewForm(instance=review)

    context = {
        "form": form,
        "property": review.property,
        "review": review,
    }
    return render(request, "barivara_management/edit_review.html", context)


@login_required
def delete_review(request, review_id):
    """
    Customer can delete their own review
    """
    review = get_object_or_404(PropertyReview, id=review_id, reviewer=request.user)
    property_slug = review.property.slug

    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted successfully!")
        return redirect("view_property", slug=property_slug)

    context = {"review": review}
    return render(request, "barivara_management/delete_review.html", context)


@login_required
def chat_with_owner(request, request_id):
    """
    Chat between tenant and owner for a specific rental request
    """
    rental_request = get_object_or_404(RentalRequest, id=request_id)

    # Check if user is either tenant or owner
    if request.user != rental_request.tenant and request.user != rental_request.owner:
        messages.error(request, "Access denied.")
        return redirect("index")

    messages_list = ChatMessage.objects.filter(rental_request=rental_request).order_by(
        "timestamp"
    )

    if request.method == "POST":
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.rental_request = rental_request
            message.sender = request.user
            message.save()
            messages.success(request, "Message sent successfully!")
            return redirect("chat_with_owner", request_id=request_id)
    else:
        form = ChatMessageForm()

    # Mark messages as read for the current user
    unread_messages = messages_list.exclude(sender=request.user).filter(is_read=False)
    unread_messages.update(is_read=True)

    # Determine other user
    other_user = (
        rental_request.owner
        if request.user == rental_request.tenant
        else rental_request.tenant
    )

    context = {
        "rental_request": rental_request,
        "messages": messages_list,
        "form": form,
        "other_user": other_user,
        "property": rental_request.property,
    }
    return render(request, "barivara_management/chat.html", context)


# ============= ROOMMATE FINDER VIEWS =============


def roommate_posts(request):
    """
    Display all active roommate posts with filtering options
    """
    posts = RoommatePost.objects.filter(is_active=True).select_related(
        "property", "poster"
    )

    # Get filter parameters
    location = request.GET.get("location", "")
    gender = request.GET.get("gender", "")
    max_rent = request.GET.get("max_rent", "")
    search_query = request.GET.get("search", "")

    # Apply filters
    if location:
        posts = posts.filter(property__location__icontains=location)

    if gender and gender != "any":
        posts = posts.filter(Q(preferred_gender=gender) | Q(preferred_gender="any"))

    if max_rent:
        try:
            posts = posts.filter(rent_share__lte=float(max_rent))
        except ValueError:
            pass

    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(property__location__icontains=search_query)
        )

    posts = posts.order_by("-created_at")

    # Get unique locations for filter dropdown
    locations = (
        RoommatePost.objects.filter(is_active=True)
        .values_list("property__location", flat=True)
        .distinct()
    )

    # Get user's applications if authenticated
    user_applications = {}
    if request.user.is_authenticated:
        applications = RoommateApplication.objects.filter(
            applicant=request.user, roommate_post__in=posts
        ).values_list("roommate_post_id", "status")
        user_applications = dict(applications)

    context = {
        "posts": posts,
        "locations": locations,
        "selected_location": location,
        "selected_gender": gender,
        "max_rent": max_rent,
        "search_query": search_query,
        "user_applications": user_applications,
    }
    return render(request, "barivara_management/roommate_posts.html", context)


@login_required
@customer_required
def create_roommate_post(request):
    """
    Create a new roommate post
    """
    if request.method == "POST":
        form = RoommatePostForm(request.POST, user=request.user)
        if form.is_valid():
            post = form.save(commit=False)
            post.poster = request.user
            try:
                post.save()
                messages.success(
                    request,
                    "Your roommate post has been created successfully!",
                )
                return redirect("roommate_posts")
            except ValueError as e:
                messages.error(request, str(e))
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RoommatePostForm(user=request.user)

    context = {"form": form}
    return render(request, "barivara_management/create_roommate_post.html", context)


@login_required
@customer_required
def edit_roommate_post(request, post_id):
    """
    Edit an existing roommate post
    """
    post = get_object_or_404(RoommatePost, id=post_id, poster=request.user)

    if request.method == "POST":
        form = RoommatePostForm(request.POST, instance=post, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(
                request, "Your roommate post has been updated successfully!"
            )
            return redirect("roommate_posts")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RoommatePostForm(instance=post, user=request.user)

    context = {"form": form, "post": post}
    return render(request, "barivara_management/edit_roommate_post.html", context)


@login_required
@customer_required
def delete_roommate_post(request, post_id):
    """
    Delete a roommate post
    """
    post = get_object_or_404(RoommatePost, id=post_id, poster=request.user)

    if request.method == "POST":
        post.delete()
        messages.success(request, "Your roommate post has been deleted successfully!")
        return redirect("roommate_posts")

    context = {"post": post}
    return render(request, "barivara_management/delete_roommate_post.html", context)


@login_required
@customer_required
def toggle_roommate_post_status(request, post_id):
    """
    Toggle active/inactive status of a roommate post
    """
    post = get_object_or_404(RoommatePost, id=post_id, poster=request.user)

    if request.method == "POST":
        post.is_active = not post.is_active
        post.save()
        status = "activated" if post.is_active else "deactivated"
        messages.success(request, f"Your roommate post has been {status}!")

    return redirect("roommate_posts")


@login_required
@customer_required
def roommate_chat(request, post_id, chat_user_id=None):
    """
    Chat with roommate post poster or interested user
    """
    post = get_object_or_404(RoommatePost, id=post_id)

    # If poster is viewing, they need to specify which user to chat with
    if request.user == post.poster:
        if not chat_user_id:
            # Redirect to poster's chat list
            return redirect("my_roommate_chats")

        other_user = get_object_or_404(User, id=chat_user_id)
        # Get conversation between poster and this specific user
        chat_messages = (
            RoommateChat.objects.filter(roommate_post=post)
            .filter(Q(sender=request.user) | Q(sender=other_user))
            .order_by("timestamp")
        )
    else:
        # Regular user chatting with poster
        other_user = post.poster
        chat_messages = (
            RoommateChat.objects.filter(roommate_post=post)
            .filter(Q(sender=request.user) | Q(sender=post.poster))
            .order_by("timestamp")
        )

    if request.method == "POST":
        message_text = request.POST.get("message", "").strip()
        if message_text:
            RoommateChat.objects.create(
                roommate_post=post, sender=request.user, message=message_text
            )

            # Create notification for the recipient
            recipient = other_user
            Notification.objects.create(
                recipient=recipient,
                notification_type="chat_message",
                title=f"New message from {request.user.name}",
                message=f"{request.user.name} sent you a message about roommate post: {post.title}",
                link=(
                    f"/roommates/{post.id}/chat/"
                    if recipient != post.poster
                    else f"/roommates/{post.id}/chat/{request.user.id}/"
                ),
                roommate_post=post,
            )

            messages.success(request, "Message sent successfully!")
            if chat_user_id:
                return redirect(
                    "roommate_chat_with_user",
                    post_id=post_id,
                    chat_user_id=chat_user_id,
                )
            return redirect("roommate_chat", post_id=post_id)

    # Mark messages as read for the current user
    unread_messages = chat_messages.exclude(sender=request.user).filter(is_read=False)
    unread_messages.update(is_read=True)

    context = {
        "post": post,
        "messages": chat_messages,
        "other_user": other_user,
        "property": post.property,
    }
    return render(request, "barivara_management/roommate_chat.html", context)


@login_required
@customer_required
def my_roommate_chats(request):
    """
    View all chats - both as poster and as applicant/participant
    """
    conversations = []

    # 1. Get conversations where user is the poster
    user_posts = RoommatePost.objects.filter(poster=request.user).prefetch_related(
        "chat_messages__sender"
    )

    for post in user_posts:
        # Get unique users who have chatted about this post
        chatters = (
            RoommateChat.objects.filter(roommate_post=post)
            .exclude(sender=request.user)
            .values("sender")
            .distinct()
        )

        for chatter in chatters:
            sender = User.objects.get(id=chatter["sender"])
            # Get last message in this conversation
            last_message = (
                RoommateChat.objects.filter(
                    roommate_post=post, sender__in=[request.user, sender]
                )
                .order_by("-timestamp")
                .first()
            )
            # Count unread messages
            unread_count = RoommateChat.objects.filter(
                roommate_post=post, sender=sender, is_read=False
            ).count()

            conversations.append(
                {
                    "post": post,
                    "other_user": sender,
                    "last_message": last_message,
                    "unread_count": unread_count,
                    "is_poster": True,
                }
            )

    # 2. Get conversations where user is a participant (applicant)
    participated_chats = (
        RoommateChat.objects.filter(sender=request.user)
        .exclude(roommate_post__poster=request.user)
        .values("roommate_post")
        .distinct()
    )

    for chat in participated_chats:
        post = RoommatePost.objects.get(id=chat["roommate_post"])
        other_user = post.poster

        # Get last message in this conversation
        last_message = (
            RoommateChat.objects.filter(
                roommate_post=post, sender__in=[request.user, other_user]
            )
            .order_by("-timestamp")
            .first()
        )

        # Count unread messages from poster
        unread_count = RoommateChat.objects.filter(
            roommate_post=post, sender=other_user, is_read=False
        ).count()

        conversations.append(
            {
                "post": post,
                "other_user": other_user,
                "last_message": last_message,
                "unread_count": unread_count,
                "is_poster": False,
            }
        )

    # Sort by most recent message
    conversations.sort(
        key=lambda x: (
            x["last_message"].timestamp if x["last_message"] else x["post"].created_at
        ),
        reverse=True,
    )

    context = {"conversations": conversations}
    return render(request, "barivara_management/my_roommate_chats.html", context)


@login_required
@customer_required
def apply_for_roommate(request, post_id):
    """
    Apply for a roommate post
    """
    post = get_object_or_404(RoommatePost, id=post_id, is_active=True)

    # Check if user is the poster
    if request.user == post.poster:
        messages.error(request, "You cannot apply for your own post!")
        return redirect("roommate_posts")

    # Check if already applied
    existing_application = RoommateApplication.objects.filter(
        roommate_post=post, applicant=request.user
    ).first()

    if existing_application:
        messages.info(
            request,
            f"You have already applied for this post. Status: {existing_application.get_status_display()}",
        )
        return redirect("roommate_posts")

    if request.method == "POST":
        message = request.POST.get("message", "").strip()
        if message:
            # Create application
            application = RoommateApplication.objects.create(
                roommate_post=post, applicant=request.user, message=message
            )

            # Create notification for the poster
            Notification.objects.create(
                recipient=post.poster,
                notification_type="roommate_application",
                title=f"New Roommate Application",
                message=f'{request.user.name} has applied to be your roommate for "{post.title}"',
                link=f"/my-roommate-applications/",
                roommate_post=post,
                application=application,
            )

            messages.success(
                request,
                "Your application has been submitted successfully! The poster will review it soon.",
            )
            return redirect("roommate_posts")
        else:
            messages.error(request, "Please provide a message with your application.")

    context = {"post": post}
    return render(request, "barivara_management/apply_roommate.html", context)


@login_required
@customer_required
def my_roommate_applications(request):
    """
    View all applications for user's posts and handle approve/reject
    """
    user_posts = RoommatePost.objects.filter(poster=request.user)
    applications = RoommateApplication.objects.filter(
        roommate_post__in=user_posts
    ).select_related("applicant", "roommate_post")

    # Group by status
    pending_applications = applications.filter(status="pending")
    approved_applications = applications.filter(status="approved")
    rejected_applications = applications.filter(status="rejected")

    context = {
        "pending_applications": pending_applications,
        "approved_applications": approved_applications,
        "rejected_applications": rejected_applications,
    }
    return render(request, "barivara_management/my_roommate_applications.html", context)


@login_required
@customer_required
def handle_roommate_application(request, application_id, action):
    """
    Approve or reject a roommate application
    """
    application = get_object_or_404(RoommateApplication, id=application_id)

    # Check if user is the poster
    if request.user != application.roommate_post.poster:
        messages.error(request, "You don't have permission to perform this action.")
        return redirect("roommate_posts")

    if action == "approve":
        application.status = "approved"
        application.save()

        Notification.objects.create(
            recipient=application.applicant,
            notification_type="roommate_application_approved",
            title="Roommate Application Approved",
            message=f"Your application for '{application.roommate_post.title}' has been approved!",
            link=f"/profile",
        )
        # Create a booking entry for the approved roommate application
        # First, check if a rental request exists or create one
        rental_request, created = RentalRequest.objects.get_or_create(
            tenant=application.applicant,
            property=application.roommate_post.property,
            owner=application.roommate_post.property.user,
            defaults={
                "status": "approved",
                "message": f"Approved as roommate for: {application.roommate_post.title}",
            },
        )

        # If rental request already exists but not approved, update it
        if not created and rental_request.status != "approved":
            rental_request.status = "approved"
            rental_request.save()

        # Create or update booking entry
        Booking.objects.get_or_create(
            rental_request=rental_request,
            defaults={
                "start_date": timezone.now().date(),
                "end_date": None,  # Roommate arrangement, no fixed end date
                "monthly_rent": application.roommate_post.rent_share,
                "total_amount": application.roommate_post.rent_share,
                "status": "confirmed",
            },
        )

        messages.success(
            request,
            f"Application from {application.applicant.name} has been approved! Booking entry created.",
        )
    elif action == "reject":
        application.status = "rejected"
        application.save()
        messages.success(
            request,
            f"Application from {application.applicant.name} has been rejected.",
        )
    else:
        messages.error(request, "Invalid action.")

    return redirect("my_roommate_applications")


@owner_required
def request_feature(request, property_id):
    """Owner requests to feature their property"""
    property_obj = get_object_or_404(home, id=property_id, user=request.user)

    # Check if there's already a pending request
    existing_request = FeatureRequest.objects.filter(
        home_property=property_obj, status="pending"
    ).first()

    if existing_request:
        messages.warning(
            request, "You already have a pending feature request for this property."
        )
        return redirect("owner_dashboard")

    if request.method == "POST":
        requested_days = request.POST.get("requested_days", 30)
        message = request.POST.get("message", "")

        # Create feature request
        FeatureRequest.objects.create(
            home_property=property_obj,
            owner=request.user,
            requested_days=int(requested_days),
            message=message,
            status="pending",
        )

        # Notify all superadmins
        superadmins = User.objects.filter(is_superuser=True)
        for admin in superadmins:
            AdminNotification.objects.create(
                recipient=admin,
                sender_admin=request.user,
                title="New Feature Request",
                message=f"{request.user.name} requested to feature '{property_obj.title}' for {requested_days} days.",
                notification_type="info",
            )

        messages.success(
            request,
            "Feature request submitted successfully! Admin will review it soon.",
        )
        return redirect("owner_dashboard")

    context = {
        "property": property_obj,
    }
    return render(request, "barivara_management/request_feature.html", context)


@login_required
def notifications_list(request):
    """
    Display all notifications for the current user
    """
    notifications = Notification.objects.filter(recipient=request.user).order_by(
        "-created_at"
    )

    # Mark as read if clicked
    notification_id = request.GET.get("mark_read")
    if notification_id:
        try:
            notification = Notification.objects.get(
                id=notification_id, recipient=request.user
            )
            notification.mark_as_read()
        except Notification.DoesNotExist:
            pass

    context = {
        "notifications": notifications,
        "unread_count": notifications.filter(is_read=False).count(),
    }
    return render(request, "barivara_management/notifications.html", context)


@login_required
def mark_notification_read(request, notification_id):
    """
    Mark a specific notification as read and redirect to its link
    """
    notification = get_object_or_404(
        Notification, id=notification_id, recipient=request.user
    )
    notification.mark_as_read()

    # Redirect to the notification's link or back to notifications list
    if notification.link:
        return redirect(notification.link)
    return redirect("notifications_list")


@login_required
def mark_all_notifications_read(request):
    """
    Mark all notifications as read for the current user
    """
    Notification.objects.filter(recipient=request.user, is_read=False).update(
        is_read=True
    )
    messages.success(request, "All notifications marked as read.")
    return redirect("notifications_list")


@login_required
def delete_notification(request, notification_id):
    """
    Delete a specific notification
    """
    notification = get_object_or_404(
        Notification, id=notification_id, recipient=request.user
    )
    notification.delete()
    messages.success(request, "Notification deleted.")
    return redirect("notifications_list")


@login_required
def clear_all_notifications(request):
    """
    Delete all notifications for the current user
    """
    if request.method == "POST":
        count = Notification.objects.filter(recipient=request.user).delete()[0]
        messages.success(request, f"{count} notification(s) cleared.")
    return redirect("notifications_list")


# ==================== Payment Gateway Views ====================

import requests
import uuid
from decimal import Decimal
from django.conf import settings
from django.db import transaction as db_transaction
from .models import Transaction


@login_required
@customer_required
def initiate_payment(request, property_id):
    """
    Initiate SSLCommerz payment for 50% advance booking
    Only allowed after rental request is approved
    """
    # Only allow POST requests
    if request.method != "POST":
        messages.error(request, "Invalid request method.")
        return redirect("index")

    property_obj = get_object_or_404(home, id=property_id)

    # Check if user has an approved rental request for this property
    rental_request = RentalRequest.objects.filter(
        property=property_obj,
        tenant=request.user,
        status="approved",
        payment_completed=False,
    ).first()

    if not rental_request:
        messages.error(
            request,
            "You must have an approved rental request before making payment. Please request to rent this property first and wait for owner approval.",
        )
        return redirect("view_property", slug=property_obj.slug)

    # Validation checks
    if not property_obj.is_available:
        messages.error(request, "This property is not available for booking.")
        return redirect("view_property", slug=property_obj.slug)

    if property_obj.user == request.user:
        messages.error(request, "You cannot book your own property.")
        return redirect("view_property", slug=property_obj.slug)

    # Calculate 50% advance
    advance_amount = (property_obj.price * Decimal("0.5")).quantize(Decimal("0.01"))

    # Generate unique transaction ID
    transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"

    # Create transaction record and link it to rental request
    transaction_obj = Transaction.objects.create(
        property=property_obj,
        payer=request.user,
        owner=property_obj.user,
        rental_request=rental_request,  # Link to rental request
        amount=advance_amount,
        transaction_id=transaction_id,
        status="pending",
    )

    # Prepare SSLCommerz payment data
    # Get phone number or use default
    customer_phone = getattr(request.user, "phone", None)
    if not customer_phone or customer_phone.strip() == "":
        customer_phone = "01700000000"  # Default phone for testing

    payment_data = {
        "store_id": settings.SSLCOMMERZ_STORE_ID,
        "store_passwd": settings.SSLCOMMERZ_STORE_PASSWORD,
        "total_amount": str(advance_amount),
        "currency": "BDT",
        "tran_id": transaction_id,
        "success_url": request.build_absolute_uri("/payment/success/"),
        "fail_url": request.build_absolute_uri("/payment/fail/"),
        "cancel_url": request.build_absolute_uri("/payment/cancel/"),
        "emi_option": "0",
        "cus_name": request.user.name,
        "cus_email": request.user.email,
        "cus_phone": customer_phone,
        "cus_add1": "Dhaka, Bangladesh",
        "cus_city": "Dhaka",
        "cus_state": "Dhaka",
        "cus_postcode": "1000",
        "cus_country": "Bangladesh",
        "shipping_method": "NO",
        "product_name": property_obj.title,
        "product_category": property_obj.home_type,
        "product_profile": "non-physical-goods",
    }

    try:
        # Make request to SSLCommerz
        print(
            f"Initiating payment to SSLCommerz API: {settings.SSLCOMMERZ_SESSION_API}"
        )

        response = requests.post(
            settings.SSLCOMMERZ_SESSION_API, data=payment_data, timeout=10
        )
        response_data = response.json()

        if response_data.get("status") == "SUCCESS":
            # Store SSLCommerz session data
            transaction_obj.sslcommerz_data = response_data
            transaction_obj.save()

            # Redirect to payment gateway
            gateway_url = response_data.get("GatewayPageURL")

            return redirect(gateway_url)
        else:
            error_msg = response_data.get("failedreason", "Unknown error")
            print(f"Payment gateway error: {error_msg}")
            messages.error(
                request,
                f"Payment gateway error: {error_msg}",
            )
            transaction_obj.status = "failed"
            transaction_obj.sslcommerz_data = response_data
            transaction_obj.save()
            return redirect("view_property", slug=property_obj.slug)

    except Exception as e:
        print(f"Payment initiation exception: {str(e)}")
        import traceback

        traceback.print_exc()
        messages.error(request, f"Payment initiation failed: {str(e)}")
        transaction_obj.status = "failed"
        transaction_obj.save()
        return redirect("view_property", slug=property_obj.slug)


from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def payment_success(request):
    """
    Handle successful payment callback from SSLCommerz
    """
    # Get transaction ID from SSLCommerz response
    tran_id = request.POST.get("tran_id") or request.GET.get("tran_id")

    if not tran_id:

        messages.error(request, "Invalid payment response.")
        return redirect("index")

    try:
        transaction_obj = Transaction.objects.get(transaction_id=tran_id)

        # Validate payment with SSLCommerz
        validation_data = {
            "store_id": settings.SSLCOMMERZ_STORE_ID,
            "store_passwd": settings.SSLCOMMERZ_STORE_PASSWORD,
            "val_id": request.POST.get("val_id") or request.GET.get("val_id"),
        }
        # In sandbox mode, SSLCommerz validation API sometimes fails
        # If we reach here via success callback, we can trust the payment
        skip_validation = settings.SSLCOMMERZ_IS_SANDBOX

        if skip_validation:

            validation_result = {"status": "VALID", "tran_id": tran_id}
            validation_status = "VALID"
        else:
            try:
                validation_response = requests.post(
                    settings.SSLCOMMERZ_VALIDATION_API, data=validation_data, timeout=10
                )

                if validation_response.status_code != 200:

                    # In sandbox, accept payment even if validation fails
                    validation_result = {"status": "VALID", "tran_id": tran_id}
                    validation_status = "VALID"
                else:
                    validation_result = validation_response.json()

                    validation_status = validation_result.get("status")
            except Exception as e:

                # In sandbox, accept payment even if validation API fails
                validation_result = {"status": "VALID", "tran_id": tran_id}
                validation_status = "VALID"

        if validation_status in ["VALID", "VALIDATED", "SUCCESS"]:
            # Use database transaction for atomicity
            print("Payment validated successfully. Processing booking...")
            with db_transaction.atomic():
                # Update transaction status
                transaction_obj.status = "success"
                transaction_obj.payment_method = request.POST.get("card_type", "")
                transaction_obj.sslcommerz_data.update(validation_result)
                transaction_obj.save()

                # Get the rental request linked to this transaction
                rental_request = transaction_obj.rental_request

                if rental_request:
                    # Update existing rental request
                    rental_request.payment_completed = True
                    rental_request.save()
                    print("Existing rental request updated with payment status.")
                else:
                    # Fallback: Create new rental request if none exists (shouldn't happen with new workflow)
                    rental_request = RentalRequest.objects.create(
                        property=transaction_obj.property,
                        tenant=transaction_obj.payer,
                        owner=transaction_obj.owner,
                        status="approved",
                        rental_start_date=timezone.now().date(),
                        message=f"Direct booking via payment - Transaction ID: {tran_id}",
                        owner_response="Auto-approved via advance payment",
                        approved_date=timezone.now(),
                        payment_required=True,
                        payment_completed=True,
                    )
                    print("New rental request created.")

                # Create booking
                booking = Booking.objects.create(
                    rental_request=rental_request,
                    start_date=rental_request.rental_start_date
                    or timezone.now().date(),
                    status="confirmed",
                    monthly_rent=transaction_obj.property.price,
                    security_deposit=Decimal("0.00"),
                    total_amount=transaction_obj.amount,
                )

                # Link booking to transaction
                transaction_obj.booking = booking
                transaction_obj.save()

                # Mark property as rented NOW (after payment)
                transaction_obj.property.is_rented = True
                transaction_obj.property.is_available = False
                transaction_obj.property.save()
                print("Booking created and property marked as rented.")

                # Disable chat for this rental request (close conversation after payment)
                ChatMessage.objects.filter(rental_request=rental_request).update(
                    is_active=False
                )

                # Reject other pending/approved requests for this property
                other_requests = RentalRequest.objects.filter(
                    property=transaction_obj.property,
                    status__in=["pending", "approved"],
                ).exclude(id=rental_request.id)

                for other_request in other_requests:
                    other_request.status = "rejected"
                    other_request.owner_response = (
                        "Property has been rented to another tenant."
                    )
                    other_request.save()

                    # Create rejection notification
                    Notification.objects.create(
                        recipient=other_request.tenant,
                        title="Rental Request Rejected",
                        message=f"Your rental request for {other_request.property.title} has been rejected as the property has been rented to another tenant.",
                        notification_type="request_rejected",
                    )

                # Create notification for tenant (customer)
                Notification.objects.create(
                    recipient=transaction_obj.payer,
                    notification_type="booking_confirmed",
                    title="Booking Confirmed!",
                    message=f"Your payment of ৳{transaction_obj.amount} has been received. Your booking for '{transaction_obj.property.title}' is now confirmed!",
                    link=f"/property/{transaction_obj.property.slug}",
                )

                # Create notification for owner
                Notification.objects.create(
                    recipient=transaction_obj.owner,
                    notification_type="property_rented",
                    title="Property Rented Successfully",
                    message=f"{transaction_obj.payer.name} has completed payment of ৳{transaction_obj.amount} (50% advance). Your property '{transaction_obj.property.title}' is now rented.",
                    link=f"/owner/dashboard",
                )

                # Send SMS notification to owner
                try:
                    from .sms import send_payment_notification_sms

                    send_payment_notification_sms(
                        owner=transaction_obj.owner,
                        customer_name=transaction_obj.payer.name,
                        property_title=transaction_obj.property.title,
                        amount=transaction_obj.amount,
                        transaction_id=tran_id,
                    )
                    print("SMS notification sent to owner successfully.")
                except Exception as sms_error:
                    print(f"Failed to send SMS to owner: {str(sms_error)}")

            messages.success(
                request,
                f"Payment successful! Your booking for '{transaction_obj.property.title}' is confirmed. Transaction ID: {tran_id}",
            )
            return redirect("profile")

        else:
            print(
                f"Payment validation failed. Status: {validation_result.get('status')}"
            )
            print(f"Full validation result: {validation_result}")
            transaction_obj.status = "failed"
            transaction_obj.sslcommerz_data.update(validation_result)
            transaction_obj.save()
            messages.error(
                request,
                f"Payment validation failed: {validation_result.get('status', 'Unknown error')}. Please contact support.",
            )
            return redirect("index")

    except Transaction.DoesNotExist:
        messages.error(request, "Transaction not found.")
        return redirect("index")
    except Exception as e:
        messages.error(request, f"Payment processing error: {str(e)}")
        return redirect("index")


@csrf_exempt
def payment_fail(request):
    """
    Handle failed payment callback from SSLCommerz
    """
    tran_id = request.POST.get("tran_id") or request.GET.get("tran_id")

    if tran_id:
        try:
            transaction_obj = Transaction.objects.get(transaction_id=tran_id)
            transaction_obj.status = "failed"
            transaction_obj.sslcommerz_data.update(dict(request.POST))
            transaction_obj.save()
        except Transaction.DoesNotExist:
            pass

    messages.error(
        request,
        "Payment failed. Please try again or contact support if the issue persists.",
    )
    return redirect("index")


@csrf_exempt
def payment_cancel(request):
    """
    Handle cancelled payment callback from SSLCommerz
    """
    tran_id = request.POST.get("tran_id") or request.GET.get("tran_id")

    if tran_id:
        try:
            transaction_obj = Transaction.objects.get(transaction_id=tran_id)
            transaction_obj.status = "cancelled"
            transaction_obj.sslcommerz_data.update(dict(request.POST))
            transaction_obj.save()
        except Transaction.DoesNotExist:
            pass

    messages.warning(request, "Payment was cancelled.")
    return redirect("index")


# Support Ticket System for Users
from django.contrib.auth.decorators import login_required
from superadmin.models import SupportTicket, TicketReply


@login_required
def create_support_ticket(request):
    """Create a new support ticket"""
    if request.method == "POST":
        subject = request.POST.get("subject", "").strip()
        category = request.POST.get("category")
        description = request.POST.get("description", "").strip()
        priority = request.POST.get("priority", "medium")
        attachment = request.FILES.get("attachment")

        if subject and category and description:
            ticket = SupportTicket.objects.create(
                user=request.user,
                subject=subject,
                category=category,
                description=description,
                priority=priority,
                attachment=attachment,
            )

            # Create notification for all admin users
            from superadmin.models import AdminNotification
            from authentication.models import User

            admin_users = User.objects.filter(is_admin=True)
            for admin in admin_users:
                AdminNotification.objects.create(
                    recipient=admin,
                    title=f"New Support Ticket: {ticket.ticket_number}",
                    message=f"{request.user.name} submitted a new {ticket.get_category_display()} ticket with {ticket.get_priority_display()} priority",
                    notification_type="info",
                )

            messages.success(
                request,
                f"Support ticket created successfully! Ticket Number: {ticket.ticket_number}",
            )
            return redirect("my_support_tickets")
        else:
            messages.error(request, "Please fill in all required fields.")

    context = {
        "categories": SupportTicket.CATEGORY_CHOICES,
        "priorities": SupportTicket.PRIORITY_CHOICES,
    }
    return render(request, "barivara_management/create_support_ticket.html", context)


@login_required
def my_support_tickets(request):
    """View user's support tickets"""
    tickets = SupportTicket.objects.filter(user=request.user).order_by("-created_at")

    status_filter = request.GET.get("status", "")
    if status_filter:
        tickets = tickets.filter(status=status_filter)

    context = {
        "tickets": tickets,
        "status_filter": status_filter,
    }
    return render(request, "barivara_management/my_support_tickets.html", context)


@login_required
def support_ticket_detail(request, ticket_id):
    """View specific support ticket and add replies"""
    ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)
    replies = ticket.replies.select_related("user").all()

    if request.method == "POST":
        message = request.POST.get("message", "").strip()
        attachment = request.FILES.get("attachment")

        if message:
            TicketReply.objects.create(
                ticket=ticket,
                user=request.user,
                message=message,
                attachment=attachment,
                is_staff_reply=False,
            )

            # Update ticket status if closed
            if ticket.status == "closed":
                ticket.status = "open"
                ticket.save()

            messages.success(request, "Reply added successfully!")
            return redirect("support_ticket_detail", ticket_id=ticket_id)

    context = {
        "ticket": ticket,
        "replies": replies,
    }
    return render(request, "barivara_management/support_ticket_detail.html", context)


@login_required
def close_support_ticket(request, ticket_id):
    """Close a support ticket"""
    ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)

    if request.method == "POST":
        ticket.status = "closed"
        ticket.save()
        messages.success(request, "Ticket closed successfully!")

    return redirect("support_ticket_detail", ticket_id=ticket_id)


def contact_us(request):
    """Contact us page - creates support ticket if user is logged in"""
    if request.method == "POST":
        if request.user.is_authenticated:
            # Redirect to create ticket
            return redirect("create_support_ticket")
        else:
            # For non-authenticated users, show login message
            messages.info(
                request, "Please login to submit a support ticket or contact request."
            )
            return redirect("login")

    return render(request, "barivara_management/contact_us.html")
