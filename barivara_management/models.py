from django.db import models
from django.utils.text import slugify

from authentication.models import User

# Create your models here.


class home(models.Model):
    HOME_TYPES = [
        ("family_rent", "Family Rent"),
        ("student_rent", "Student Rent"),
        ("sale", "Sale"),
        ("real_estate", "Real Estate"),
        ("studio_apartment", "Studio Apartment"),
        ("others", "Others"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    home_type = models.CharField(max_length=50, choices=HOME_TYPES)
    title = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=100)
    image1 = models.ImageField(upload_to="home_images/")
    image2 = models.ImageField(upload_to="home_images/", null=True, blank=True)
    image3 = models.ImageField(upload_to="home_images/", null=True, blank=True)
    video = models.FileField(upload_to="home_videos/", null=True, blank=True)
    bedrooms = models.IntegerField(default=1)
    bathrooms = models.IntegerField(default=1)
    amenities = models.TextField(help_text="Comma separated list of amenities")
    floor_number = models.IntegerField(default=1)
    area = models.FloatField(help_text="Area in square feet")
    power_backup = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    slug = models.CharField(max_length=50, unique=True, blank=True)
    is_rented = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.location}"

    def save(self, *args, **kwargs):
        # Custom save logic can be added here
        if not self.slug:
            self.slug = slugify(self.title)
        if self.user.user_type != "owner":
            raise ValueError("Only owners can add homes.")
        if self.is_rented:
            self.is_available = False
        if self.is_available:
            self.is_rented = False
        super().save(*args, **kwargs)


class RentalRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("completed", "Completed"),
    ]

    property = models.ForeignKey(
        home, on_delete=models.CASCADE, related_name="rental_requests"
    )
    tenant = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="rental_requests"
    )
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_requests"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    requested_date = models.DateTimeField(auto_now_add=True)
    approved_date = models.DateTimeField(null=True, blank=True)
    rental_start_date = models.DateField(null=True, blank=True)
    rental_end_date = models.DateField(null=True, blank=True)
    message = models.TextField(blank=True, help_text="Message from tenant")
    owner_response = models.TextField(blank=True, help_text="Response from owner")
    payment_required = models.BooleanField(
        default=False, help_text="Whether payment is required after approval"
    )
    payment_completed = models.BooleanField(
        default=False, help_text="Whether 50% advance payment has been completed"
    )

    class Meta:
        ordering = ["-requested_date"]

    def __str__(self):
        return f"{self.tenant.name} - {self.property.title} ({self.status})"


class ChatMessage(models.Model):
    rental_request = models.ForeignKey(
        RentalRequest, on_delete=models.CASCADE, related_name="chat_messages"
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_active = models.BooleanField(
        default=True
    )  # To disable chat when property is approved

    class Meta:
        ordering = ["timestamp"]

    def __str__(self):
        return f"{self.sender.name}: {self.message[:50]}..."


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ("rental_request", "Rental Request"),
        ("request_approved", "Request Approved"),
        ("request_rejected", "Request Rejected"),
        ("new_message", "New Message"),
        ("booking_confirmed", "Booking Confirmed"),
        ("property_rented", "Property Rented"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    related_rental_request = models.ForeignKey(
        RentalRequest, on_delete=models.CASCADE, null=True, blank=True
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.name} - {self.title}"


class Booking(models.Model):
    BOOKING_STATUS = [
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    rental_request = models.OneToOneField(
        RentalRequest, on_delete=models.CASCADE, related_name="booking"
    )
    booking_date = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=BOOKING_STATUS, default="confirmed"
    )
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["-booking_date"]

    def __str__(self):
        return f"Booking: {self.rental_request.property.title} - {self.rental_request.tenant.name}"


class PropertyReview(models.Model):
    RATING_CHOICES = [
        (1, "1 - Poor"),
        (2, "2 - Fair"),
        (3, "3 - Good"),
        (4, "4 - Very Good"),
        (5, "5 - Excellent"),
    ]

    property = models.ForeignKey(home, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="property_reviews"
    )
    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="review",
        null=True,
        blank=True,
        help_text="Link to booking if review is from a tenant",
    )
    rating = models.IntegerField(choices=RATING_CHOICES)
    title = models.CharField(max_length=200)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_verified = models.BooleanField(
        default=False, help_text="Review from verified tenant"
    )
    is_approved = models.BooleanField(
        default=True, help_text="Admin approval for review"
    )

    class Meta:
        ordering = ["-created_at"]
        unique_together = ["property", "reviewer", "booking"]

    def __str__(self):
        return f"{self.reviewer.name} - {self.property.title} ({self.rating}/5)"

    def save(self, *args, **kwargs):
        # Auto-verify if reviewer has a booking for this property
        if self.booking and self.booking.rental_request.property == self.property:
            self.is_verified = True
        super().save(*args, **kwargs)


class RoommatePost(models.Model):
    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("any", "Any"),
    ]

    property = models.ForeignKey(
        home,
        on_delete=models.CASCADE,
        related_name="roommate_posts",
        help_text="The property where roommate is needed",
    )
    poster = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="roommate_posts"
    )
    title = models.CharField(max_length=200, help_text="Short title for the post")
    description = models.TextField(
        help_text="Detailed description about roommate requirements"
    )
    rent_share = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Monthly rent share per person",
    )
    available_from = models.DateField(help_text="Date when room will be available")
    preferred_gender = models.CharField(
        max_length=10, choices=GENDER_CHOICES, default="any"
    )
    preferences = models.TextField(
        blank=True,
        help_text="Additional preferences (e.g., non-smoker, student, professional)",
    )
    contact_phone = models.CharField(max_length=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "-created_at"]),
            models.Index(fields=["preferred_gender"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.property.location} (by {self.poster.name})"

    def save(self, *args, **kwargs):
        # Ensure only customers can post roommate requests
        if self.poster.user_type != "customer":
            raise ValueError("Only customers can post roommate requests.")
        super().save(*args, **kwargs)


class RoommateChat(models.Model):
    roommate_post = models.ForeignKey(
        RoommatePost, on_delete=models.CASCADE, related_name="chat_messages"
    )
    sender = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="sent_roommate_chats",
    )
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["timestamp"]
        indexes = [
            models.Index(fields=["roommate_post", "timestamp"]),
            models.Index(fields=["is_read", "sender"]),
        ]

    def __str__(self):
        return f"Chat on {self.roommate_post.title} - {self.sender.name} at {self.timestamp}"


class RoommateApplication(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    roommate_post = models.ForeignKey(
        RoommatePost, on_delete=models.CASCADE, related_name="applications"
    )
    applicant = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="roommate_applications",
    )
    message = models.TextField(help_text="Why you want to be a roommate")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ["roommate_post", "applicant"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["roommate_post", "status"]),
        ]

    def __str__(self):
        return f"{self.applicant.name} applied for {self.roommate_post.title} - {self.status}"


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ("roommate_application", "Roommate Application"),
        ("application_approved", "Application Approved"),
        ("application_rejected", "Application Rejected"),
        ("rental_request", "Rental Request"),
        ("chat_message", "Chat Message"),
        ("system", "System Notification"),
    ]

    recipient = models.ForeignKey(
        "authentication.User", on_delete=models.CASCADE, related_name="notifications"
    )
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(
        max_length=500, blank=True, help_text="URL to redirect when clicked"
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    # Optional references to related objects
    roommate_post = models.ForeignKey(
        RoommatePost,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    application = models.ForeignKey(
        RoommateApplication,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "-created_at"]),
            models.Index(fields=["recipient", "is_read"]),
            models.Index(fields=["notification_type", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient.name}"

    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=["is_read"])


class Transaction(models.Model):
    PAYMENT_STATUS = [
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
    ]

    property = models.ForeignKey(
        home, on_delete=models.CASCADE, related_name="transactions"
    )
    payer = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="payments_made",
        help_text="Customer making the payment",
    )
    owner = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="payments_received",
        help_text="Property owner receiving the payment",
    )
    rental_request = models.ForeignKey(
        RentalRequest,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="transactions",
        help_text="Linked rental request for this payment",
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Payment amount"
    )
    transaction_id = models.CharField(
        max_length=100, unique=True, help_text="SSLCommerz transaction ID"
    )
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="pending")
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        help_text="Payment method used (e.g., card, mobile banking)",
    )
    booking = models.OneToOneField(
        Booking,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transaction",
        help_text="Linked booking after successful payment",
    )
    sslcommerz_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full SSLCommerz response data for reference",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["payer", "-created_at"]),
            models.Index(fields=["owner", "-created_at"]),
            models.Index(fields=["transaction_id"]),
        ]

    def __str__(self):
        return (
            f"{self.payer.name} - {self.property.title} - {self.amount} ({self.status})"
        )
