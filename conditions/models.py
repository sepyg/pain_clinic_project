from django.db import models


class Condition(models.Model):
    class Category(models.TextChoices):
        SPINE = "spine", "ستون فقرات و دیسک"
        JOINTS = "joints", "مفاصل و زانو"
        HEAD = "head", "سر و گردن"
        CHRONIC = "chronic", "دردهای مزمن و سرطان"

    slug = models.SlugField("اسلاگ URL", unique=True)
    category = models.CharField("دسته‌بندی", max_length=20, choices=Category.choices)
    title = models.CharField("عنوان بیماری", max_length=180)
    en_title = models.CharField("عنوان انگلیسی", max_length=180, blank=True)
    short_desc = models.TextField("توضیح کوتاه")
    method = models.TextField("روش درمان در کلینیک")
    duration = models.CharField("مدت زمان", max_length=80)
    recovery = models.CharField("دوره نقاهت", max_length=120)
    success_rate = models.CharField("میزان موفقیت", max_length=120)
    highlights = models.JSONField("مزایا (لیست)", default=list, blank=True)
    order = models.PositiveSmallIntegerField("ترتیب", default=1)

    class Meta:
        ordering = ["order"]
        verbose_name = "بیماری قابل درمان"
        verbose_name_plural = "بیماری‌های قابل درمان"

    def __str__(self):
        return self.title