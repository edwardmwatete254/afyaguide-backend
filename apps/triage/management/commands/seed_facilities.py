from django.core.management.base import BaseCommand
from apps.triage.models import Facility

SEED_DATA = [
    {"name": "Karatina Dispensary", "level": "dispensary", "county": "Nyeri", "latitude": -0.4702, "longitude": 37.1276, "services": "General outpatient services", "has_emergency": False},
    {"name": "Mathira Health Centre", "level": "health_center", "county": "Nyeri", "latitude": -0.3810, "longitude": 36.9654, "services": "Maternal and child health, outpatient", "has_emergency": False},
    {"name": "Nyeri County Hospital", "level": "county_hospital", "county": "Nyeri", "latitude": -0.4170, "longitude": 36.9515, "services": "Emergency, inpatient, diagnostics", "has_emergency": True},
    {"name": "Kenyatta National Hospital", "level": "referral_hospital", "county": "Nairobi", "latitude": -1.3016, "longitude": 36.8072, "services": "Specialized referral services", "has_emergency": True},
    {"name": "Nairobi West Hospital", "level": "county_hospital", "county": "Nairobi", "latitude": -1.3114, "longitude": 36.8261, "services": "Emergency, surgery, diagnostics", "has_emergency": True},
    {"name": "Pumwani Maternity Hospital", "level": "county_hospital", "county": "Nairobi", "latitude": -1.2731, "longitude": 36.8479, "services": "Maternity, newborn care", "has_emergency": False},
    {"name": "Mombasa County Referral Hospital", "level": "referral_hospital", "county": "Mombasa", "latitude": -4.0435, "longitude": 39.6682, "services": "Specialist care, emergency", "has_emergency": True},
    {"name": "Kisumu County Hospital", "level": "county_hospital", "county": "Kisumu", "latitude": -0.0917, "longitude": 34.7679, "services": "Inpatient, emergency, diagnostics", "has_emergency": True},
    {"name": "Nakuru Level 5 Hospital", "level": "referral_hospital", "county": "Nakuru", "latitude": -0.2879, "longitude": 36.0719, "services": "Specialist referral, emergency", "has_emergency": True},
    {"name": "Machakos Level 5 Hospital", "level": "referral_hospital", "county": "Machakos", "latitude": -1.5177, "longitude": 37.2634, "services": "Emergency, inpatient, specialist", "has_emergency": True},
]


class Command(BaseCommand):
    help = "Seed sample Kenyan healthcare facilities"

    def handle(self, *args, **options):
        created = 0
        for item in SEED_DATA:
            _, was_created = Facility.objects.get_or_create(name=item["name"], defaults=item)
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seed complete. New facilities added: {created}"))
