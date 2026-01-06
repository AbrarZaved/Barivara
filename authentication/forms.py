from django import forms
from django.contrib.auth.models import User
from .models import User as CustomUser


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Email",
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Password",
                "x-bind:type": "showPassword ? 'text' : 'password'",
            }
        )
    )


class UserRegisterForm(forms.Form):
    full_name = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Full Name",
            }
        )
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Email",
            }
        )
    )
    address = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Address",
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Password",
            }
        )
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Confirm Password",
            }
        )
    )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password")
        p2 = cleaned.get("confirm_password")

        if p1 != p2:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned


class OwnerRegisterForm(forms.Form):
    full_name = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Full Name",
            }
        )
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Email",
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "w-full border rounded px-4 py-2 focus:ring-2 focus:ring-blue-400",
                "placeholder": "Password",
            }
        )
    )

    home_title = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full border rounded px-4 py-2",
                "placeholder": "Home Title",
            }
        )
    )
    location = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full border rounded px-4 py-2",
                "placeholder": "Location",
            }
        )
    )
    description = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "class": "w-full border rounded px-4 py-2",
                "placeholder": "Home Description",
                "rows": 3,
            }
        )
    )
    want_to = forms.ChoiceField(
        choices=[("rent", "Rent"), ("sell", "Sell")], widget=forms.RadioSelect()
    )


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["name", "email", "phone", "address", "profile_picture"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Full Name"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control", "placeholder": "Email Address"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Phone Number"}
            ),
            "address": forms.Textarea(
                attrs={"class": "form-control", "rows": 3, "placeholder": "Address"}
            ),
            "profile_picture": forms.FileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
        }
