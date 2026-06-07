from django.urls import path
from .views import (
    # facilities
    FacilityListView, FacilityDetailView,
    # patient triage
    TriageAssessView, TriageCaseListView, TriageCaseDetailView, TriageModelStatusView,
    # doctor triage
    DoctorPatientListView, DoctorCaseDetailView,
    DoctorAppointmentListView, DoctorAppointmentUpdateView,
    DoctorEmergencyListView,
    # clinical notes
    ClinicalNoteCreateView, ClinicalNoteListView,
    # patient appointments
    AppointmentListCreateView, AppointmentDetailView,
    # patient emergencies
    EmergencyCaseListCreateView, EmergencyCaseDetailView,
)

urlpatterns = [
    # facilities
    path("facilities/", FacilityListView.as_view(), name="facility-list"),
    path("facilities/<int:pk>/", FacilityDetailView.as_view(), name="facility-detail"),

    # patient triage
    path("assess/", TriageAssessView.as_view(), name="triage-assess"),
    path("cases/", TriageCaseListView.as_view(), name="triage-list"),
    path("cases/<int:pk>/", TriageCaseDetailView.as_view(), name="triage-detail"),
    path("model-status/", TriageModelStatusView.as_view(), name="triage-model-status"),

    # clinical notes
    path("cases/<int:case_id>/notes/", ClinicalNoteListView.as_view(), name="note-list"),
    path("cases/<int:case_id>/notes/add/", ClinicalNoteCreateView.as_view(), name="note-add"),

    # patient appointments
    path("appointments/", AppointmentListCreateView.as_view(), name="appointment-list"),
    path("appointments/<int:pk>/", AppointmentDetailView.as_view(), name="appointment-detail"),

    # patient emergencies
    path("emergencies/", EmergencyCaseListCreateView.as_view(), name="emergency-list"),
    path("emergencies/<int:pk>/", EmergencyCaseDetailView.as_view(), name="emergency-detail"),

    # doctor endpoints
    path("doctor/cases/", DoctorPatientListView.as_view(), name="doctor-case-list"),
    path("doctor/cases/<int:pk>/", DoctorCaseDetailView.as_view(), name="doctor-case-detail"),
    path("doctor/appointments/", DoctorAppointmentListView.as_view(), name="doctor-appt-list"),
    path("doctor/appointments/<int:pk>/", DoctorAppointmentUpdateView.as_view(), name="doctor-appt-update"),
    path("doctor/emergencies/", DoctorEmergencyListView.as_view(), name="doctor-emergency-list"),
]
