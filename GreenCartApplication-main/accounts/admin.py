from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, FarmerProfile, CustomerProfile

# Unregister the default User admin if you want to customize it
# admin.site.unregister(User)

# Create inline admin for UserProfile
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

# Extend the default UserAdmin to include our UserProfile
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'get_role', 'get_approved', 'is_staff')
    list_filter = ('userprofile__role', 'userprofile__is_approved', 'is_staff')
    
    def get_role(self, obj):
        try:
            return obj.userprofile.role
        except UserProfile.DoesNotExist:
            return "No role"
    get_role.short_description = 'Role'
    
    def get_approved(self, obj):
        try:
            return obj.userprofile.is_approved
        except UserProfile.DoesNotExist:
            return False
    get_approved.short_description = 'Approved'
    get_approved.boolean = True

# Re-register User with our custom admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'farm_name', 'farm_location')
    search_fields = ('farm_name', 'farm_location')

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'shipping_address')
    search_fields = ('user_profile__user__username', 'shipping_address')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_approved', 'created_at')
    list_filter = ('role', 'is_approved')
    search_fields = ('user__username', 'user__email')