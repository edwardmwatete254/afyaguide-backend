from django.contrib import admin
from .models import Referral


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "facility", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["user__email", "facility__name"]
