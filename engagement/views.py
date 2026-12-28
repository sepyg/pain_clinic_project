from django.core.cache import cache
from django.db import IntegrityError
from django.shortcuts import render
from django.views.decorators.http import require_POST

from conditions.models import Condition
from .forms import AppointmentForm, NewsletterForm
from .models import NewsletterSubscriber


def _safe_form_data(post_data) -> dict[str, str]:
    return {
        "full_name": (post_data.get("full_name") or "")[:150],
        "phone": (post_data.get("phone") or "")[:20],
        "pain_area": (post_data.get("pain_area") or "")[:120],
        "treatment_type": (post_data.get("treatment_type") or "")[:120],
        "description": (post_data.get("description") or "")[:2000],
    }


def is_rate_limited(request, scope: str, limit: int = 5, window_seconds: int = 600) -> bool:
    ip = request.META.get("REMOTE_ADDR", "unknown")
    key = f"rl:{scope}:{ip}"
    # Atomic fixed-window counter to avoid race conditions under concurrent bursts.
    if cache.add(key, 1, timeout=window_seconds):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.add(key, 1, timeout=window_seconds)
        return False
    return count > limit


@require_POST
def submit_appointment(request):
    if request.POST.get("website"):
        return render(request, "partials/appointment_response.html", {"success": True})

    if is_rate_limited(request, "appointment", limit=5, window_seconds=600):
        return render(
            request,
            "partials/appointment_response.html",
            {
                "success": False,
                "error": "تعداد درخواست‌های شما بیش از حد مجاز است. لطفاً چند دقیقه دیگر تلاش کنید یا با مطب تماس بگیرید.",
                "form_data": _safe_form_data(request.POST),
                "conditions": Condition.objects.all(),
            },
            status=429,
        )

    form = AppointmentForm(request.POST)
    if not form.is_valid():
        first_error = next(iter(form.errors.values()))[0]
        return render(
            request,
            "partials/appointment_response.html",
            {
                "success": False,
                "error": first_error,
                "form_data": _safe_form_data(request.POST),
                "conditions": Condition.objects.all(),
            },
        )

    obj = form.save()
    return render(
        request,
        "partials/appointment_response.html",
        {"success": True, "full_name": obj.full_name, "pain_area": obj.pain_area},
    )


@require_POST
def submit_newsletter(request):
    if request.POST.get("website"):
        return render(
            request,
            "partials/newsletter_response.html",
            {"status": "success", "message": "عضویت شما در خبرنامه کلینیک دکتر قدرتی با موفقیت ثبت شد."},
        )

    if is_rate_limited(request, "newsletter", limit=5, window_seconds=600):
        return render(
            request,
            "partials/newsletter_response.html",
            {"status": "error", "message": "تعداد درخواست‌ها زیاد است؛ لطفاً کمی بعد دوباره تلاش کنید."},
            status=429,
        )

    form = NewsletterForm(request.POST)
    if not form.is_valid():
        first_error = next(iter(form.errors.values()))[0]
        return render(
            request,
            "partials/newsletter_response.html",
            {"status": "error", "message": first_error},
        )

    mobile = form.cleaned_data["mobile"]
    email = form.cleaned_data["email"]

    exists = (
        (mobile and NewsletterSubscriber.objects.filter(mobile=mobile).exists())
        or (email and NewsletterSubscriber.objects.filter(email=email).exists())
    )
    if not exists:
        try:
            NewsletterSubscriber.objects.create(mobile=mobile, email=email)
        except IntegrityError:
            # Concurrent duplicate insert; return the same generic success message to prevent enumeration.
            pass

    return render(
        request,
        "partials/newsletter_response.html",
        {"status": "success", "message": "عضویت شما در خبرنامه کلینیک دکتر قدرتی با موفقیت ثبت شد."},
    )
