"""HTTP only: read the request, call a selector, return JSON. Read-only for members."""
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from . import selectors
from .serializers import ArticleFilterSerializer, CareArticleSerializer, VaccineSerializer


class CareArticleViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = CareArticleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        filters = ArticleFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        return selectors.published_articles(**filters.validated_data)


class VaccineViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = VaccineSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return selectors.published_vaccines()
