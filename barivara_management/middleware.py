"""
Middleware for handling notifications and messages across the entire project
"""

from .models import Notification, ChatMessage, RentalRequest
from django.db.models import Q


class NotificationMiddleware:
    """
    Middleware to inject unread notifications count and recent notifications
    into the template context for all requests.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Code to be executed for each request before the view is called
        if request.user.is_authenticated:
            # Get unread notifications count
            unread_count = Notification.objects.filter(
                recipient=request.user, is_read=False
            ).count()

            # Get recent unread notifications (last 10)
            recent_notifications = Notification.objects.filter(
                recipient=request.user, is_read=False
            )[:10]

            # Get unread messages count
            user_rental_requests = RentalRequest.objects.filter(
                Q(tenant=request.user) | Q(owner=request.user)
            ).distinct()

            total_unread_messages = 0
            for rental_req in user_rental_requests:
                # Determine who is the "other user" in the conversation
                other_user = (
                    rental_req.owner
                    if request.user == rental_req.tenant
                    else rental_req.tenant
                )
                # Count unread messages from the other user
                unread_count_for_req = ChatMessage.objects.filter(
                    rental_request=rental_req,
                    sender=other_user,
                    is_read=False,
                    is_active=True,
                ).count()
                total_unread_messages += unread_count_for_req

            # Inject into request for template access
            request.unread_notifications_count = unread_count
            request.recent_notifications = recent_notifications
            request.total_unread_messages = total_unread_messages
        else:
            request.unread_notifications_count = 0
            request.recent_notifications = []
            request.total_unread_messages = 0

        response = self.get_response(request)

        # Code to be executed for each request/response after the view is called
        return response


class NotificationContextProcessor:
    """
    Alternative context processor approach for notifications
    Use this if middleware doesn't work in your setup
    """

    @staticmethod
    def notifications(request):
        if request.user.is_authenticated:
            unread_count = Notification.objects.filter(
                recipient=request.user, is_read=False
            ).count()

            recent_notifications = Notification.objects.filter(
                recipient=request.user, is_read=False
            )[:10]

            return {
                "unread_notifications_count": unread_count,
                "recent_notifications": recent_notifications,
            }
        return {
            "unread_notifications_count": 0,
            "recent_notifications": [],
        }
