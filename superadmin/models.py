from django.db import models
from django.utils import timezone
from authentication.models import User
from barivara_management.models import home


class FeatureRequest(models.Model):
    """Owner requests to feature their property"""

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    home_property = models.ForeignKey(
        home, on_delete=models.CASCADE, related_name="feature_requests"
    )
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="feature_requests"
    )
    requested_days = models.IntegerField(
        default=30, help_text="Number of days to feature"
    )
    message = models.TextField(
        blank=True, null=True, help_text="Optional message from owner"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_feature_requests",
    )
    admin_notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-requested_at"]
        indexes = [
            models.Index(fields=["status", "-requested_at"]),
        ]

    def __str__(self):
        return f"{self.home_property.title} - {self.status}"


class FeaturedProperty(models.Model):
    """Properties featured on homepage by admin (paid feature)"""

    home_property = models.OneToOneField(
        home, on_delete=models.CASCADE, related_name="featured_listing"
    )
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="featured_properties"
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Amount paid by owner",
    )
    payment_method = models.CharField(max_length=50, default="SSLCommerz", blank=True)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    featured_from = models.DateTimeField(default=timezone.now)
    featured_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("completed", "Completed"),
            ("failed", "Failed"),
        ],
        default="pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-featured_from"]
        indexes = [
            models.Index(fields=["is_active", "-featured_from"]),
        ]

    def __str__(self):
        return (
            f"{self.home_property.title} - Featured until {self.featured_until.date()}"
        )

    @property
    def is_expired(self):
        return timezone.now() > self.featured_until


class FeatureTransaction(models.Model):
    """Track feature property payment transactions"""

    PAYMENT_STATUS = [
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
    ]

    featured_property = models.ForeignKey(
        FeaturedProperty,
        on_delete=models.CASCADE,
        related_name="transactions",
        null=True,
        blank=True,
    )
    property = models.ForeignKey(
        home, on_delete=models.CASCADE, related_name="feature_transactions"
    )
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="feature_payments"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="pending")
    payment_method = models.CharField(max_length=50, blank=True)
    days = models.IntegerField(default=30, help_text="Number of days to feature")
    sslcommerz_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["owner", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.owner.name} - {self.property.title} - ৳{self.amount} ({self.status})"


class AdminNotification(models.Model):
    """Notifications sent by admin to users"""

    recipient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="admin_notifications"
    )
    sender_admin = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="sent_admin_notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=50,
        choices=[
            ("info", "Information"),
            ("warning", "Warning"),
            ("success", "Success"),
            ("error", "Error"),
            ("promotion", "Promotion"),
        ],
        default="info",
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} to {self.recipient.name}"


class PlatformSettings(models.Model):
    """Platform-wide settings managed by admin"""

    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True)
    updated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="settings_updates"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Platform Setting"
        verbose_name_plural = "Platform Settings"

    def __str__(self):
        return f"{self.key}: {self.value[:50]}"


class AdminActivityLog(models.Model):
    """Log of admin actions for audit trail"""

    admin = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="admin_activities"
    )
    action = models.CharField(max_length=100)
    target_model = models.CharField(max_length=100, blank=True)
    target_id = models.IntegerField(blank=True, null=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"]),
            models.Index(fields=["admin", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.admin.name if self.admin else 'Unknown'} - {self.action} at {self.created_at}"


class SupportTicket(models.Model):
    """Support ticket system for users to report issues"""

    STATUS_CHOICES = [
        ("open", "Open"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
        ("closed", "Closed"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]

    CATEGORY_CHOICES = [
        ("technical", "Technical Issue"),
        ("payment", "Payment Issue"),
        ("property", "Property Related"),
        ("account", "Account Issue"),
        ("feature_request", "Feature Request"),
        ("complaint", "Complaint"),
        ("other", "Other"),
    ]

    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="support_tickets"
    )
    subject = models.CharField(max_length=200)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    description = models.TextField()
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="medium"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")

    # Admin assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
        limit_choices_to={"is_admin": True},
    )

    # Attachments
    attachment = models.FileField(
        upload_to="ticket_attachments/",
        blank=True,
        null=True,
        help_text="Optional screenshot or document",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    # Admin response
    admin_notes = models.TextField(blank=True, null=True)
    resolution = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["priority", "status"]),
        ]

    def __str__(self):
        return f"#{self.ticket_number} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            # Generate unique ticket number
            import uuid

            self.ticket_number = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


class TicketReply(models.Model):
    """Replies to support tickets"""

    ticket = models.ForeignKey(
        SupportTicket, on_delete=models.CASCADE, related_name="replies"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="ticket_replies"
    )
    message = models.TextField()
    attachment = models.FileField(upload_to="ticket_replies/", blank=True, null=True)
    is_staff_reply = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name_plural = "Ticket Replies"

    def __str__(self):
        return f"Reply to {self.ticket.ticket_number} by {self.user.name}"
