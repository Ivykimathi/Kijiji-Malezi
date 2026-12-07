from django.urls import path

from .views import CircleListView, CircleMembershipView, CirclePostListCreateView, PostCommentListCreateView

urlpatterns = [
    path("circles/", CircleListView.as_view(), name="circle-list"),
    path("circles/<int:circle_pk>/membership/", CircleMembershipView.as_view(), name="circle-membership"),
    path("circles/<int:circle_pk>/posts/", CirclePostListCreateView.as_view(), name="circle-post-list"),
    path("posts/<int:post_pk>/comments/", PostCommentListCreateView.as_view(), name="post-comment-list"),
]
