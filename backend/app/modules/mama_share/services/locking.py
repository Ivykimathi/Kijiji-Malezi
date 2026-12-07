"""Row locking, so two people acting at the same moment cannot break the rules."""
from django.shortcuts import get_object_or_404

from ..models import DonationListing, DonationRequest


def lock_listing(listing_id):
    return get_object_or_404(DonationListing.objects.select_for_update(), pk=listing_id)


def lock_request_and_listing(request_id):
    """Always lock the listing first, then the request, to avoid deadlocks."""
    listing_id = get_object_or_404(DonationRequest, pk=request_id).listing_id
    listing = lock_listing(listing_id)
    donation_request = DonationRequest.objects.select_for_update().get(pk=request_id)
    return donation_request, listing
