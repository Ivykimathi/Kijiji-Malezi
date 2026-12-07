"""Business logic for donation listings."""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from ..models import (
    OPEN_REQUEST_STATUSES, DonationListing, DonationRequest, ListingStatus, RequestStatus,
)
from ..transitions import LISTING_TRANSITIONS, move
from .locking import lock_listing


def create_listing(donor, title, description, days_valid):
    return DonationListing.objects.create(
        donor=donor,
        title=title,
        description=description,
        expires_at=timezone.now() + timedelta(days=days_valid),
    )


@transaction.atomic
def cancel_listing(listing_id):
    """Donor withdraws the item. Every open request on it is cancelled too."""
    listing = lock_listing(listing_id)
    move(listing, ListingStatus.CANCELLED, LISTING_TRANSITIONS)
    listing.save(update_fields=["status"])
    listing.requests.filter(status__in=OPEN_REQUEST_STATUSES).update(
        status=RequestStatus.CANCELLED
    )
    return listing


@transaction.atomic
def expire_overdue_listings():
    """Expire available items past their date. Run on a schedule."""
    overdue_ids = list(
        DonationListing.objects.select_for_update()
        .filter(status=ListingStatus.AVAILABLE, expires_at__lt=timezone.now())
        .values_list("pk", flat=True)
    )
    DonationRequest.objects.filter(
        listing_id__in=overdue_ids, status=RequestStatus.REQUESTED
    ).update(status=RequestStatus.CANCELLED)
    DonationListing.objects.filter(pk__in=overdue_ids).update(status=ListingStatus.EXPIRED)
    return len(overdue_ids)
