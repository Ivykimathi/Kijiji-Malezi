"""The lifecycle rules: which status can move to which. Nothing else."""
from .exceptions import InvalidStatusChange
from .models import ListingStatus as L
from .models import RequestStatus as R

LISTING_TRANSITIONS = {
    L.AVAILABLE: {L.RESERVED, L.CANCELLED, L.EXPIRED},
    L.RESERVED: {L.AVAILABLE, L.COMPLETED, L.CANCELLED},
    L.COMPLETED: set(),
    L.CANCELLED: set(),
    L.EXPIRED: set(),
}

REQUEST_TRANSITIONS = {
    R.REQUESTED: {R.ACCEPTED, R.REJECTED, R.CANCELLED},
    R.ACCEPTED: {R.COLLECTION_ARRANGED, R.CANCELLED},
    R.COLLECTION_ARRANGED: {R.COMPLETED, R.CANCELLED},
    R.REJECTED: set(),
    R.COMPLETED: set(),
    R.CANCELLED: set(),
}


def move(obj, new_status, rules):
    """Change obj.status if the rules allow it, otherwise raise. Does not save."""
    if new_status not in rules[obj.status]:
        raise InvalidStatusChange(f"Cannot change from '{obj.status}' to '{new_status}'.")
    obj.status = new_status
