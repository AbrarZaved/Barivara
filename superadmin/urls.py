from django.urls import path
from . import views

app_name = "superadmin"

urlpatterns = [
    # Dashboard
    path("", views.dashboard, name="dashboard"),
    # Users Management
    path("users/", views.users_list, name="users_list"),
    path("users/<int:user_id>/", views.user_detail, name="user_detail"),
    path(
        "users/<int:user_id>/toggle-status/",
        views.toggle_user_status,
        name="toggle_user_status",
    ),
    path("users/export-csv/", views.export_users_csv, name="export_users_csv"),
    # Properties Management
    path("properties/", views.properties_list, name="properties_list"),
    path(
        "properties/<int:property_id>/", views.property_detail, name="property_detail"
    ),
    path(
        "properties/<int:property_id>/delete/",
        views.delete_property,
        name="delete_property",
    ),
    path(
        "properties/export-csv/",
        views.export_properties_csv,
        name="export_properties_csv",
    ),
    # Featured Properties
    path("featured/", views.featured_properties_list, name="featured_properties"),
    path(
        "properties/<int:property_id>/feature/",
        views.feature_property,
        name="feature_property",
    ),
    path(
        "featured/<int:featured_id>/unfeature/",
        views.unfeature_property,
        name="unfeature_property",
    ),
    # Feature Requests
    path("feature-requests/", views.feature_requests_list, name="feature_requests"),
    path(
        "feature-requests/<int:request_id>/approve/",
        views.approve_feature_request,
        name="approve_feature_request",
    ),
    path(
        "feature-requests/<int:request_id>/reject/",
        views.reject_feature_request,
        name="reject_feature_request",
    ),
    # Notifications
    path("notifications/send/", views.send_notification, name="send_notification"),
    path("notifications/", views.notifications_list, name="notifications_list"),
    # Activity Logs
    path("activity-logs/", views.activity_logs, name="activity_logs"),
    # Feature Property Payment Callbacks
    path(
        "feature/payment/success/",
        views.feature_payment_success,
        name="feature_payment_success",
    ),
    path(
        "feature/payment/fail/", views.feature_payment_fail, name="feature_payment_fail"
    ),
    path(
        "feature/payment/cancel/",
        views.feature_payment_cancel,
        name="feature_payment_cancel",
    ),
    # Support Tickets
    path("support-tickets/", views.support_tickets_list, name="support_tickets_list"),
    path(
        "support-tickets/<int:ticket_id>/",
        views.support_ticket_detail,
        name="support_ticket_detail",
    ),
    # Platform Settings
]
