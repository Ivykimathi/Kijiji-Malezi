"""HTTP only: read the request, check permissions, call a service, return JSON."""
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import selectors
from .models import DonationListing
from .permissions import IsListingDonor, IsRequester, IsRequestDonor, IsRequestParticipant
from .serializers import (
    HandoverSerializer, ListingCreateSerializer, ListingSerializer,
    RequestCreateSerializer, RequestSerializer,
)
from .services import donation_requests, handovers, listings


class DonationListingViewSet(viewsets.GenericViewSet):
    queryset = DonationListing.objects.select_related("donor")
    serializer_class = ListingSerializer

    def get_permissions(self):
        donor_only = self.action == "cancel" or (
            self.action == "requests" and self.request.method == "GET"
        )
        classes = [IsAuthenticated, IsListingDonor] if donor_only else [IsAuthenticated]
        return [cls() for cls in classes]

    def list(self, request):
        """Browse available donations."""
        return Response(ListingSerializer(selectors.available_listings(), many=True).data)

    def create(self, request):
        data = ListingCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        listing = listings.create_listing(donor=request.user, **data.validated_data)
        return Response(ListingSerializer(listing).data, status=201)

    def retrieve(self, request, pk=None):
        return Response(ListingSerializer(self.get_object()).data)

    @action(detail=False, methods=["get"])
    def mine(self, request):
        return Response(ListingSerializer(selectors.listings_by_donor(request.user), many=True).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        listing = self.get_object()  # runs the donor permission check
        return Response(ListingSerializer(listings.cancel_listing(listing.pk)).data)

    @action(detail=True, methods=["get", "post"])
    def requests(self, request, pk=None):
        """GET: donor sees who asked. POST: a member asks for the item."""
        listing = self.get_object()
        if request.method == "GET":
            return Response(RequestSerializer(selectors.requests_for_listing(listing), many=True).data)

        data = RequestCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        new_request = donation_requests.submit_request(
            listing.pk, request.user, data.validated_data["message"]
        )
        return Response(RequestSerializer(new_request).data, status=201)


class DonationRequestViewSet(viewsets.GenericViewSet):
    serializer_class = RequestSerializer

    DONOR_ACTIONS = {"accept", "reject", "complete"}
    REQUESTER_ACTIONS = {"cancel"}

    def get_queryset(self):
        return selectors.requests_involving(self.request.user)

    def get_permissions(self):
        if self.action in self.DONOR_ACTIONS:
            extra = IsRequestDonor
        elif self.action in self.REQUESTER_ACTIONS:
            extra = IsRequester
        else:
            extra = IsRequestParticipant
        return [IsAuthenticated(), extra()]

    def list(self, request):
        """Requests I have made."""
        return Response(RequestSerializer(selectors.requests_made_by(request.user), many=True).data)

    def retrieve(self, request, pk=None):
        return Response(RequestSerializer(self.get_object()).data)

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        obj = self.get_object()
        return Response(RequestSerializer(donation_requests.accept_request(obj.pk)).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        obj = self.get_object()
        return Response(RequestSerializer(donation_requests.reject_request(obj.pk)).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        obj = self.get_object()
        return Response(RequestSerializer(donation_requests.cancel_request(obj.pk)).data)

    @action(detail=True, methods=["post"])
    def arrange(self, request, pk=None):
        obj = self.get_object()
        data = HandoverSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        updated = handovers.arrange_collection(obj.pk, data.validated_data["details"])
        return Response(RequestSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        obj = self.get_object()
        return Response(RequestSerializer(handovers.complete_donation(obj.pk)).data)
