from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "owner", "views", "is_featured", "date_added")
    list_filter = ("category", "is_featured", "owner", "date_added")
    list_editable = ("is_featured",)
    search_fields = ("title", "text", "summary")
    readonly_fields = ("date_added", "views")
