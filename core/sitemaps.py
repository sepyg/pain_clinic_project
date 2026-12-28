from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from articles.models import Article
from conditions.models import Condition
from treatments.models import TreatmentGroup, TreatmentSubTopic


class StaticViewSitemap(Sitemap):
    priority = 0.9
    changefreq = "weekly"

    def items(self):
        return ["home", "about", "condition_list", "article_list", "gallery_list", "contact"]

    def location(self, item):
        return reverse(item)


class TreatmentGroupSitemap(Sitemap):
    priority = 0.9
    changefreq = "monthly"

    def items(self):
        return TreatmentGroup.objects.all()

    def location(self, obj):
        return reverse("treatment_group", kwargs={"group_key": obj.key})


class TreatmentSubTopicSitemap(Sitemap):
    priority = 0.85
    changefreq = "monthly"

    def items(self):
        return TreatmentSubTopic.objects.select_related("group").all()

    def location(self, obj):
        return reverse("treatment_detail", kwargs={"group_key": obj.group.key, "slug": obj.slug})


class ConditionSitemap(Sitemap):
    priority = 0.85
    changefreq = "monthly"

    def items(self):
        return Condition.objects.all()

    def location(self, obj):
        return reverse("condition_detail", kwargs={"slug": obj.slug})


class ArticleSitemap(Sitemap):
    priority = 0.8
    changefreq = "monthly"

    def items(self):
        return Article.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.created_at

    def location(self, obj):
        return reverse("article_detail", kwargs={"slug": obj.slug})
