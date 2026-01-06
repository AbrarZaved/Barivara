from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("properties", csrf_exempt(views.properties), name="properties"),
    path("property/<str:slug>", views.view_property, name="view_property"),
    path("student", views.student, name="student"),
    path("real-estate", views.real_estate, name="real_estate"),
    path("property/add/", views.add_property, name="add_property"),
    path("property/edit/<int:property_id>/", views.edit_property, name="edit_property"),
    path(
        "property/delete/<int:property_id>/",
        views.delete_property,
        name="delete_property",
    ),
    path(
        "property/detail/<int:property_id>/",
        views.property_detail,
        name="property_detail",
    ),
    path(
        "rental/request/<int:property_id>/", views.request_rental, name="request_rental"
    ),
    path("rental/my-requests/", views.my_rental_requests, name="my_rental_requests"),
    path("rental/manage/", views.manage_rental_requests, name="manage_rental_requests"),
    path(
        "rental/handle/<int:request_id>/",
        views.handle_rental_request,
        name="handle_rental_request",
    ),
    path("chat/<int:request_id>/", views.chat_with_owner, name="chat_with_owner"),
    # Reviews
    path("property/<int:property_id>/add-review/", views.add_review, name="add_review"),
    path("review/<int:review_id>/edit/", views.edit_review, name="edit_review"),
    path("review/<int:review_id>/delete/", views.delete_review, name="delete_review"),
    # Roommate Finder
    path("roommates/", views.roommate_posts, name="roommate_posts"),
    path("roommates/create/", views.create_roommate_post, name="create_roommate_post"),
    path(
        "roommates/<int:post_id>/edit/",
        views.edit_roommate_post,
        name="edit_roommate_post",
    ),
    path(
        "roommates/<int:post_id>/delete/",
        views.delete_roommate_post,
        name="delete_roommate_post",
    ),
    path(
        "roommates/<int:post_id>/toggle/",
        views.toggle_roommate_post_status,
        name="toggle_roommate_post_status",
    ),
    path("my-roommate-chats/", views.my_roommate_chats, name="my_roommate_chats"),
    path(
        "roommates/<int:post_id>/chat/",
        views.roommate_chat,
        name="roommate_chat",
    ),
    path(
        "roommates/<int:post_id>/chat/<int:chat_user_id>/",
        views.roommate_chat,
        name="roommate_chat_with_user",
    ),
    # Roommate Applications
    path(
        "roommates/<int:post_id>/apply/",
        views.apply_for_roommate,
        name="apply_for_roommate",
    ),
    path(
        "my-roommate-applications/",
        views.my_roommate_applications,
        name="my_roommate_applications",
    ),
    path(
        "roommate-application/<int:application_id>/<str:action>/",
        views.handle_roommate_application,
        name="handle_roommate_application",
    ),
    # Feature Requests
    path(
        "property/<int:property_id>/request-feature/",
        views.request_feature,
        name="request_feature",
    ),
    # Notifications
    path("notifications/", views.notifications_list, name="notifications_list"),
    path(
        "notifications/<int:notification_id>/read/",
        views.mark_notification_read,
        name="mark_notification_read",
    ),
    path(
        "notifications/mark-all-read/",
        views.mark_all_notifications_read,
        name="mark_all_notifications_read",
    ),
    path(
        "notifications/<int:notification_id>/delete/",
        views.delete_notification,
        name="delete_notification",
    ),
    path(
        "notifications/clear-all/",
        views.clear_all_notifications,
        name="clear_all_notifications",
    ),
    # Payment Gateway
    path(
        "property/<int:property_id>/book-now/",
        views.initiate_payment,
        name="initiate_payment",
    ),
    path("payment/success/", views.payment_success, name="payment_success"),
    path("payment/fail/", views.payment_fail, name="payment_fail"),
    path("payment/cancel/", views.payment_cancel, name="payment_cancel"),
    # Support Tickets
    path("support/create/", views.create_support_ticket, name="create_support_ticket"),
    path("support/my-tickets/", views.my_support_tickets, name="my_support_tickets"),
    path(
        "support/ticket/<int:ticket_id>/",
        views.support_ticket_detail,
        name="support_ticket_detail",
    ),
    path(
        "support/ticket/<int:ticket_id>/close/",
        views.close_support_ticket,
        name="close_support_ticket",
    ),
    path("contact/", views.contact_us, name="contact_us"),
    # Other
    path("service", views.service, name="service"),
]
