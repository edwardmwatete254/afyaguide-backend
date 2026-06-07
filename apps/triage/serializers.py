from rest_framework import serializers
from .models import Facility, Patient, TriageCase, ClinicalNote, Appointment, EmergencyCase


class FacilitySerializer(serializers.ModelSerializer):
    level_display = serializers.CharField(source="get_level_display", read_only=True)

    class Meta:
        model = Facility
        fields = [
            "id", "name", "level", "level_display", "county",
            "latitude", "longitude", "phone", "services",
            "has_emergency", "is_active",
        ]


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "name", "age", "gender", "phone", "created_at"]
        read_only_fields = ["id", "created_at"]


class ClinicalNoteSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = ClinicalNote
        fields = [
            "id", "doctor_name", "note", "diagnosis",
            "prescription", "follow_up_date", "created_at",
        ]
        read_only_fields = ["id", "doctor_name", "created_at"]

    def get_doctor_name(self, obj):
        return f"Dr. {obj.doctor.get_full_name()}"


class TriageCaseSerializer(serializers.ModelSerializer):
    recommended_facility = FacilitySerializer(read_only=True)
    urgency_display = serializers.CharField(source="get_urgency_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    clinical_notes = ClinicalNoteSerializer(many=True, read_only=True)
    assigned_doctor_name = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    patient_email = serializers.SerializerMethodField()

    class Meta:
        model = TriageCase
        fields = [
            "id", "symptoms_text", "urgency", "urgency_display",
            "confidence", "recommendation", "recommended_facility",
            "status", "status_display", "notes", "clinical_notes",
            "assigned_doctor_name", "patient_name", "patient_email",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "urgency", "confidence", "recommendation",
            "recommended_facility", "created_at", "updated_at",
        ]

    def get_assigned_doctor_name(self, obj):
        if obj.assigned_doctor:
            return f"Dr. {obj.assigned_doctor.get_full_name()}"
        return None

    def get_patient_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    def get_patient_email(self, obj):
        return obj.user.email


class TriageAssessSerializer(serializers.Serializer):
    symptoms_text = serializers.CharField(min_length=5, max_length=2000)
    age = serializers.IntegerField(min_value=0, max_value=130)
    gender = serializers.ChoiceField(choices=["male", "female", "other"])


class AppointmentSerializer(serializers.ModelSerializer):
    facility = FacilitySerializer(read_only=True)
    facility_id = serializers.PrimaryKeyRelatedField(
        queryset=Facility.objects.filter(is_active=True),
        source="facility", write_only=True,
    )
    triage_case_id = serializers.PrimaryKeyRelatedField(
        queryset=TriageCase.objects.all(),
        source="triage_case", write_only=True,
        required=False, allow_null=True,
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    assigned_doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id", "facility", "facility_id", "triage_case_id",
            "appointment_date", "reason", "status", "status_display",
            "assigned_doctor_name", "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]

    def get_assigned_doctor_name(self, obj):
        if obj.assigned_doctor:
            return f"Dr. {obj.assigned_doctor.get_full_name()}"
        return None

    def validate_triage_case_id(self, value):
        if value and value.user != self.context["request"].user:
            raise serializers.ValidationError("That triage case does not belong to you.")
        return value


class EmergencyCaseSerializer(serializers.ModelSerializer):
    assigned_facility = FacilitySerializer(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = EmergencyCase
        fields = [
            "id", "description", "location_text", "latitude", "longitude",
            "assigned_facility", "status", "status_display",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "assigned_facility", "status", "created_at", "updated_at"]
