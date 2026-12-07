from rest_framework import serializers

from modules.circles.models import Comment, Membership, Post

from .models import ContentReport


class ContentReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentReport
        fields = ("id", "target_type", "target_id", "reason", "details", "created_at")
        read_only_fields = ("id", "created_at")

    def validate(self, attrs):
        target_model = Post if attrs["target_type"] == ContentReport.TargetType.POST else Comment
        target = target_model.objects.filter(pk=attrs["target_id"]).first()
        if target is None:
            raise serializers.ValidationError({"target_id": "The reported content does not exist."})
        circle_id = target.circle_id if isinstance(target, Post) else target.post.circle_id
        request = self.context["request"]
        is_member = Membership.objects.filter(circle_id=circle_id, user=request.user).exists()
        if not is_member:
            raise serializers.ValidationError({"target_id": "Join the circle before reporting its content."})
        already_reported = ContentReport.objects.filter(
            reporter=request.user,
            target_type=attrs["target_type"],
            target_id=attrs["target_id"],
        ).exists()
        if already_reported:
            raise serializers.ValidationError({"target_id": "You have already reported this content."})
        return attrs

    def create(self, validated_data):
        return ContentReport.objects.create(reporter=self.context["request"].user, **validated_data)
