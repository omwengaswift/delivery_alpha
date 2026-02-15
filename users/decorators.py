from functools import wraps
from typing import Iterable
from django.shortcuts import redirect
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse


def role_required(roles, login_url: str = 'login', raise_exception: bool = False):
    """Decorator factory to restrict a view to one or more profile roles.

    Args:
      roles: a single role string (e.g. 'driver') or an iterable of role strings.
      login_url: name of the login URL to redirect anonymous users to.
      raise_exception: if True, raise PermissionDenied for unauthorized users;
                       otherwise redirect to 'dashboard'.

    Behavior:
      - If the user is anonymous: redirect to login_url with ?next=...
      - If the user has no `profile` attribute: redirect to the 'edit' page
        (so they can complete setup).
      - If the user's profile has any truthy attribute named `is_<role>` for any
        role in `roles`, allow the request.
      - Otherwise: raise PermissionDenied (if raise_exception=True) or redirect
        to 'dashboard'.
    """
    # Normalize roles to a set of strings
    if isinstance(roles, str):
        allowed = {roles}
    else:
        try:
            allowed = set(roles)
        except TypeError:
            allowed = {roles}

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            user = getattr(request, 'user', None)

            # 1) Not authenticated -> send to login
            if not (user and user.is_authenticated):
                login_path = reverse(login_url)
                return redirect(f'{login_path}?next={request.path}')

            # 2) Missing profile -> send to profile edit so user can complete setup
            profile = getattr(user, 'profile', None)
            if profile is None:
                return redirect('edit')

            # 3) Check any allowed role property (is_<role>)
            for role in allowed:
                if getattr(profile, f'is_{role}', False):
                    return view_func(request, *args, **kwargs)

            # 4) Not authorized
            if raise_exception:
                raise PermissionDenied()
            return redirect('dashboard')

        return _wrapped

    return decorator
