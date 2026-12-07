"""Data only: tables, statuses and database rules. No business logic here."""
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class ListingStatus(models.TextChoices):
    AVAILABLE = "available"
    RESERVED = "reserved"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class RequestStatus(models.TextChoices):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COLLECTION_ARRANGED = "collection_arranged"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# A request in one of these states "owns" the listing
ACTIVE_REQUEST_STATUSES = [
    RequestStatus.ACCEPTED,
    RequestStatus.COLLECTION_ARRANGED,
    RequestStatus.COMPLETED,
]

# Requests that are still in progress (can be cancelled)
OPEN_REQUEST_STATUSES = [
    RequestStatus.REQUESTED,
    RequestStatus.ACCEPTED,
    RequestStatus.COLLECTION_ARRANGED,
]


class DonationListing(models.Model):
    donor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="donation_listings"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=ListingStatus.choices, default=ListingStatus.AVAILABLE
    )
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_expired(self):
        return self.expires_at < timezone.now()

    def __str__(self):
        return self.title


class DonationRequest(models.Model):
    listing = models.ForeignKey(
        DonationListing, on_delete=models.CASCADE, related_name="requests"
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="donation_requests"
    )
    status = models.CharField(
        max_length=25, choices=RequestStatus.choices, default=RequestStatus.REQUESTED
    )
    message = models.TextField(blank=True)
    handover_details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # Database safety net: a listing can never have two accepted recipients
            models.UniqueConstraint(
                fields=["listing"],
                condition=Q(status__in=ACTIVE_REQUEST_STATUSES),
                name="one_active_request_per_listing",
            ),
            # A member cannot have two pending requests for the same listing
            models.UniqueConstraint(
                fields=["listing", "requester"],
                condition=Q(status=RequestStatus.REQUESTED),
                name="one_pending_request_per_member",
            ),
        ]
