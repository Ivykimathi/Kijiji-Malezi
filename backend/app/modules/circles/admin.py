from django.contrib import admin

from .models import Circle, Comment, Membership, Post


@admin.register(Circle)
class CircleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("circle", "user", "joined_at")
    list_filter = ("circle",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "circle", "author", "post_type", "created_at")
    list_filter = ("post_type", "circle")
    search_fields = ("body",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "post", "author", "created_at")
    search_fields = ("body",)
