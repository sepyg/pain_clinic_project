from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import ClinicSettings, HeroSlide, LegacyRedirect


@admin.register(ClinicSettings)
class ClinicSettingsAdmin(ModelAdmin):
    list_display = ("clinic_name", "doctor_name", "phone_1")


@admin.register(HeroSlide)
class HeroSlideAdmin(ModelAdmin):
    list_display = ("tab_title", "order", "visual_type", "is_active")
    list_editable = ("order", "is_active")


@admin.register(LegacyRedirect)
class LegacyRedirectAdmin(ModelAdmin):
    list_display = ("legacy_path", "legacy_id", "legacy_p", "legacy_news_id", "status_code", "target_url")
    list_filter = ("status_code",)
    search_fields = ("raw_query", "target_url")