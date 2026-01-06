from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def superadmin_required(view_func):
    """Decorator to ensure user is a superadmin (is_superuser=True)"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please login to access this page.")
            return redirect("login")

        if not request.user.is_superuser:
            messages.error(
                request, "You don't have permission to access the admin dashboard."
            )
            return redirect("index")

        return view_func(request, *args, **kwargs)

    return wrapper
