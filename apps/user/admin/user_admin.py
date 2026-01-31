from django.contrib import admin
from rangefilter.filters import DateTimeRangeFilterBuilder

from apps.user.models.profile_model import UserAddress, UserProfile
from apps.user.models.rbac_permission_model import RBACPermission
from apps.user.models.role_model import Role
from apps.user.models.user_model import User


# <<------------------------------------RBAC Permission Admin---------------------------------------->>
@admin.register(RBACPermission)
class RBACPermissionAdmin(admin.ModelAdmin):
    list_display = ("pk", "name", "code", "active_status", "created_at", "updated_at")
    list_filter = (
        "active_status",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("pk", "name", "code")
    ordering = ("-pk",)
    list_per_page = 20


# <<------------------------------------Role Admin---------------------------------------->>
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("pk", "name", "description", "active_status", "created_at", "updated_at")
    list_filter = (
        "active_status",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("name", "description")
    ordering = ("-pk",)


# <<------------------------------------User Admin---------------------------------------->>
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("pk", "username", "email", "is_active", "is_staff", "is_deleted", "created_at", "updated_at")
    list_filter = (
        "is_active",
        "is_staff",
        "is_deleted",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("pk", "username", "email")
    ordering = ("-pk",)
    list_per_page = 20


# <<------------------------------------User Profile Admin---------------------------------------->>
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        "pk",
        "user",
        "first_name",
        "last_name",
        "gender",
        "profile_photo",
        "date_of_birth",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "gender",
        "is_deleted",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("pk", "user", "first_name", "last_name", "gender", "profile_photo", "date_of_birth")
    ordering = ("-pk",)
    list_per_page = 20


# <<------------------------------------User Address Admin---------------------------------------->>
@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = (
        "pk",
        "user",
        "address",
        "address_type",
        "city",
        "state",
        "country",
        "zip_code",
        "latitude",
        "longitude",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "address_type",
        "is_deleted",
        ("created_at", DateTimeRangeFilterBuilder()),
        ("updated_at", DateTimeRangeFilterBuilder()),
    )
    search_fields = ("pk", "user", "address", "city", "state", "country", "zip_code")
    ordering = ("-pk",)
    list_per_page = 20
