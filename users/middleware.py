from typing import Callable

from django.utils.deprecation import MiddlewareMixin


class ProfileMiddleware:
    """Ensure authenticated users have a `profile` attribute on the user object.

    This middleware will create a Profile if one does not exist and attach it
    to the `request.user` object as `request.user.profile`. It should be
    placed after Django's AuthenticationMiddleware so `request.user` is set.
    """

    def __init__(self, get_response: Callable):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            try:
                # Accessing request.user.profile may raise a DoesNotExist; ensure
                # a Profile exists and cache it on the user to avoid extra queries.
                from .models import Profile

                profile, _ = Profile.objects.get_or_create(user=user)
                # Cache on the user instance to prevent a second DB lookup
                setattr(user, 'profile', profile)
            except Exception:
                # Be defensive: don't let middleware break the request cycle.
                # If something unexpected happens, skip attaching profile.
                pass

        return self.get_response(request)
