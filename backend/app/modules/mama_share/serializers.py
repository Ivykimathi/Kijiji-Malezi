"""Shape and validate data going in and out. No business rules."""
from rest_framework import serializers

from .models import DonationListing, DonationRequest


class ListingSerializer(serializers.ModelSerializer):
    donor_name = serializers.CharField(source="donor.get_username", read_only=True)

    class Meta:
        model = DonationListing
        fields = ["id", "title", "description", "status", "donor_name", "expires_at", "created_at"]


class ListingCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=150)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    days_valid = serializers.IntegerField(min_value=1, max_value=90, default=30)


class RequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DonationRequest
        fields = [
            "id", "listing", "requester", "status",
            "message", "handover_details", "created_at", "updated_at",
        ]


class RequestCreateSerializer(serializers.Serializer):
    message = serializers.CharField(required=False, allow_blank=True, default="")


class HandoverSerializer(serializers.Serializer):
    details = serializers.CharField()
