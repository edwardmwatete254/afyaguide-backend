from rest_framework import generics, permissions
from .models import Referral
from .serializers import ReferralSerializer


class ReferralListCreateView(generics.ListCreateAPIView):
    serializer_class = ReferralSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Referral.objects.filter(user=self.request.user)
            .select_related("facility", "triage_case")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReferralDetailView(generics.RetrieveAPIView):
    serializer_class = ReferralSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Referral.objects.filter(user=self.request.user)
