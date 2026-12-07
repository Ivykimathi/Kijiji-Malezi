"""Business logic for requests: submit, accept, reject, cancel."""
from django.db import transaction

from ..exceptions import DuplicateRequest, ListingNotAvailable, OwnListingRequest
from ..models import DonationRequest, ListingStatus, RequestStatus
from ..transitions import LISTING_TRANSITIONS, REQUEST_TRANSITIONS, move
from .locking import lock_listing, lock_request_and_listing


@transaction.atomic
def submit_request(listing_id, requester, message=""):
    """A request only asks for the item. It does not complete anything."""
    listing = lock_listing(listing_id)

    if listing.donor_id == requester.id:
        raise OwnListingRequest()
    if listing.status != ListingStatus.AVAILABLE or listing.is_expired:
        raise ListingNotAvailable()
    if listing.requests.filter(requester=requester, status=RequestStatus.REQUESTED).exists():
        raise DuplicateRequest()

    return DonationRequest.objects.create(listing=listing, requester=requester, message=message)


@transaction.atomic
def accept_request(request_id):
    """Reserve the item for one recipient and reject everyone else."""
    donation_request, listing = lock_request_and_listing(request_id)

    if listing.is_expired:
        raise ListingNotAvailable()

    move(donation_request, RequestStatus.ACCEPTED, REQUEST_TRANSITIONS)
    move(listing, ListingStatus.RESERVED, LISTING_TRANSITIONS)  # fails if already reserved
    donation_request.save(update_fields=["status", "updated_at"])
    listing.save(update_fields=["status"])

    listing.requests.filter(status=RequestStatus.REQUESTED).exclude(
        pk=donation_request.pk
    ).update(status=RequestStatus.REJECTED)
    return donation_request


@transaction.atomic
def reject_request(request_id):
    donation_request, _ = lock_request_and_listing(request_id)
    move(donation_request, RequestStatus.REJECTED, REQUEST_TRANSITIONS)
    donation_request.save(update_fields=["status", "updated_at"])
    return donation_request


@transaction.atomic
def cancel_request(request_id):
    """Requester backs out. If they were already accepted, the item opens up again."""
    donation_request, listing = lock_request_and_listing(request_id)
    was_holding_item = donation_request.status in (
        RequestStatus.ACCEPTED, RequestStatus.COLLECTION_ARRANGED,
    )

    move(donation_request, RequestStatus.CANCELLED, REQUEST_TRANSITIONS)
    donation_request.save(update_fields=["status", "updated_at"])

    if was_holding_item:
        move(listing, ListingStatus.AVAILABLE, LISTING_TRANSITIONS)
        listing.save(update_fields=["status"])
    return donation_request
