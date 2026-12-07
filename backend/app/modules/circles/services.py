from .models import Circle, Membership


def join_circle(*, circle: Circle, user) -> tuple[Membership, bool]:
    """Ensure a user is a member; safe to retry because membership is unique."""
    return Membership.objects.get_or_create(circle=circle, user=user)


def leave_circle(*, circle: Circle, user) -> bool:
    """Remove the user's membership, returning whether a row was removed."""
    deleted_count, _ = Membership.objects.filter(circle=circle, user=user).delete()
    return deleted_count > 0
