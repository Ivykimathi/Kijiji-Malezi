from django.contrib.auth.password_validation import validate_password
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import MemberProfile, User


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ("id", "email", "display_name", "password")
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        MemberProfile.objects.create(user=user)
        return user


class MemberProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemberProfile
        fields = ("life_stage",)


class CurrentUserSerializer(serializers.ModelSerializer):
    profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "display_name", "profile")
        read_only_fields = fields

    @extend_schema_field(MemberProfileSerializer(allow_null=True))
    def get_profile(self, user):
        try:
            profile = user.profile
        except MemberProfile.DoesNotExist:
            return None
        return MemberProfileSerializer(profile).data
