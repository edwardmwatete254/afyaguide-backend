from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    LoginView, RegisterView, DoctorRegisterView,
    LogoutView, ProfileView, DoctorListView, DoctorProfileUpdateView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("register/", RegisterView.as_view(), name="register"),
    path("register/doctor/", DoctorRegisterView.as_view(), name="doctor-register"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("doctors/", DoctorListView.as_view(), name="doctor-list"),
    path("doctors/profile/", DoctorProfileUpdateView.as_view(), name="doctor-profile"),
]
