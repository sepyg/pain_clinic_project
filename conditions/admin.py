from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Condition


@admin.register(Condition)
class ConditionAdmin(ModelAdmin):
    list_display = ("order", "title", "category", "duration")
    list_filter = ("category",)
    search_fields = ("title", "en_title")
