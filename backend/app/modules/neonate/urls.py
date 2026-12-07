from rest_framework.routers import DefaultRouter

from .views import CareArticleViewSet, VaccineViewSet

router = DefaultRouter()
router.register("neonate/articles", CareArticleViewSet, basename="neonate-article")
router.register("neonate/vaccines", VaccineViewSet, basename="neonate-vaccine")

urlpatterns = router.urls
