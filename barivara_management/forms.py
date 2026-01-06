from django import forms
from .models import home, RentalRequest, ChatMessage, PropertyReview, RoommatePost


class PropertyForm(forms.ModelForm):
    class Meta:
        model = home
        exclude = ["user", "slug", "is_rented"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "Property title",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 4,
                    "placeholder": "Property description",
                }
            ),
            "location": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "Property location",
                }
            ),
            "home_type": forms.Select(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                }
            ),
            "bedrooms": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "min": 1,
                }
            ),
            "bathrooms": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "min": 1,
                }
            ),
            "area": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "step": "0.01",
                }
            ),
            "floor_number": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "min": 0,
                }
            ),
            "price": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "step": "0.01",
                }
            ),
            "discount": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "step": "0.01",
                }
            ),
            "amenities": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 3,
                    "placeholder": "Comma-separated list of amenities",
                }
            ),
            "power_backup": forms.CheckboxInput(attrs={"class": "rounded"}),
            "image1": forms.FileInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "accept": "image/*",
                }
            ),
            "image2": forms.FileInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "accept": "image/*",
                }
            ),
            "image3": forms.FileInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "accept": "image/*",
                }
            ),
            "video": forms.FileInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "accept": "video/*",
                }
            ),
        }


class RentalRequestForm(forms.ModelForm):
    class Meta:
        model = RentalRequest
        fields = ["rental_start_date", "rental_end_date", "message"]
        widgets = {
            "rental_start_date": forms.DateInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "type": "date",
                    "placeholder": "Start Date",
                }
            ),
            "rental_end_date": forms.DateInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "type": "date",
                    "placeholder": "End Date",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 4,
                    "placeholder": "Why do you want to rent this property? Any special requirements?",
                }
            ),
        }


class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ["message"]
        widgets = {
            "message": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "Type your message...",
                    "autocomplete": "off",
                }
            )
        }


class PropertyReviewForm(forms.ModelForm):
    class Meta:
        model = PropertyReview
        fields = ["rating", "title", "comment"]
        widgets = {
            "rating": forms.Select(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "Review title",
                }
            ),
            "comment": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 4,
                    "placeholder": "Share your experience with this property...",
                }
            ),
        }
        labels = {
            "rating": "Rating",
            "title": "Review Title",
            "comment": "Your Review",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["rating"].help_text = "Rate your overall experience"
        self.fields["comment"].help_text = (
            "Please provide detailed feedback about the property"
        )


class RoommatePostForm(forms.ModelForm):
    class Meta:
        model = RoommatePost
        fields = [
            "property",
            "title",
            "description",
            "rent_share",
            "available_from",
            "preferred_gender",
            "preferences",
            "contact_phone",
        ]
        widgets = {
            "property": forms.Select(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500"
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "e.g., Looking for a male roommate near Dhanmondi",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 4,
                    "placeholder": "Describe your living situation, expectations, and what you're looking for in a roommate...",
                }
            ),
            "rent_share": forms.NumberInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "step": "0.01",
                    "placeholder": "Monthly rent per person (৳)",
                }
            ),
            "available_from": forms.DateInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "type": "date",
                }
            ),
            "preferred_gender": forms.Select(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500"
                }
            ),
            "preferences": forms.Textarea(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "rows": 3,
                    "placeholder": "e.g., Non-smoker, Student, Working professional, Quiet person, etc.",
                }
            ),
            "contact_phone": forms.TextInput(
                attrs={
                    "class": "w-full border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500",
                    "placeholder": "+880 1XXX-XXXXXX",
                }
            ),
        }
        labels = {
            "property": "Property/Apartment",
            "title": "Post Title",
            "description": "Description",
            "rent_share": "Rent Share (Per Person)",
            "available_from": "Available From",
            "preferred_gender": "Preferred Gender",
            "preferences": "Additional Preferences",
            "contact_phone": "Contact Phone",
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Filter properties to only show properties that the user has rented
        if user:
            from .models import Booking

            # Show only properties where user has approved bookings
            approved_property_ids = (
                Booking.objects.filter(
                    rental_request__tenant=user, rental_request__status="approved"
                )
                .values_list("rental_request__property_id", flat=True)
                .distinct()
            )

            self.fields["property"].queryset = home.objects.filter(
                id__in=approved_property_ids, home_type="student_rent"
            )

        # Add help text
        self.fields["title"].help_text = "A catchy title to attract potential roommates"
        self.fields["rent_share"].help_text = "Monthly rent amount per person"
        self.fields["preferred_gender"].help_text = "Gender preference for roommate"
        self.fields["contact_phone"].help_text = (
            "Your contact number for interested people"
        )
