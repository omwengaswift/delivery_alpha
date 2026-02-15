from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend
from .models import Profile

UserModel = get_user_model()


class EmailAuthBackend(BaseBackend):
    """Authenticate using an e-mail address (case-insensitive).

    This backend uses the project's user model (via get_user_model) and
    performs a case-insensitive lookup on email.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        user = UserModel.objects.filter(email__iexact=username).first()
        if user and user.check_password(password):
            return user
        return None

    def get_user(self, user_id):
        try:
            return UserModel.objects.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None


def create_profile(backend, user, *args, **kwargs):
    """Create user profile for social authentication pipeline."""

    Profile.objects.get_or_create(user=user)