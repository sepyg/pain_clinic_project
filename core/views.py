from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from articles.models import Article
from conditions.models import Condition
from core.models import HeroSlide
from treatments.models import TreatmentGroup


def home(request):
    return render(
        request,
        "core/home.html",
        {
            "slides": HeroSlide.objects.filter(is_active=True),
            "featured_conditions": Condition.objects.all()[:4],
            "total_conditions": Condition.objects.count(),
            "featured_articles": Article.objects.filter(is_published=True)[:3],
            "treatment_groups": TreatmentGroup.objects.prefetch_related("sub_topics").all(),
        },
    )


def about(request):
    return render(request, "core/about.html")


def contact(request):
    conditions = list(Condition.objects.all())
    raw_pain_area = request.GET.get("pain_area", "").strip()
    valid_titles = {c.title for c in conditions}
    selected_pain_area = raw_pain_area if raw_pain_area in valid_titles else ""
    return render(
        request,
        "core/contact.html",
        {
            "conditions": conditions,
            "selected_pain_area": selected_pain_area,
        },
    )


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /engagement/",
        f"Sitemap: {sitemap_url}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
