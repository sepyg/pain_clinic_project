from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import GalleryItem


@admin.register(GalleryItem)
class GalleryItemAdmin(ModelAdmin):
    list_display = ("order", "title", "category", "badge")
    list_filter = ("category",)
