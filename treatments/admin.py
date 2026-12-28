from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import TreatmentGroup, TreatmentSubTopic


class TreatmentSubTopicInline(TabularInline):
    model = TreatmentSubTopic
    extra = 0
    fields = ("order", "slug", "label", "stat_time", "stat_success")


@admin.register(TreatmentGroup)
class TreatmentGroupAdmin(ModelAdmin):
    list_display = ("order", "nav_label", "key", "badge")
    inlines = [TreatmentSubTopicInline]


@admin.register(TreatmentSubTopic)
class TreatmentSubTopicAdmin(ModelAdmin):
    list_display = ("group", "order", "label", "slug")
    list_filter = ("group",)
    search_fields = ("label", "heading")