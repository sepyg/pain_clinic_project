import re

from django.core.exceptions import ValidationError
from django.db import models

from core.validators import http_url_validator, validate_safe_internal_path


def validate_redirect_status_code(value: int) -> None:
    if value not in (301, 410):
        raise ValidationError("کد وضعیت ریدایرکت فقط می‌تواند 301 یا 410 باشد.")


class ClinicSettings(models.Model):
    clinic_name = models.CharField("نام کلینیک", max_length=150, default="کلینیک درد دکتر محمدحسین قدرتی")
    doctor_name = models.CharField("نام پزشک", max_length=120, default="دکتر محمدحسین قدرتی")
    doctor_title = models.CharField("عنوان تخصصی", max_length=200, default="متخصص بیهوشی و فلوشیپ فوق تخصصی درد")
    address_fa = models.TextField(
        "نشانی کامل",
        default="تبریز، چهارراه باغشمال، ابتدای خیابان ۱۷ شهریور جدید، ساختمان شماره ۱۰، طبقه پنجم",
    )
    address_short = models.CharField("نشانی خلاصه", max_length=200, default="چهارراه باغشمال، ابتدای ۱۷ شهریور جدید، ساختمان ۱۰، طبقه ۵")
    visit_hours = models.CharField("روزهای ویزیت", max_length=200, default="شنبه تا چهارشنبه (عصرها) با تعیین وقت تلفنی قبلی")

    phone_1 = models.CharField("تلفن ۱", max_length=20, default="041-35544021")
    phone_1_label = models.CharField("برچسب تلفن ۱", max_length=60, default="خط ویژه نوبت‌دهی ۱")
    phone_2 = models.CharField("تلفن ۲", max_length=20, default="041-35544094")
    phone_2_label = models.CharField("برچسب تلفن ۲", max_length=60, default="خط ویژه نوبت‌دهی ۲")
    phone_3 = models.CharField("تلفن ۳", max_length=20, default="041-35571989")
    phone_3_label = models.CharField("برچسب تلفن ۳", max_length=60, default="پاسخگویی و هماهنگی")

    telegram_url = models.URLField("لینک تلگرام", blank=True, default="https://t.me/PRPdisk", validators=[http_url_validator])
    instagram_url = models.URLField("لینک اینستاگرام", blank=True, validators=[http_url_validator])
    aparat_url = models.URLField("لینک آپارات", blank=True, validators=[http_url_validator])

    about_intro = models.TextField("معرفی کوتاه درباره ما", blank=True)
    about_details = models.TextField("توضیحات تکمیلی درباره ما", blank=True)
    seo_tags = models.JSONField("برچسب‌های سئو", default=list, blank=True)

    class Meta:
        verbose_name = "تنظیمات کلینیک"
        verbose_name_plural = "تنظیمات کلینیک"

    def __str__(self):
        return self.clinic_name

    def phone_list(self):
        items = [
            (self.phone_1, self.phone_1_label),
            (self.phone_2, self.phone_2_label),
            (self.phone_3, self.phone_3_label),
        ]
        return [
            {"display": p, "tel": f"tel:{re.sub(r'[^0-9+]', '', p)}", "label": lbl}
            for p, lbl in items
            if p and re.sub(r"[^0-9+]", "", p)
        ]


class HeroSlide(models.Model):
    class VisualType(models.TextChoices):
        SPINE = "spine", "ستون فقرات"
        OZONE = "ozone", "اوزون تراپی"
        PRP = "prp", "پی آر پی"

    slug = models.SlugField("شناسه", unique=True)
    tab_title = models.CharField("عنوان تب", max_length=80)
    badge = models.CharField("برچسب بالا", max_length=120)
    title = models.CharField("تیتر اصلی", max_length=220)
    highlight = models.CharField("جمله کلیدی", max_length=220)
    description = models.TextField("توضیحات")
    features = models.JSONField("ویژگی‌ها (لیست)", default=list, blank=True)
    metrics = models.JSONField("آمارها (لیست label/value)", default=list, blank=True)
    visual_type = models.CharField("نوع گرافیک", max_length=20, choices=VisualType.choices, default=VisualType.SPINE)
    visual_title = models.CharField("عنوان کارت گرافیکی", max_length=160)
    visual_subtitle = models.CharField("زیرعنوان کارت گرافیکی", max_length=220)
    visual_tags = models.JSONField("برچسب‌های کارت گرافیکی", default=list, blank=True)
    order = models.PositiveSmallIntegerField("ترتیب", default=1)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "اسلاید صفحه اصلی"
        verbose_name_plural = "اسلایدهای صفحه اصلی"

    def __str__(self):
        return self.tab_title


class LegacyRedirect(models.Model):
    legacy_path = models.CharField("مسیر قدیمی", max_length=200, default="/fa/")
    legacy_id = models.CharField("پارامتر id", max_length=30, blank=True, db_index=True)
    legacy_p = models.CharField("پارامتر p", max_length=30, blank=True, db_index=True)
    legacy_news_id = models.CharField("پارامتر newsID", max_length=30, blank=True, db_index=True)
    raw_query = models.CharField("کوئری خام", max_length=200, blank=True)
    target_url = models.CharField("آدرس جدید", max_length=255, blank=True, validators=[validate_safe_internal_path])
    status_code = models.PositiveSmallIntegerField("کد وضعیت", default=301, validators=[validate_redirect_status_code])

    class Meta:
        verbose_name = "ریدایرکت آدرس قدیمی"
        verbose_name_plural = "ریدایرکت‌های آدرس قدیمی"

    def __str__(self):
        return f"{self.legacy_path}?{self.raw_query} -> {self.status_code} {self.target_url}"