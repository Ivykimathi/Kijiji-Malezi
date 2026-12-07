"""Business logic for the handover: arrange collection, confirm completion."""
from django.db import transaction

from ..models import ListingStatus, RequestStatus
from ..transitions import LISTING_TRANSITIONS, REQUEST_TRANSITIONS, move
from .locking import lock_request_and_listing


@transaction.atomic
def arrange_collection(request_id, details):
    donation_request, _ = lock_request_and_listing(request_id)
    move(donation_request, RequestStatus.COLLECTION_ARRANGED, REQUEST_TRANSITIONS)
    donation_request.handover_details = details
    donation_request.save(update_fields=["status", "handover_details", "updated_at"])
    return donation_request


@transaction.atomic
def complete_donation(request_id):
    donation_request, listing = lock_request_and_listing(request_id)
    move(donation_request, RequestStatus.COMPLETED, REQUEST_TRANSITIONS)
    move(listing, ListingStatus.COMPLETED, LISTING_TRANSITIONS)
    donation_request.save(update_fields=["status", "updated_at"])
    listing.save(update_fields=["status"])
    return donation_request
