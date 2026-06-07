from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from .models import Facility, TriageCase, ClinicalNote, Appointment, EmergencyCase
from .serializers import (
    FacilitySerializer,
    TriageCaseSerializer,
    TriageAssessSerializer,
    ClinicalNoteSerializer,
    AppointmentSerializer,
    EmergencyCaseSerializer,
)
from .ml.inference import assess_symptoms, get_model_meta


# ── Custom permissions ─────────────────────────────────────────────────────────

class IsDoctor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "doctor"


# ── Facilities ─────────────────────────────────────────────────────────────────

class FacilityListView(generics.ListAPIView):
    serializer_class = FacilitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Facility.objects.filter(is_active=True)
        county    = self.request.query_params.get("county")
        level     = self.request.query_params.get("level")
        emergency = self.request.query_params.get("emergency")
        search    = self.request.query_params.get("search")
        if county:
            qs = qs.filter(county__icontains=county)
        if level:
            qs = qs.filter(level=level)
        if emergency == "true":
            qs = qs.filter(has_emergency=True)
        if search:
            qs = qs.filter(name__icontains=search)
        return qs


class FacilityDetailView(generics.RetrieveAPIView):
    serializer_class = FacilitySerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Facility.objects.filter(is_active=True)


# ── Triage (patient) ───────────────────────────────────────────────────────────

class TriageAssessView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = TriageAssessSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        symptoms_text = serializer.validated_data["symptoms_text"]
        result = assess_symptoms(symptoms_text)

        # Find best matching facility
        facility = Facility.objects.filter(
            level=result["facility_level"], is_active=True
        ).first()

        # Create the triage case
        triage_case = TriageCase.objects.create(
            user=request.user,
            symptoms_text=symptoms_text,
            urgency=result["urgency"],
            confidence=result["confidence"],
            recommendation=result["recommendation"],
            recommended_facility=facility,
        )

        # Auto-create a Referral when a facility is recommended
        if facility:
            from apps.referrals.models import Referral
            Referral.objects.get_or_create(
                user=request.user,
                triage_case=triage_case,
                facility=facility,
                defaults={
                    "reason": (
                        f"Automatically referred based on triage assessment. "
                        f"Urgency: {result['urgency'].upper()}. "
                        f"{result['recommendation']}"
                    ),
                    "status": "pending",
                },
            )

        return Response(
            TriageCaseSerializer(triage_case).data,
            status=status.HTTP_201_CREATED,
        )


class TriageCaseListView(generics.ListAPIView):
    serializer_class = TriageCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            TriageCase.objects.filter(user=self.request.user)
            .select_related("recommended_facility", "assigned_doctor")
            .prefetch_related("clinical_notes")
        )


class TriageCaseDetailView(generics.RetrieveAPIView):
    serializer_class = TriageCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TriageCase.objects.filter(user=self.request.user)


class TriageModelStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_model_meta())


# ── Triage (doctor) ────────────────────────────────────────────────────────────

class DoctorPatientListView(generics.ListAPIView):
    serializer_class = TriageCaseSerializer
    permission_classes = [IsDoctor]

    def get_queryset(self):
        qs = TriageCase.objects.select_related(
            "user", "recommended_facility", "assigned_doctor"
        ).prefetch_related("clinical_notes")

        status_filter  = self.request.query_params.get("status")
        urgency_filter = self.request.query_params.get("urgency")
        assigned       = self.request.query_params.get("assigned")

        if assigned == "me":
            qs = qs.filter(assigned_doctor=self.request.user)
        if status_filter:
            qs = qs.filter(status=status_filter)
        if urgency_filter:
            qs = qs.filter(urgency=urgency_filter)
        return qs


class DoctorCaseDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = TriageCaseSerializer
    permission_classes = [IsDoctor]
    queryset = TriageCase.objects.select_related(
        "user", "recommended_facility", "assigned_doctor"
    ).prefetch_related("clinical_notes")

    def partial_update(self, request, *args, **kwargs):
        case = self.get_object()

        if "assign_self" in request.data:
            case.assigned_doctor = request.user
            case.status = "in_progress"
            case.save()
            return Response(TriageCaseSerializer(case).data)

        allowed = {"status", "notes"}
        for field, value in request.data.items():
            if field in allowed:
                setattr(case, field, value)
        case.save()
        return Response(TriageCaseSerializer(case).data)


class DoctorAppointmentListView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsDoctor]

    def get_queryset(self):
        qs = Appointment.objects.select_related(
            "user", "facility", "assigned_doctor", "triage_case"
        )
        if self.request.query_params.get("assigned") == "me":
            qs = qs.filter(assigned_doctor=self.request.user)
        return qs


class DoctorAppointmentUpdateView(generics.UpdateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsDoctor]
    queryset = Appointment.objects.all()

    def partial_update(self, request, *args, **kwargs):
        appt = self.get_object()
        new_status = request.data.get("status")
        if new_status in ["confirmed", "completed", "cancelled"]:
            appt.status = new_status
            if new_status == "confirmed":
                appt.assigned_doctor = request.user
            appt.save()
        return Response(AppointmentSerializer(appt).data)


class DoctorEmergencyListView(generics.ListAPIView):
    serializer_class = EmergencyCaseSerializer
    permission_classes = [IsDoctor]

    def get_queryset(self):
        return EmergencyCase.objects.select_related("assigned_facility").all()


# ── Clinical Notes ─────────────────────────────────────────────────────────────

class ClinicalNoteCreateView(generics.CreateAPIView):
    serializer_class = ClinicalNoteSerializer
    permission_classes = [IsDoctor]

    def perform_create(self, serializer):
        case_id = self.kwargs["case_id"]
        try:
            case = TriageCase.objects.get(pk=case_id)
        except TriageCase.DoesNotExist:
            raise PermissionDenied("Triage case not found.")
        serializer.save(doctor=self.request.user, triage_case=case)


class ClinicalNoteListView(generics.ListAPIView):
    serializer_class = ClinicalNoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        case_id = self.kwargs["case_id"]
        user = self.request.user
        if user.role == "doctor":
            return ClinicalNote.objects.filter(triage_case_id=case_id)
        return ClinicalNote.objects.filter(
            triage_case_id=case_id, triage_case__user=user
        )


# ── Appointments (patient) ─────────────────────────────────────────────────────

class AppointmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Appointment.objects.filter(user=self.request.user).select_related(
            "facility", "triage_case", "assigned_doctor"
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AppointmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Appointment.objects.filter(user=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


# ── Emergencies (patient) ──────────────────────────────────────────────────────

class EmergencyCaseListCreateView(generics.ListCreateAPIView):
    serializer_class = EmergencyCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return EmergencyCase.objects.filter(user=self.request.user).select_related(
            "assigned_facility"
        )

    def perform_create(self, serializer):
        facility = Facility.objects.filter(has_emergency=True, is_active=True).first()
        serializer.save(user=self.request.user, assigned_facility=facility)


class EmergencyCaseDetailView(generics.RetrieveAPIView):
    serializer_class = EmergencyCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return EmergencyCase.objects.filter(user=self.request.user)