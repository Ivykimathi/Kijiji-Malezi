from rest_framework.permissions import BasePermission

from .models import Membership


class IsCircleMember(BasePermission):
    message = "Join this circle before viewing or contributing to its discussions."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        circle_id = view.kwargs.get("circle_pk")
        if circle_id is not None:
            return Membership.objects.filter(circle_id=circle_id, user=request.user).exists()
        post_id = view.kwargs.get("post_pk")
        if post_id is not None:
            return Membership.objects.filter(circle__posts__id=post_id, user=request.user).exists()
        return False
