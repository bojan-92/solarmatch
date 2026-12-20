from django.contrib.auth import password_validation
from rest_framework import serializers

from .models import Role, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "company_name", "role"]


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email", "password", "first_name", "last_name", "company_name", "role"]
        extra_kwargs = {
            "email": {"validators": []},
            "password": {"write_only": True, "trim_whitespace": False},
        }

    def validate_email(self, value):
        email = value.lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("User with this email is already registered.")
        return email

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def validate(self, attrs):
        is_installer = attrs["role"] == Role.INSTALLER
        company_name = attrs.get("company_name", "")
        if is_installer and not company_name:
            raise serializers.ValidationError(
                {"company_name": "Company name is required for installers."}
            )
        if not is_installer and company_name:
            raise serializers.ValidationError(
                {"company_name": "Only installers can have a company name."}
            )
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False)

    def validate_email(self, value):
        return value.lower()
