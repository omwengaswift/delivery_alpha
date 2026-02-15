from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    # Columns to show in the list view
    list_display = ['user', 'role', 'photo', 'address']

    # Add filters in the sidebar
    list_filter = ['role']

    # Add serach capability 
    search_fields = ['user__username', 'user__email', 'address']

    # Optimize selections for large User table
    raw_id_fields = ['user']