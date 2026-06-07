from django.db import models
from django.conf import settings
from apps.triage.models import Facility, TriageCase


class Referral(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("completed", "Completed"),
        ("declined", "Declined"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="referrals"
    )
    triage_case = models.ForeignKey(
        TriageCase, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="referrals"
    )
    facility = models.ForeignKey(
        Facility, on_delete=models.CASCADE, related_name="referrals"
    )
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Referral #{self.pk} – {self.user} → {self.facility} [{self.status}]"
