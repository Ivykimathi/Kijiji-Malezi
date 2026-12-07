from rest_framework import generics, permissions

from .serializers import ContentReportCreateSerializer


class ContentReportCreateView(generics.CreateAPIView):
    serializer_class = ContentReportCreateSerializer
    permission_classes = (permissions.IsAuthenticated,)
