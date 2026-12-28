from django.db import models
from django.db.models import Q


class AppointmentRequest(models.Model):
    full_name = models.CharField("نام و نام خانوادگی", max_length=150)
    phone = models.CharField("شماره همراه", max_length=20)
    pain_area = models.CharField("ناحیه درد", max_length=120)
    treatment_type = models.CharField("خدمت درخواستی", max_length=120)
    description = models.TextField("شرح علائم یا MRI", max_length=2000, blank=True)
    is_reviewed = models.BooleanField("بررسی شده", default=False)
    created_at = models.DateTimeField("زمان ثبت", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "درخواست نوبت"
        verbose_name_plural = "درخواست‌های نوبت"

    def __str__(self):
        return f"{self.full_name} — {self.phone}"


class NewsletterSubscriber(models.Model):
    mobile = models.CharField("شماره همراه", max_length=20, blank=True, db_index=True)
    email = models.EmailField("ایمیل", blank=True, db_index=True)
    created_at = models.DateTimeField("تاریخ عضویت", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "عضو خبرنامه"
        verbose_name_plural = "اعضای خبرنامه"
        constraints = [
            models.UniqueConstraint(
                fields=["mobile"],
                condition=~Q(mobile=""),
                name="unique_non_empty_newsletter_mobile",
            ),
            models.UniqueConstraint(
                fields=["email"],
                condition=~Q(email=""),
                name="unique_non_empty_newsletter_email",
            ),
        ]

    def __str__(self):
        return self.mobile or self.email
