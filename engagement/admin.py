from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import AppointmentRequest, NewsletterSubscriber


@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(ModelAdmin):
    list_display = ("full_name", "phone", "pain_area", "treatment_type", "is_reviewed", "created_at")
    list_filter = ("is_reviewed", "pain_area", "treatment_type")
    list_editable = ("is_reviewed",)
    search_fields = ("full_name", "phone", "description")
    readonly_fields = ("created_at",)


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(ModelAdmin):
    list_display = ("mobile", "email", "created_at")
    search_fields = ("mobile", "email")
    readonly_fields = ("created_at",)