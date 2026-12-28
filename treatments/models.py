from django.db import models


class TreatmentGroup(models.Model):
    key = models.SlugField("کلید گروه (ozone یا prp)", unique=True)
    nav_label = models.CharField("عنوان در منو", max_length=80)
    title = models.CharField("عنوان کامل", max_length=180)
    subtitle = models.CharField("زیرعنوان", max_length=240)
    badge = models.CharField("برچسب", max_length=120)
    order = models.PositiveSmallIntegerField("ترتیب", default=1)

    class Meta:
        ordering = ["order"]
        verbose_name = "گروه درمانی"
        verbose_name_plural = "گروه‌های درمانی"

    def __str__(self):
        return self.nav_label


class TreatmentSubTopic(models.Model):
    group = models.ForeignKey(TreatmentGroup, on_delete=models.CASCADE, related_name="sub_topics", verbose_name="گروه")
    slug = models.SlugField("اسلاگ URL", unique=True)
    label = models.CharField("عنوان کوتاه در منو", max_length=120)
    heading = models.CharField("تیتر کامل صفحه", max_length=240)
    summary = models.TextField("خلاصه علمی")
    points = models.JSONField("نکات بالینی (لیست)", default=list, blank=True)
    stat_time = models.CharField("مدت زمان", max_length=80, blank=True)
    stat_anesthesia = models.CharField("نوع بی‌حسی", max_length=80, blank=True)
    stat_success = models.CharField("نتیجه بالینی", max_length=80, blank=True)
    order = models.PositiveSmallIntegerField("ترتیب", default=1)

    class Meta:
        ordering = ["group__order", "order"]
        verbose_name = "سرفصل درمانی"
        verbose_name_plural = "سرفصل‌های درمانی"

    def __str__(self):
        return f"{self.group.nav_label} — {self.label}"
