"""Read-only database queries."""
from django.db.models import Q
from django.utils import timezone

from .models import DonationListing, DonationRequest, ListingStatus


def available_listings():
    return DonationListing.objects.filter(
        status=ListingStatus.AVAILABLE, expires_at__gt=timezone.now()
    ).select_related("donor")


def listings_by_donor(user):
    return DonationListing.objects.filter(donor=user)


def requests_for_listing(listing):
    return listing.requests.select_related("requester")


def requests_made_by(user):
    return DonationRequest.objects.filter(requester=user).select_related("listing")


def requests_involving(user):
    """Requests the user made, or received as a donor."""
    return DonationRequest.objects.filter(
        Q(requester=user) | Q(listing__donor=user)
    ).select_related("listing", "requester")
