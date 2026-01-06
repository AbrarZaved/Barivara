from django.contrib import admin
from .models import (
    Transaction,
    home,
    RentalRequest,
    ChatMessage,
    Notification,
    Booking,
    PropertyReview,
    RoommatePost,
    RoommateChat,
    RoommateApplication,
)

# Register your models here.


@admin.register(home)
class HomeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "home_type", "location", "price")
    search_fields = ("title", "location")
    list_filter = ("home_type", "location")


admin.site.register(RentalRequest)
admin.site.register(ChatMessage)
admin.site.register(Notification)
admin.site.register(Booking)


@admin.register(PropertyReview)
class PropertyReviewAdmin(admin.ModelAdmin):
    list_display = [
        "property",
        "reviewer",
        "rating",
        "is_verified",
        "is_approved",
        "created_at",
    ]
    list_filter = ["rating", "is_verified", "is_approved", "created_at"]
    search_fields = ["property__title", "reviewer__name", "comment"]
    list_editable = ["is_approved"]
    readonly_fields = ["is_verified", "created_at", "updated_at"]


@admin.register(RoommatePost)
class RoommatePostAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "poster",
        "property",
        "rent_share",
        "preferred_gender",
        "available_from",
        "is_active",
        "created_at",
    ]
    list_filter = ["preferred_gender", "is_active", "created_at", "available_from"]
    search_fields = [
        "title",
        "description",
        "poster__name",
        "poster__email",
        "property__title",
        "property__location",
    ]
    list_editable = ["is_active"]
    readonly_fields = ["created_at", "updated_at"]
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Post Information",
            {"fields": ("title", "description", "poster", "property")},
        ),
        (
            "Requirements",
            {
                "fields": (
                    "rent_share",
                    "available_from",
                    "preferred_gender",
                    "preferences",
                )
            },
        ),
        ("Contact", {"fields": ("contact_phone",)}),
        ("Status", {"fields": ("is_active", "created_at", "updated_at")}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("poster", "property")


@admin.register(RoommateChat)
class RoommateChatAdmin(admin.ModelAdmin):
    list_display = ["id", "roommate_post", "sender", "timestamp", "is_read"]
    list_filter = ["is_read", "timestamp"]
    search_fields = ["message", "sender__name", "roommate_post__title"]
    readonly_fields = ["timestamp"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("roommate_post", "sender")


@admin.register(RoommateApplication)
class RoommateApplicationAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "applicant",
        "roommate_post",
        "status",
        "created_at",
    ]
    list_filter = ["status", "created_at"]
    search_fields = ["applicant__name", "roommate_post__title", "message"]
    list_editable = ["status"]
    readonly_fields = ["created_at", "updated_at"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("applicant", "roommate_post")

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):

    readonly_fields = ["created_at", "updated_at"]
