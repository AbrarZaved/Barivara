from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse, HttpResponse
import csv

from .models import (
    FeatureRequest,
    FeaturedProperty,
    FeatureTransaction,
    AdminNotification,
    PlatformSettings,
    AdminActivityLog,
    SupportTicket,
    TicketReply,
)
from .decorators import superadmin_required
from authentication.models import User
from barivara_management.models import (
    home,
    RentalRequest,
    Booking,
    PropertyReview,
    RoommatePost,
    RoommateApplication,
    Notification,
)


def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def log_admin_activity(
    admin, action, description, target_model="", target_id=None, request=None
):
    """Helper to log admin activities"""
    ip_address = get_client_ip(request) if request else None
    AdminActivityLog.objects.create(
        admin=admin,
        action=action,
        target_model=target_model,
        target_id=target_id,
        description=description,
        ip_address=ip_address,
    )


@superadmin_required
def dashboard(request):
    """Main admin dashboard with statistics"""
    from .models import FeatureTransaction, SupportTicket

    # User statistics
    total_users = User.objects.count()
    owners_count = User.objects.filter(user_type="owner").count()
    customers_count = User.objects.filter(user_type="customer").count()

    # Property statistics
    total_properties = home.objects.count()
    active_properties = home.objects.filter(is_rented=False).count()
    rented_properties = home.objects.filter(is_rented=True).count()
    featured_properties = FeaturedProperty.objects.filter(
        is_active=True, featured_until__gte=timezone.now()
    ).count()

    # Rental statistics
    total_rentals = RentalRequest.objects.count()
    pending_rentals = RentalRequest.objects.filter(status="pending").count()
    approved_rentals = RentalRequest.objects.filter(status="approved").count()

    # Feature requests
    pending_feature_requests = FeatureRequest.objects.filter(status="pending").count()

    # Support tickets
    open_tickets_count = SupportTicket.objects.filter(
        status__in=["open", "in_progress"]
    ).count()

    # Revenue from featured properties
    total_revenue = (
        FeaturedProperty.objects.aggregate(total=Sum("amount_paid"))["total"] or 0
    )

    # Feature transactions (recent 10)
    feature_transactions = FeatureTransaction.objects.select_related(
        "property", "owner"
    ).order_by("-created_at")[:10]

    # Recent activities (last 10)
    recent_activities = AdminActivityLog.objects.select_related("admin")[:10]

    # Recent users - count all for now since User model doesn't have created_at
    new_users_this_week = User.objects.filter(is_active=True).count()

    # Chart data - properties by type
    property_stats = home.objects.values("home_type").annotate(count=Count("id"))

    # Chart data - rentals by status
    rental_stats = RentalRequest.objects.values("status").annotate(count=Count("id"))

    context = {
        "total_users": total_users,
        "owners_count": owners_count,
        "customers_count": customers_count,
        "total_properties": total_properties,
        "active_properties": active_properties,
        "rented_properties": rented_properties,
        "featured_properties": featured_properties,
        "pending_feature_requests": pending_feature_requests,
        "open_tickets_count": open_tickets_count,
        "total_rentals": total_rentals,
        "pending_rentals": pending_rentals,
        "approved_rentals": approved_rentals,
        "total_revenue": total_revenue,
        "new_users_this_week": new_users_this_week,
        "recent_activities": recent_activities,
        "feature_transactions": feature_transactions,
        "property_stats": list(property_stats),
        "rental_stats": list(rental_stats),
    }

    return render(request, "superadmin/dashboard.html", context)


@superadmin_required
def users_list(request):
    """List all users with filters"""
    user_type = request.GET.get("user_type", "")
    search = request.GET.get("search", "")

    users = User.objects.all()

    if user_type:
        users = users.filter(user_type=user_type)

    if search:
        users = users.filter(
            Q(name__icontains=search)
            | Q(email__icontains=search)
            | Q(phone__icontains=search)
        )

    users = users.order_by("-id")

    context = {
        "users": users,
        "user_type": user_type,
        "search": search,
    }

    return render(request, "superadmin/users_list.html", context)


@superadmin_required
def user_detail(request, user_id):
    """View user details"""
    user = get_object_or_404(User, id=user_id)

    if user.user_type == "owner":
        properties = home.objects.filter(user=user)
        rental_requests = RentalRequest.objects.filter(owner=user)
    else:
        properties = None
        rental_requests = RentalRequest.objects.filter(tenant=user)

    bookings = Booking.objects.filter(rental_request__tenant=user)
    reviews = PropertyReview.objects.filter(reviewer=user)

    context = {
        "viewed_user": user,
        "properties": properties,
        "rental_requests": rental_requests,
        "bookings": bookings,
        "reviews": reviews,
    }

    return render(request, "superadmin/user_detail.html", context)


@superadmin_required
def toggle_user_status(request, user_id):
    """Activate/Deactivate user"""
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        user.is_active = not user.is_active
        user.save()

        status = "activated" if user.is_active else "deactivated"
        log_admin_activity(
            request.user,
            f"User {status}",
            f"{status.capitalize()} user: {user.name} ({user.email})",
            "User",
            user.id,
            request,
        )

        messages.success(request, f"User {user.name} has been {status}!")

    return redirect("superadmin:user_detail", user_id=user_id)


@superadmin_required
def properties_list(request):
    """List all properties"""
    home_type = request.GET.get("home_type", "")
    status = request.GET.get("status", "")
    search = request.GET.get("search", "")

    properties = home.objects.select_related("user").all()

    if home_type:
        properties = properties.filter(home_type=home_type)

    if status == "rented":
        properties = properties.filter(is_rented=True)
    elif status == "available":
        properties = properties.filter(is_rented=False)

    if search:
        properties = properties.filter(
            Q(title__icontains=search)
            | Q(location__icontains=search)
            | Q(user__name__icontains=search)
        )

    properties = properties.order_by("-id")

    context = {
        "properties": properties,
        "home_type": home_type,
        "status": status,
        "search": search,
    }

    return render(request, "superadmin/properties_list.html", context)


@superadmin_required
def property_detail(request, property_id):
    """View property details"""
    property = get_object_or_404(home.objects.select_related("user"), id=property_id)

    rental_requests = RentalRequest.objects.filter(property=property).select_related(
        "tenant"
    )
    reviews = PropertyReview.objects.filter(property=property).select_related(
        "reviewer"
    )

    try:
        featured = FeaturedProperty.objects.get(home_property=property)
    except FeaturedProperty.DoesNotExist:
        featured = None

    context = {
        "property": property,
        "rental_requests": rental_requests,
        "reviews": reviews,
        "featured": featured,
    }

    return render(request, "superadmin/property_detail.html", context)


@superadmin_required
def delete_property(request, property_id):
    """Delete a property"""
    property = get_object_or_404(home, id=property_id)

    if request.method == "POST":
        title = property.title
        owner_name = property.user.name

        log_admin_activity(
            request.user,
            "Property Deleted",
            f"Deleted property: {title} (Owner: {owner_name})",
            "home",
            property.id,
            request,
        )

        property.delete()
        messages.success(request, f"Property '{title}' has been deleted!")
        return redirect("superadmin:properties_list")

    return render(
        request, "superadmin/confirm_delete_property.html", {"property": property}
    )


@superadmin_required
def featured_properties_list(request):
    """List featured properties"""
    featured = FeaturedProperty.objects.select_related(
        "home_property", "owner"
    ).order_by("-featured_from")

    context = {"featured_properties": featured}
    return render(request, "superadmin/featured_properties.html", context)


@superadmin_required
def feature_property(request, property_id):
    """Initiate SSLCommerz payment for featuring property"""
    import requests
    import uuid
    from decimal import Decimal
    from django.conf import settings
    from .models import FeatureTransaction

    property = get_object_or_404(home, id=property_id)

    if request.method == "POST":
        days = int(request.POST.get("days", 30))
        amount = Decimal(request.POST.get("amount"))

        # Generate unique transaction ID
        transaction_id = f"FEAT-{uuid.uuid4().hex[:12].upper()}"

        # Create pending feature transaction
        feature_transaction = FeatureTransaction.objects.create(
            property=property,
            owner=property.user,
            amount=amount,
            transaction_id=transaction_id,
            days=days,
            status="pending",
        )

        # Prepare SSLCommerz payment data
        owner_phone = getattr(property.user, "phone", None)
        if not owner_phone or owner_phone.strip() == "":
            owner_phone = "01700000000"

        payment_data = {
            "store_id": settings.SSLCOMMERZ_STORE_ID,
            "store_passwd": settings.SSLCOMMERZ_STORE_PASSWORD,
            "total_amount": str(amount),
            "currency": "BDT",
            "tran_id": transaction_id,
            "success_url": request.build_absolute_uri(
                "/superadmin/feature/payment/success/"
            ),
            "fail_url": request.build_absolute_uri("/superadmin/feature/payment/fail/"),
            "cancel_url": request.build_absolute_uri(
                "/superadmin/feature/payment/cancel/"
            ),
            "emi_option": "0",
            "cus_name": property.user.name,
            "cus_email": property.user.email,
            "cus_phone": owner_phone,
            "cus_add1": "Dhaka, Bangladesh",
            "cus_city": "Dhaka",
            "cus_state": "Dhaka",
            "cus_postcode": "1000",
            "cus_country": "Bangladesh",
            "shipping_method": "NO",
            "product_name": f"Feature Property: {property.title}",
            "product_category": "Featured Listing",
            "product_profile": "non-physical-goods",
        }

        try:
            response = requests.post(
                settings.SSLCOMMERZ_SESSION_API, data=payment_data, timeout=10
            )
            response_data = response.json()

            if response_data.get("status") == "SUCCESS":
                feature_transaction.sslcommerz_data = response_data
                feature_transaction.save()

                gateway_url = response_data.get("GatewayPageURL")
                return redirect(gateway_url)
            else:
                error_msg = response_data.get("failedreason", "Unknown error")
                messages.error(request, f"Payment gateway error: {error_msg}")
                feature_transaction.status = "failed"
                feature_transaction.sslcommerz_data = response_data
                feature_transaction.save()
        except Exception as e:
            messages.error(request, f"Payment initiation failed: {str(e)}")
            feature_transaction.status = "failed"
            feature_transaction.save()

        return redirect("superadmin:property_detail", property_id=property_id)

    # Get default settings from platform settings
    from .models import PlatformSettings

    default_price = PlatformSettings.objects.filter(
        key="featured_property_price"
    ).first()
    default_days = PlatformSettings.objects.filter(key="featured_property_days").first()

    context = {
        "property": property,
        "default_price": default_price.value if default_price else "5000",
        "default_days": default_days.value if default_days else "30",
    }
    return render(request, "superadmin/feature_property.html", context)


@superadmin_required
def unfeature_property(request, featured_id):
    """Remove featured status"""
    featured = get_object_or_404(FeaturedProperty, id=featured_id)

    if request.method == "POST":
        property_title = featured.home_property.title
        featured.is_active = False
        featured.save()

        log_admin_activity(
            request.user,
            "Property Unfeatured",
            f"Removed featured status from: {property_title}",
            "FeaturedProperty",
            featured.id,
            request,
        )

        messages.success(request, "Featured status removed!")

    return redirect("superadmin:featured_properties")


@superadmin_required
def feature_requests_list(request):
    """List all feature requests from owners"""
    status_filter = request.GET.get("status", "")

    requests_qs = FeatureRequest.objects.select_related(
        "home_property", "owner", "reviewed_by"
    )

    if status_filter:
        requests_qs = requests_qs.filter(status=status_filter)

    requests_qs = requests_qs.order_by("-requested_at")

    context = {
        "feature_requests": requests_qs,
        "status_filter": status_filter,
    }
    return render(request, "superadmin/feature_requests.html", context)


@superadmin_required
def approve_feature_request(request, request_id):
    """Approve a feature request and create featured property"""
    feature_request = get_object_or_404(FeatureRequest, id=request_id)

    if request.method == "POST":
        # Create or update featured property
        featured_until = timezone.now() + timedelta(days=feature_request.requested_days)

        existing = FeaturedProperty.objects.filter(
            home_property=feature_request.home_property
        ).first()
        if existing:
            existing.featured_until = featured_until
            existing.is_active = True
            existing.save()
        else:
            FeaturedProperty.objects.create(
                home_property=feature_request.home_property,
                owner=feature_request.owner,
                featured_until=featured_until,
            )

        # Update request status
        feature_request.status = "approved"
        feature_request.reviewed_at = timezone.now()
        feature_request.reviewed_by = request.user
        feature_request.admin_notes = request.POST.get("admin_notes", "")
        feature_request.save()

        # Notify owner
        AdminNotification.objects.create(
            recipient=feature_request.owner,
            sender_admin=request.user,
            title="Feature Request Approved",
            message=f"Your request to feature '{feature_request.home_property.title}' has been approved for {feature_request.requested_days} days.",
            notification_type="success",
        )

        log_admin_activity(
            request.user,
            "Feature Request Approved",
            f"Approved feature request for {feature_request.home_property.title}",
            "FeatureRequest",
            feature_request.id,
            request,
        )

        messages.success(
            request,
            f"Feature request approved! Property will be featured for {feature_request.requested_days} days.",
        )
        return redirect("superadmin:feature_requests")

    context = {"feature_request": feature_request}
    return render(request, "superadmin/approve_feature_request.html", context)


@superadmin_required
def reject_feature_request(request, request_id):
    """Reject a feature request"""
    feature_request = get_object_or_404(FeatureRequest, id=request_id)

    if request.method == "POST":
        feature_request.status = "rejected"
        feature_request.reviewed_at = timezone.now()
        feature_request.reviewed_by = request.user
        feature_request.admin_notes = request.POST.get("admin_notes", "")
        feature_request.save()

        # Notify owner
        AdminNotification.objects.create(
            recipient=feature_request.owner,
            sender_admin=request.user,
            title="Feature Request Rejected",
            message=f"Your request to feature '{feature_request.home_property.title}' has been rejected. Reason: {feature_request.admin_notes}",
            notification_type="error",
        )

        log_admin_activity(
            request.user,
            "Feature Request Rejected",
            f"Rejected feature request for {feature_request.home_property.title}",
            "FeatureRequest",
            feature_request.id,
            request,
        )

        messages.success(request, "Feature request rejected.")
        return redirect("superadmin:feature_requests")

    context = {"feature_request": feature_request}
    return render(request, "superadmin/reject_feature_request.html", context)


@superadmin_required
def send_notification(request):
    """Send notification to specific user or all users"""
    if request.method == "POST":
        recipient_id = request.POST.get("recipient_id")
        send_to_all = request.POST.get("send_to_all") == "on"
        title = request.POST.get("title")
        message = request.POST.get("message")
        notification_type = request.POST.get("notification_type", "info")

        if send_to_all:
            users = User.objects.all()
            for user in users:
                AdminNotification.objects.create(
                    recipient=user,
                    sender_admin=request.user,
                    title=title,
                    message=message,
                    notification_type=notification_type,
                )
                # Also create regular notification
                Notification.objects.create(
                    recipient=user,
                    title=title,
                    message=message,
                    notification_type="system",
                )

            log_admin_activity(
                request.user,
                "Broadcast Notification",
                f"Sent notification to all users: {title}",
                "AdminNotification",
                None,
                request,
            )

            messages.success(
                request, f"Notification sent to all {users.count()} users!"
            )
        else:
            recipient = get_object_or_404(User, id=recipient_id)
            AdminNotification.objects.create(
                recipient=recipient,
                sender_admin=request.user,
                title=title,
                message=message,
                notification_type=notification_type,
            )
            # Also create regular notification
            Notification.objects.create(
                recipient=recipient,
                title=title,
                message=message,
                notification_type="system",
            )

            log_admin_activity(
                request.user,
                "User Notification",
                f"Sent notification to {recipient.name}: {title}",
                "AdminNotification",
                recipient.id,
                request,
            )

            messages.success(request, f"Notification sent to {recipient.name}!")

        return redirect("superadmin:notifications_list")

    users = User.objects.all().order_by("name")
    context = {"users": users}
    return render(request, "superadmin/send_notification.html", context)


@superadmin_required
def notifications_list(request):
    """List all admin notifications"""
    notifications = AdminNotification.objects.select_related(
        "recipient", "sender_admin"
    ).order_by("-created_at")

    context = {"notifications": notifications}
    return render(request, "superadmin/notifications_list.html", context)


@superadmin_required
def activity_logs(request):
    """View admin activity logs"""
    logs = AdminActivityLog.objects.select_related("admin").order_by("-created_at")[
        :100
    ]

    context = {"logs": logs}
    return render(request, "superadmin/activity_logs.html", context)


@superadmin_required
def export_users_csv(request):
    """Export users to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="users.csv"'

    writer = csv.writer(response)
    writer.writerow(["ID", "Name", "Email", "Phone", "User Type", "Is Active"])

    users = User.objects.all()
    for user in users:
        writer.writerow(
            [
                user.id,
                user.name,
                user.email,
                user.phone or "",
                user.user_type,
                user.is_active,
            ]
        )

    log_admin_activity(
        request.user,
        "Export Users CSV",
        f"Exported {users.count()} users to CSV",
        request=request,
    )

    return response


@superadmin_required
def export_properties_csv(request):
    """Export properties to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="properties.csv"'

    writer = csv.writer(response)
    writer.writerow(
        ["ID", "Title", "Owner", "Type", "Location", "Price", "Is Rented", "Created At"]
    )

    properties = home.objects.select_related("user").all()
    for prop in properties:
        writer.writerow(
            [
                prop.id,
                prop.title,
                prop.user.name,
                prop.home_type,
                prop.location,
                prop.price,
                prop.is_rented,
                prop.id,  # Assuming created_at exists
            ]
        )

    log_admin_activity(
        request.user,
        "Export Properties CSV",
        f"Exported {properties.count()} properties to CSV",
        request=request,
    )

    return response


# Feature Property Payment Callbacks
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def feature_payment_success(request):
    """Handle successful feature property payment"""
    from .models import FeatureTransaction, FeaturedProperty
    from datetime import timedelta

    if request.method == "POST":
        transaction_id = request.POST.get("tran_id")

        try:
            feature_transaction = FeatureTransaction.objects.get(
                transaction_id=transaction_id
            )

            # Update transaction status
            feature_transaction.status = "success"
            feature_transaction.payment_method = "SSLCommerz"
            feature_transaction.sslcommerz_data = dict(request.POST)
            feature_transaction.save()

            # Create or update featured property
            featured_until = timezone.now() + timedelta(days=feature_transaction.days)

            existing = FeaturedProperty.objects.filter(
                home_property=feature_transaction.property
            ).first()
            if existing:
                existing.amount_paid = feature_transaction.amount
                existing.payment_method = "SSLCommerz"
                existing.transaction_id = transaction_id
                existing.featured_until = featured_until
                existing.is_active = True
                existing.payment_status = "completed"
                existing.save()
            else:
                featured_property = FeaturedProperty.objects.create(
                    home_property=feature_transaction.property,
                    owner=feature_transaction.owner,
                    amount_paid=feature_transaction.amount,
                    payment_method="SSLCommerz",
                    transaction_id=transaction_id,
                    featured_until=featured_until,
                    payment_status="completed",
                )
                feature_transaction.featured_property = featured_property
                feature_transaction.save()

            # Create notification for admin
            AdminNotification.objects.create(
                title="Featured Property Payment Received",
                message=f"{feature_transaction.owner.name} paid ৳{feature_transaction.amount} to feature property: {feature_transaction.property.title}",
                notification_type="info",
            )

            messages.success(
                request,
                f"Payment successful! Your property is now featured for {feature_transaction.days} days.",
            )
            return redirect("owner_dashboard")

        except FeatureTransaction.DoesNotExist:
            messages.error(request, "Transaction not found.")
            return redirect("owner_dashboard")

    return redirect("owner_dashboard")


@csrf_exempt
def feature_payment_fail(request):
    """Handle failed feature property payment"""
    from .models import FeatureTransaction

    if request.method == "POST":
        transaction_id = request.POST.get("tran_id")

        try:
            feature_transaction = FeatureTransaction.objects.get(
                transaction_id=transaction_id
            )
            feature_transaction.status = "failed"
            feature_transaction.sslcommerz_data = dict(request.POST)
            feature_transaction.save()

            messages.error(request, "Payment failed. Please try again.")
        except FeatureTransaction.DoesNotExist:
            pass

    return redirect("owner_dashboard")


@csrf_exempt
def feature_payment_cancel(request):
    """Handle cancelled feature property payment"""
    from .models import FeatureTransaction

    if request.method == "POST":
        transaction_id = request.POST.get("tran_id")

        try:
            feature_transaction = FeatureTransaction.objects.get(
                transaction_id=transaction_id
            )
            feature_transaction.status = "cancelled"
            feature_transaction.sslcommerz_data = dict(request.POST)
            feature_transaction.save()

            messages.warning(request, "Payment cancelled.")
        except FeatureTransaction.DoesNotExist:
            pass

    return redirect("owner_dashboard")


# Support Ticket System
@superadmin_required
def support_tickets_list(request):
    """View all support tickets"""
    status_filter = request.GET.get("status", "")
    priority_filter = request.GET.get("priority", "")
    category_filter = request.GET.get("category", "")
    search = request.GET.get("search", "")

    tickets = SupportTicket.objects.select_related("user", "assigned_to").all()

    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)
    if category_filter:
        tickets = tickets.filter(category=category_filter)
    if search:
        tickets = tickets.filter(
            Q(ticket_number__icontains=search)
            | Q(subject__icontains=search)
            | Q(user__name__icontains=search)
            | Q(user__email__icontains=search)
        )

    # Statistics
    total_tickets = SupportTicket.objects.count()
    open_tickets = SupportTicket.objects.filter(status="open").count()
    in_progress_tickets = SupportTicket.objects.filter(status="in_progress").count()
    resolved_tickets = SupportTicket.objects.filter(status="resolved").count()

    context = {
        "tickets": tickets,
        "status_filter": status_filter,
        "priority_filter": priority_filter,
        "category_filter": category_filter,
        "search": search,
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "resolved_tickets": resolved_tickets,
    }

    log_admin_activity(
        request.user,
        "View Support Tickets",
        f"Viewed support tickets list",
        request=request,
    )

    return render(request, "superadmin/support_tickets.html", context)


@superadmin_required
def support_ticket_detail(request, ticket_id):
    """View and manage specific ticket"""
    ticket = get_object_or_404(
        SupportTicket.objects.select_related("user", "assigned_to"), id=ticket_id
    )
    replies = ticket.replies.select_related("user").all()

    if request.method == "POST":
        action = request.GET.get("action")

        if action == "reply":
            message = request.POST.get("message", "").strip()
            attachment = request.FILES.get("attachment")
            if message:
                TicketReply.objects.create(
                    ticket=ticket,
                    user=request.user,
                    message=message,
                    attachment=attachment,
                    is_staff_reply=True,
                )
                ticket.status = "in_progress"
                ticket.save()
                messages.success(request, "Reply sent successfully!")

        elif action == "update_status":
            new_status = request.POST.get("status")
            if new_status in dict(SupportTicket.STATUS_CHOICES):
                ticket.status = new_status
                if new_status == "resolved":
                    ticket.resolved_at = timezone.now()
                    ticket.resolution = request.POST.get("resolution", "")
                ticket.save()
                messages.success(request, f"Ticket status updated to {new_status}!")

        elif action == "assign_admin":
            admin_id = request.POST.get("admin_id")
            if admin_id:
                admin = User.objects.get(id=admin_id, is_admin=True)
                ticket.assigned_to = admin
                ticket.save()
                messages.success(request, f"Ticket assigned to {admin.name}!")

        elif action == "update_priority":
            new_priority = request.POST.get("priority")
            if new_priority in dict(SupportTicket.PRIORITY_CHOICES):
                ticket.priority = new_priority
                ticket.save()
                messages.success(request, f"Priority updated to {new_priority}!")

        log_admin_activity(
            request.user,
            "Update Support Ticket",
            f"Updated ticket #{ticket.ticket_number}: {action}",
            "SupportTicket",
            ticket.id,
            request,
        )

        return redirect("superadmin:support_ticket_detail", ticket_id=ticket_id)

    # Get all admins for assignment
    admins = User.objects.filter(is_admin=True)

    context = {
        "ticket": ticket,
        "replies": replies,
        "admins": admins,
    }

    return render(request, "superadmin/support_ticket_detail.html", context)
