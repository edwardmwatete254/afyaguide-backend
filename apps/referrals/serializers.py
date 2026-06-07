from rest_framework import serializers
from apps.triage.models import Facility, TriageCase
from apps.triage.serializers import FacilitySerializer, TriageCaseSerializer
from .models import Referral


class ReferralSerializer(serializers.ModelSerializer):
    facility = FacilitySerializer(read_only=True)
    facility_id = serializers.PrimaryKeyRelatedField(
        queryset=Facility.objects.filter(is_active=True),
        source="facility",
        write_only=True,
        required=False,
    )
    triage_case = TriageCaseSerializer(read_only=True)
    triage_case_id = serializers.PrimaryKeyRelatedField(
        queryset=TriageCase.objects.all(),
        source="triage_case",
        write_only=True,
        required=False,
        allow_null=True,
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Referral
        fields = [
            "id", "facility", "facility_id",
            "triage_case", "triage_case_id",
            "reason", "status", "status_display",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]