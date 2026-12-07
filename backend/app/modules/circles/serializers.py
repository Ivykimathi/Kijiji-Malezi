from rest_framework import serializers

from .models import Circle, Comment, Membership, Post


class CircleSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(source="memberships.count", read_only=True)

    class Meta:
        model = Circle
        fields = ("id", "name", "slug", "description", "member_count")
        read_only_fields = fields


class MembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ("id", "circle", "joined_at")
        read_only_fields = fields


class PostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(read_only=True)
    author_name = serializers.CharField(source="author.display_name", read_only=True)
    comment_count = serializers.IntegerField(source="comments.count", read_only=True)

    class Meta:
        model = Post
        fields = ("id", "circle", "author_id", "author_name", "post_type", "body", "comment_count", "created_at", "updated_at")
        read_only_fields = ("id", "circle", "author_id", "author_name", "comment_count", "created_at", "updated_at")


class CommentSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(read_only=True)
    author_name = serializers.CharField(source="author.display_name", read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "post", "author_id", "author_name", "body", "created_at")
        read_only_fields = ("id", "post", "author_id", "author_name", "created_at")
