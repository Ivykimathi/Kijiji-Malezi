"""Who is allowed to act. Says nothing about what state things are in."""
from rest_framework.permissions import BasePermission


class IsListingDonor(BasePermission):
    """obj is a DonationListing."""

    def has_object_permission(self, request, view, obj):
        return obj.donor_id == request.user.id


class IsRequestDonor(BasePermission):
    """obj is a DonationRequest; user must own the listing."""

    def has_object_permission(self, request, view, obj):
        return obj.listing.donor_id == request.user.id


class IsRequester(BasePermission):
    """obj is a DonationRequest; user must be the one who asked."""

    def has_object_permission(self, request, view, obj):
        return obj.requester_id == request.user.id


class IsRequestParticipant(BasePermission):
    """obj is a DonationRequest; user is the donor or the requester."""

    def has_object_permission(self, request, view, obj):
        return request.user.id in (obj.requester_id, obj.listing.donor_id)
