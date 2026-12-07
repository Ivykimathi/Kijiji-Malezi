from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from .models import Circle, Comment, Post
from .permissions import IsCircleMember
from .serializers import CircleSerializer, CommentSerializer, MembershipSerializer, PostSerializer
from .services import join_circle, leave_circle


class CircleListView(generics.ListAPIView):
    serializer_class = CircleSerializer
    queryset = Circle.objects.filter(is_active=True)


class CircleMembershipView(generics.GenericAPIView):
    serializer_class = MembershipSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(responses={201: MembershipSerializer, 200: MembershipSerializer})
    def post(self, request, circle_pk):
        circle = get_object_or_404(Circle, pk=circle_pk, is_active=True)
        membership, created = join_circle(circle=circle, user=request.user)
        response_status = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(MembershipSerializer(membership).data, status=response_status)

    @extend_schema(responses={204: OpenApiResponse(description="Membership removed."), 404: OpenApiResponse(description="Membership not found.")})
    def delete(self, request, circle_pk):
        circle = get_object_or_404(Circle, pk=circle_pk)
        removed = leave_circle(circle=circle, user=request.user)
        if not removed:
            return Response({"detail": "You are not a member of this circle."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CirclePostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = (permissions.IsAuthenticated, IsCircleMember)

    def get_queryset(self):
        return Post.objects.filter(circle_id=self.kwargs["circle_pk"], circle__is_active=True).select_related("author", "circle")

    def perform_create(self, serializer):
        circle = get_object_or_404(Circle, pk=self.kwargs["circle_pk"], is_active=True)
        serializer.save(circle=circle, author=self.request.user)


class PostCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = (permissions.IsAuthenticated, IsCircleMember)

    def get_queryset(self):
        return Comment.objects.filter(post_id=self.kwargs["post_pk"], post__circle__is_active=True).select_related("author", "post")

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs["post_pk"], circle__is_active=True)
        serializer.save(post=post, author=self.request.user)
