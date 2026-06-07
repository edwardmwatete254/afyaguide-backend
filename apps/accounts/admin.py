from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, DoctorProfile


class DoctorProfileInline(admin.StackedInline):
    model = DoctorProfile
    can_delete = False
    verbose_name_plural = "Doctor Profile"
    fields = [
        "specialization", "license_number", "facility",
        "years_experience", "bio", "is_verified",
    ]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["email", "full_name", "role", "is_active", "created_at"]
    list_filter = ["role", "is_active", "gender"]
    search_fields = ["email", "first_name", "last_name", "username"]
    ordering = ["-created_at"]
    inlines = []

    def get_inlines(self, request, obj=None):
        if obj and obj.role == "doctor":
            return [DoctorProfileInline]
        return []

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {"fields": ("phone", "date_of_birth", "gender", "role", "avatar")}),
    )


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = [
        "user", "specialization", "license_number",
        "facility", "years_experience", "is_verified",
    ]
    list_filter = ["specialization", "is_verified"]
    search_fields = ["user__email", "user__first_name", "license_number"]
    list_editable = ["is_verified"]
