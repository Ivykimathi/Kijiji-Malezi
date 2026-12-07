from rest_framework.routers import DefaultRouter

from .views import DonationListingViewSet, DonationRequestViewSet

router = DefaultRouter()
router.register("donations", DonationListingViewSet, basename="donation")
router.register("donation-requests", DonationRequestViewSet, basename="donation-request")

urlpatterns = router.urls
