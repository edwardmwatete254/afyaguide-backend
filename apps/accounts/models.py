from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ("patient", "Patient"),
        ("doctor", "Doctor"),
        ("admin", "Admin"),
    ]
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=[("male", "Male"), ("female", "Female"), ("other", "Other")],
        blank=True,
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="patient")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_full_name()} <{self.email}>"

    @property
    def full_name(self):
        return self.get_full_name() or self.username

    @property
    def is_doctor(self):
        return self.role == "doctor"

    @property
    def is_patient(self):
        return self.role == "patient"


class DoctorProfile(models.Model):
    SPECIALIZATION_CHOICES = [
        ("general", "General Practitioner"),
        ("pediatrics", "Pediatrics"),
        ("cardiology", "Cardiology"),
        ("orthopedics", "Orthopedics"),
        ("gynecology", "Gynecology & Obstetrics"),
        ("dermatology", "Dermatology"),
        ("neurology", "Neurology"),
        ("psychiatry", "Psychiatry"),
        ("surgery", "General Surgery"),
        ("emergency", "Emergency Medicine"),
        ("other", "Other"),
    ]
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="doctor_profile"
    )
    specialization = models.CharField(
        max_length=50, choices=SPECIALIZATION_CHOICES, default="general"
    )
    license_number = models.CharField(max_length=100, unique=True)
    facility = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    years_experience = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.user.full_name} — {self.get_specialization_display()}"
