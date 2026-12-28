from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Article


@admin.register(Article)
class ArticleAdmin(ModelAdmin):
    list_display = ("order", "title", "category", "jalali_date", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("title", "summary")