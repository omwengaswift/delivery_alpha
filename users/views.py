from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .decorators import role_required
from .models import Profile
from .forms import UserRegistrationForm, UserEditForm, ProfileEditForm



def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Create a new user object but avoid saving it yet
            new_user = user_form.save(commit=False)
            # Set the chosen password
            new_user.set_password(user_form.cleaned_data['password'])
            # Save the User object
            new_user.save()
            # Profile creation is handled by the post_save signal

            return render(request, 'registration/register_done.html', {'new_user': new_user})
    else:
        user_form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'user_form': user_form})



@login_required
def dashboard(request):
    """Simple dispatcher that redirects users to the role-specific dashboard.

    If a user has no profile, redirect to login (shouldn't usually happen because
    signals create profiles on user creation).
    """
    profile = getattr(request.user, 'profile', None)
    if not profile:
        return redirect('login')

    # If the user hasn't completed initial setup (chosen role, etc.), send them to edit
    if not getattr(profile, 'is_setup', False):
        return redirect('edit')

    if profile.is_admin:
        return redirect('admin_dashboard')
    if profile.is_customer:
        return redirect('customer_dashboard')
    if profile.is_retailer:
        return redirect('retailer_dashboard')
    if profile.is_driver:
        return redirect('driver_dashboard')

    # Fallback
    return redirect('login')



@login_required
def edit(request):
    if request.method == 'POST':
        user_form = UserEditForm(
            instance = request.user,
            data = request.POST
        )
        profile_form = ProfileEditForm(
            instance = request.user.profile,
            data = request.POST,
            files = request.FILES
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile = profile_form.save()
            # mark profile as setup so subsequent logins route to the role dashboard
            profile.is_setup = True
            profile.save()
            messages.success(request, 'Profile updated successfully')
        else:
            messages.error(request, 'Error updating your profile')
    else:
        user_form = UserEditForm(instance = request.user)
        profile_form = ProfileEditForm(instance = request.user.profile)
    
    return render(
        request,
        'registration/edit.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        }
    )

def _role_view_factory(template_name):
    def _view(request):
        return render(request, template_name)
    return _view


# Create small role-restricted views via a factory to avoid repeating the same
# one-line render functions for each role.
admin_dashboard = role_required('admin')(_role_view_factory('dashboard/admin.html'))
customer_dashboard = role_required('customer')(_role_view_factory('dashboard/customer.html'))
retailer_dashboard = role_required('retailer')(_role_view_factory('dashboard/retailer.html'))
driver_dashboard = role_required('driver')(_role_view_factory('dashboard/driver.html'))