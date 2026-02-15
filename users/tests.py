from django.test import TestCase, Client
from django.contrib.auth import get_user_model

from .models import Profile
from django.test import RequestFactory
from django.http import HttpResponse
from django.urls import reverse
from django.core.exceptions import PermissionDenied

from .decorators import role_required
from types import SimpleNamespace


class ProfileMiddlewareTest(TestCase):
	def setUp(self):
		self.client = Client()
		User = get_user_model()
		self.user = User.objects.create_user(username='tester', password='testpass')

	def test_profile_attached_for_authenticated_user(self):
		# Log in the user using the test client
		self.client.login(username='tester', password='testpass')

		# Make a request to the homepage (middleware should run)
		response = self.client.get('/')

		# The request used by the test client is available as response.wsgi_request
		request_user = getattr(response, 'wsgi_request').user

		# The middleware should have created/attached a Profile instance
		self.assertTrue(hasattr(request_user, 'profile'), 'Authenticated user should have profile attached')
		self.assertIsInstance(request_user.profile, Profile)
		self.assertEqual(request_user.profile.user, self.user)

	def test_anonymous_has_no_profile(self):
		# Anonymous request should not have a profile attached by middleware
		response = self.client.get('/')
		request_user = getattr(response, 'wsgi_request').user
		self.assertFalse(hasattr(request_user, 'profile'))

	def test_existing_profile_attached(self):
		# If a profile already exists, middleware should attach that same instance
		profile, _ = Profile.objects.get_or_create(user=self.user)
		profile.role = 'retailer'
		profile.save()
		self.client.login(username='tester', password='testpass')
		response = self.client.get('/')
		request_user = getattr(response, 'wsgi_request').user
		self.assertTrue(hasattr(request_user, 'profile'))
		self.assertEqual(request_user.profile.id, profile.id)


class RoleRequiredDecoratorTest(TestCase):
	def setUp(self):
		self.factory = RequestFactory()
		User = get_user_model()
		self.admin = User.objects.create_user(username='admin', password='pass')
		self.cust = User.objects.create_user(username='cust', password='pass')

		# Ensure profiles exist (signals may already have created them)
		admin_profile, _ = Profile.objects.get_or_create(user=self.admin)
		admin_profile.role = 'admin'
		admin_profile.save()

		cust_profile, _ = Profile.objects.get_or_create(user=self.cust)
		cust_profile.role = 'customer'
		cust_profile.save()

	def _make_request(self, user):
		req = self.factory.get('/')
		req.user = user
		return req

	def test_decorator_allows_authorized_role(self):
		@role_required('admin')
		def view(request):
			return HttpResponse('ok')
		admin_profile = Profile.objects.get(user=self.admin)
		fake_user = SimpleNamespace(is_authenticated=True, profile=admin_profile)
		req = self._make_request(fake_user)
		resp = view(req)
		# authorized user should get the view response
		self.assertEqual(resp.status_code, 200)
		self.assertEqual(resp.content, b'ok')

	def test_decorator_redirects_unauthorized(self):
		@role_required('admin')
		def view(request):
			return HttpResponse('ok')
		cust_profile = Profile.objects.get(user=self.cust)
		fake_user = SimpleNamespace(is_authenticated=True, profile=cust_profile)
		req = self._make_request(fake_user)
		resp = view(req)
		# unauthorized user should be redirected to dashboard
		self.assertEqual(resp.status_code, 302)
		self.assertEqual(resp.url, reverse('dashboard'))

	def test_decorator_raises_when_requested(self):
		@role_required('admin', raise_exception=True)
		def view(request):
			return HttpResponse('ok')
		cust_profile = Profile.objects.get(user=self.cust)
		fake_user = SimpleNamespace(is_authenticated=True, profile=cust_profile)
		req = self._make_request(fake_user)
		with self.assertRaises(PermissionDenied):
			view(req)

