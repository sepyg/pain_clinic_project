import os

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path

from articles.views import article_detail, article_list
from conditions.views import condition_detail, condition_list
from core.sitemaps import (
    ArticleSitemap,
    ConditionSitemap,
    StaticViewSitemap,
    TreatmentGroupSitemap,
    TreatmentSubTopicSitemap,
)
from core.views import about, contact, home, robots_txt
from engagement.views import submit_appointment, submit_newsletter
from gallery.views import gallery_list
from treatments.views import treatment_detail, treatment_group

sitemaps = {
    "static": StaticViewSitemap,
    "treatment_groups": TreatmentGroupSitemap,
    "treatments": TreatmentSubTopicSitemap,
    "conditions": ConditionSitemap,
    "articles": ArticleSitemap,
}

_raw_admin_url = os.environ.get("DJANGO_ADMIN_URL", "admin/").strip("/")
ADMIN_URL = f"{_raw_admin_url}/" if _raw_admin_url else "admin/"

urlpatterns = [
    path(ADMIN_URL, admin.site.urls),
    path("", home, name="home"),
    path("about/", about, name="about"),
    path("contact/", contact, name="contact"),
    path("conditions/", condition_list, name="condition_list"),
    path("conditions/<slug:slug>/", condition_detail, name="condition_detail"),
    path("treatments/<slug:group_key>/", treatment_group, name="treatment_group"),
    path("treatments/<slug:group_key>/<slug:slug>/", treatment_detail, name="treatment_detail"),
    path("articles/", article_list, name="article_list"),
    path("articles/<slug:slug>/", article_detail, name="article_detail"),
    path("gallery/", gallery_list, name="gallery_list"),
    path("engagement/appointment/", submit_appointment, name="submit_appointment"),
    path("engagement/newsletter/", submit_newsletter, name="submit_newsletter"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots_txt"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
