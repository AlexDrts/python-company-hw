from functools import wraps
from urllib.parse import urlencode

from django.shortcuts import redirect
from django.urls import reverse

from .auth import get_username


def login_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if get_username(request) is None:
            query = urlencode({'next': request.get_full_path()})
            return redirect(f"{reverse('accounts:login')}?{query}")
        return view(request, *args, **kwargs)
    return wrapper
