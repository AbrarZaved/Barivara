from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps


def owner_required(view_func):
    """
    Decorator that ensures only users with user_type='owner' can access the view
    """

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != "owner":
            messages.error(
                request, "Access denied. Only property owners can access this page."
            )
            return redirect("profile")
        return view_func(request, *args, **kwargs)

    return wrapper


def customer_required(view_func):
    """
    Decorator that ensures only users with user_type='customer' can access the view
    """

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != "customer":
            messages.error(request, "Access denied. This page is for customers only.")
            return redirect(
                "owner_dashboard" if request.user.user_type == "owner" else "profile"
            )
        return view_func(request, *args, **kwargs)

    return wrapper
