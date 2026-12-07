"""Domain errors. DRF turns these into clean JSON responses."""
from rest_framework import status
from rest_framework.exceptions import APIException


class DonationError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Donation action failed."
    default_code = "donation_error"


class InvalidStatusChange(DonationError):
    status_code = status.HTTP_409_CONFLICT
    default_code = "invalid_status_change"


class ListingNotAvailable(DonationError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "This item is no longer available."
    default_code = "listing_not_available"


class DuplicateRequest(DonationError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "You already have a pending request for this item."
    default_code = "duplicate_request"


class OwnListingRequest(DonationError):
    default_detail = "You cannot request your own item."
    default_code = "own_listing_request"
