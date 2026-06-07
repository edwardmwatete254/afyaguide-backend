from django.contrib import admin
from .models import Facility, Patient, TriageCase, Appointment, EmergencyCase


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ["name", "level", "county", "has_emergency", "is_active"]
    list_filter = ["level", "county", "has_emergency", "is_active"]
    search_fields = ["name", "county"]


@admin.register(TriageCase)
class TriageCaseAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "urgency", "status", "created_at"]
    list_filter = ["urgency", "status"]
    search_fields = ["user__email", "symptoms_text"]
    readonly_fields = ["urgency", "confidence", "recommendation", "created_at"]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "facility", "appointment_date", "status"]
    list_filter = ["status"]
    search_fields = ["user__email", "facility__name"]


@admin.register(EmergencyCase)
class EmergencyCaseAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "status", "assigned_facility", "created_at"]
    list_filter = ["status"]
    search_fields = ["user__email", "description"]


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ["name", "age", "gender", "phone"]
