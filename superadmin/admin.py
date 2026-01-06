from django.contrib import admin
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


@admin.register(FeatureRequest)
class FeatureRequestAdmin(admin.ModelAdmin):
    list_display = [
        "home_property",
        "owner",
        "requested_days",
        "status",
        "requested_at",
    ]
    list_filter = ["status", "requested_at"]
    search_fields = ["home_property__title", "owner__name"]
    readonly_fields = ["requested_at", "reviewed_at"]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("home_property", "owner", "reviewed_by")
        )


@admin.register(FeaturedProperty)
class FeaturedPropertyAdmin(admin.ModelAdmin):
    list_display = [
        "home_property",
        "owner",
        "amount_paid",
        "featured_from",
        "featured_until",
        "is_active",
        "is_expired",
    ]
    list_filter = ["is_active", "featured_from", "featured_until"]
    search_fields = ["home_property__title", "owner__name", "transaction_id"]
    readonly_fields = ["created_at", "is_expired"]
    list_editable = ["is_active"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("home_property", "owner")


@admin.register(FeatureTransaction)
class FeatureTransactionAdmin(admin.ModelAdmin):
    list_display = [
        "transaction_id",
        "property",
        "owner",
        "amount",
        "days",
        "status",
        "payment_method",
        "created_at",
    ]
    list_filter = ["status", "payment_method", "created_at"]
    search_fields = ["transaction_id", "property__title", "owner__name"]
    readonly_fields = ["created_at", "updated_at", "sslcommerz_data"]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("property", "owner", "featured_property")
        )


@admin.register(AdminNotification)
class AdminNotificationAdmin(admin.ModelAdmin):
    list_display = ["title", "recipient", "notification_type", "is_read", "created_at"]
    list_filter = ["notification_type", "is_read", "created_at"]
    search_fields = ["title", "message", "recipient__name", "recipient__email"]
    readonly_fields = ["created_at"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("recipient", "sender_admin")


@admin.register(PlatformSettings)
class PlatformSettingsAdmin(admin.ModelAdmin):
    list_display = ["key", "value_preview", "updated_by", "updated_at"]
    search_fields = ["key", "value", "description"]
    readonly_fields = ["updated_at"]

    def value_preview(self, obj):
        return obj.value[:100] + "..." if len(obj.value) > 100 else obj.value

    value_preview.short_description = "Value"


@admin.register(AdminActivityLog)
class AdminActivityLogAdmin(admin.ModelAdmin):
    list_display = ["admin", "action", "target_model", "target_id", "created_at"]
    list_filter = ["action", "target_model", "created_at"]
    search_fields = ["admin__name", "action", "description"]
    readonly_fields = ["created_at"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("admin")


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = [
        "ticket_number",
        "user",
        "subject",
        "category",
        "priority",
        "status",
        "created_at",
    ]
    list_filter = ["status", "priority", "category", "created_at"]
    search_fields = ["ticket_number", "subject", "user__name", "user__email"]
    readonly_fields = ["ticket_number", "created_at", "updated_at"]
    list_editable = ["status", "priority"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user", "assigned_to")


@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    list_display = ["ticket", "user", "is_staff_reply", "created_at"]
    list_filter = ["is_staff_reply", "created_at"]
    search_fields = ["ticket__ticket_number", "user__name", "message"]
    readonly_fields = ["created_at"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("ticket", "user")
