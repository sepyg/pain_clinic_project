from django.db import models

from core.validators import (
    validate_lucide_icon_name,
    validate_safe_image_upload,
    validate_visual_theme,
)


class GalleryItem(models.Model):
    class Category(models.TextChoices):
        CLINIC = "clinic", "محیط کلینیک"
        EQUIPMENT = "equipment", "اتاق درمان و تجهیزات"
        PATIENTS = "patients", "رضایت مراجعین و نمونه‌ها"

    category = models.CharField("دسته‌بندی", max_length=20, choices=Category.choices)
    title = models.CharField("عنوان", max_length=200)
    subtitle = models.CharField("زیرعنوان انگلیسی", max_length=200, blank=True)
    description = models.TextField("توضیحات")
    badge = models.CharField("برچسب", max_length=80, blank=True)
    visual_theme = models.CharField(
        "رنگ گرادیانت",
        max_length=120,
        default="from-[#005580] via-[#0077b3] to-[#0088cc]",
        validators=[validate_visual_theme],
    )
    icon_name = models.CharField(
        "نام آیکون Lucide",
        max_length=40,
        default="stethoscope",
        validators=[validate_lucide_icon_name],
    )
    image = models.ImageField(
        "تصویر واقعی (اختیاری)",
        upload_to="gallery/",
        blank=True,
        null=True,
        validators=[validate_safe_image_upload],
    )
    order = models.PositiveSmallIntegerField("ترتیب", default=1)

    class Meta:
        ordering = ["order"]
        verbose_name = "تصویر نگارخانه"
        verbose_name_plural = "نگارخانه تصاویر"

    def __str__(self):
        return self.title
