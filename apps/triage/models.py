from django.db import models
from django.conf import settings


class Facility(models.Model):
    LEVEL_CHOICES = [
        ("dispensary", "Dispensary"),
        ("health_center", "Health Centre"),
        ("county_hospital", "County Hospital"),
        ("referral_hospital", "Referral Hospital"),
        ("private_clinic", "Private Clinic"),
    ]
    name = models.CharField(max_length=200)
    level = models.CharField(max_length=30, choices=LEVEL_CHOICES)
    county = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    phone = models.CharField(max_length=20, blank=True)
    services = models.TextField(blank=True)
    has_emergency = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["county", "name"]
        verbose_name_plural = "Facilities"

    def __str__(self):
        return f"{self.name} ({self.get_level_display()})"


class Patient(models.Model):
    GENDER_CHOICES = [("male", "Male"), ("female", "Female"), ("other", "Other")]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="patient_profile", null=True, blank=True,
    )
    name = models.CharField(max_length=200)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (age {self.age})"


class TriageCase(models.Model):
    URGENCY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    STATUS_CHOICES = [
        ("open", "Open"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
        ("referred", "Referred"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="triage_cases",
    )
    # Doctor assigned to review this case
    assigned_doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="assigned_cases",
        limit_choices_to={"role": "doctor"},
    )
    patient = models.ForeignKey(
        Patient, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="triage_cases",
    )
    symptoms_text = models.TextField()
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES)
    confidence = models.FloatField(default=0.0)
    recommendation = models.TextField(blank=True)
    recommended_facility = models.ForeignKey(
        Facility, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="triage_cases",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Case #{self.pk} – {self.urgency.upper()} ({self.user})"


class ClinicalNote(models.Model):
    """Notes added by a doctor to a triage case."""
    triage_case = models.ForeignKey(
        TriageCase, on_delete=models.CASCADE, related_name="clinical_notes"
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="clinical_notes", limit_choices_to={"role": "doctor"},
    )
    note = models.TextField()
    diagnosis = models.CharField(max_length=300, blank=True)
    prescription = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note by Dr.{self.doctor.full_name} on Case #{self.triage_case.pk}"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
        ("completed", "Completed"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="appointments",
    )
    assigned_doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="doctor_appointments",
        limit_choices_to={"role": "doctor"},
    )
    triage_case = models.ForeignKey(
        TriageCase, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="appointments",
    )
    facility = models.ForeignKey(
        Facility, on_delete=models.CASCADE, related_name="appointments"
    )
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-appointment_date"]

    def __str__(self):
        return f"Appt #{self.pk} – {self.user} @ {self.facility} [{self.status}]"


class EmergencyCase(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("dispatched", "Dispatched"),
        ("resolved", "Resolved"),
        ("cancelled", "Cancelled"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="emergencies",
    )
    description = models.TextField()
    location_text = models.CharField(max_length=300)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    assigned_facility = models.ForeignKey(
        Facility, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="emergencies",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Emergency #{self.pk} – {self.user} [{self.status}]"
