from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, DoctorProfile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "username", "first_name", "last_name",
            "password", "password2",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class DoctorRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)
    specialization = serializers.ChoiceField(
        choices=DoctorProfile.SPECIALIZATION_CHOICES, write_only=True
    )
    license_number = serializers.CharField(write_only=True)
    facility = serializers.CharField(write_only=True, required=False, allow_blank=True)
    years_experience = serializers.IntegerField(write_only=True, required=False, default=0)
    bio = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "username", "first_name", "last_name",
            "password", "password2",
            "specialization", "license_number", "facility",
            "years_experience", "bio",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def validate_license_number(self, value):
        if DoctorProfile.objects.filter(license_number=value).exists():
            raise serializers.ValidationError("This license number is already registered.")
        return value

    def create(self, validated_data):
        profile_data = {
            "specialization": validated_data.pop("specialization"),
            "license_number": validated_data.pop("license_number"),
            "facility": validated_data.pop("facility", ""),
            "years_experience": validated_data.pop("years_experience", 0),
            "bio": validated_data.pop("bio", ""),
        }
        user = User.objects.create_user(**validated_data, role="doctor")
        DoctorProfile.objects.create(user=user, **profile_data)
        return user


class DoctorProfileSerializer(serializers.ModelSerializer):
    specialization_display = serializers.CharField(
        source="get_specialization_display", read_only=True
    )

    class Meta:
        model = DoctorProfile
        fields = [
            "id", "specialization", "specialization_display",
            "license_number", "facility", "bio",
            "years_experience", "is_verified", "created_at",
        ]
        read_only_fields = ["id", "is_verified", "created_at"]


class UserProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    avatar_url = serializers.SerializerMethodField()
    doctor_profile = DoctorProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "username", "first_name", "last_name",
            "full_name", "phone", "date_of_birth", "gender", "role",
            "avatar", "avatar_url", "doctor_profile", "created_at",
        ]
        read_only_fields = ["id", "email", "role", "created_at"]

    def get_avatar_url(self, obj):
        request = self.context.get("request")
        if obj.avatar and request:
            return request.build_absolute_uri(obj.avatar.url)
        return None


class DoctorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing doctors."""
    doctor_profile = DoctorProfileSerializer(read_only=True)
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            "id", "full_name", "email", "phone",
            "doctor_profile",
        ]
