from django.db import models

from core.validators import validate_safe_image_upload


class Article(models.Model):
    class Category(models.TextChoices):
        SPINE = "spine", "دیسک و ستون فقرات"
        JOINTS = "joints", "مفاصل و ارتوپدی"
        MODERN = "modern", "روش‌های نوین درمان"

    slug = models.SlugField("اسلاگ URL", unique=True)
    category = models.CharField("دسته‌بندی", max_length=20, choices=Category.choices)
    title = models.CharField("عنوان مقاله", max_length=220)
    jalali_date = models.CharField("تاریخ شمسی", max_length=40, default="۱۸ اردیبهشت ۱۴۰۵")
    read_time = models.CharField("زمان مطالعه", max_length=40, default="۵ دقیقه مطالعه")
    summary = models.TextField("خلاصه مقاله")
    clinical_note = models.TextField("نکته بالینی پزشک", blank=True)
    sections = models.JSONField("بخش‌های مقاله (heading/body)", default=list, blank=True)
    takeaways = models.JSONField("جمع‌بندی و توصیه‌ها (لیست)", default=list, blank=True)
    featured_image = models.ImageField(
        "تصویر شاخص",
        upload_to="articles/",
        blank=True,
        null=True,
        validators=[validate_safe_image_upload],
    )
    is_published = models.BooleanField("منتشر شده", default=True)
    order = models.PositiveSmallIntegerField("ترتیب", default=1)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "مقاله آموزشی"
        verbose_name_plural = "مقالات آموزشی"

    def __str__(self):
        return self.title