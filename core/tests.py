from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase

from articles.models import Article
from conditions.models import Condition
from core.models import ClinicSettings, HeroSlide, LegacyRedirect
from core.validators import (
    is_safe_internal_path,
    validate_lucide_icon_name,
    validate_safe_image_upload,
    validate_visual_theme,
)
from engagement.models import AppointmentRequest, NewsletterSubscriber
from gallery.models import GalleryItem
from treatments.models import TreatmentGroup, TreatmentSubTopic


class ClinicSecurityAndRoutesTests(TestCase):
    def setUp(self):
        cache.clear()
        ClinicSettings.objects.create(clinic_name="کلینیک تست")
        HeroSlide.objects.create(
            slug="s1", tab_title="تب ۱", badge="بج", title="تیتر",
            highlight="نکته", description="توضیح", visual_title="کارت", visual_subtitle="زیرعنوان",
        )
        ozone = TreatmentGroup.objects.create(key="ozone", nav_label="اوزون تراپی", title="اوزون", subtitle="توضیح", badge="بج")
        prp = TreatmentGroup.objects.create(key="prp", nav_label="پی ار پی", title="پی ار پی", subtitle="توضیح", badge="بج")
        TreatmentSubTopic.objects.create(group=ozone, slug="ozone-disc", label="دیسک", heading="دیسک", summary="خلاصه")
        TreatmentSubTopic.objects.create(group=prp, slug="prp-knee", label="زانو", heading="زانو", summary="خلاصه")
        Condition.objects.create(
            slug="lumbar-disc", category="spine", title="دیسک کمر",
            short_desc="توضیح", method="اوزون", duration="۲۰ دقیقه", recovery="سرپایی", success_rate="۸۵٪",
        )
        Article.objects.create(slug="test-article", category="spine", title="مقاله تست", summary="خلاصه")
        GalleryItem.objects.create(category="clinic", title="تصویر تست", description="توضیح")

    def test_no_duplicate_middleware(self):
        self.assertEqual(len(settings.MIDDLEWARE), len(set(settings.MIDDLEWARE)))

    def test_public_pages_return_200(self):
        urls = [
            "/", "/about/", "/conditions/", "/conditions/lumbar-disc/",
            "/treatments/ozone/", "/treatments/ozone/ozone-disc/",
            "/treatments/prp/", "/treatments/prp/prp-knee/",
            "/articles/", "/articles/test-article/",
            "/gallery/", "/contact/", "/sitemap.xml", "/robots.txt",
        ]
        for url in urls:
            with self.subTest(url=url):
                resp = self.client.get(url)
                self.assertEqual(resp.status_code, 200, f"{url} returned {resp.status_code}")

    def test_security_headers_present(self):
        resp = self.client.get("/")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        self.assertIn("camera=()", resp.headers.get("Permissions-Policy", ""))
        csp = resp.headers.get("Content-Security-Policy", "")
        self.assertIn("default-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("object-src 'none'", csp)

    def test_canonical_strips_query_string(self):
        resp = self.client.get("/contact/?pain_area=test")
        self.assertContains(resp, '<link rel="canonical" href="http://testserver/contact/">')

    def test_contact_pain_area_whitelist(self):
        bad = self.client.get("/contact/?pain_area=');alert(1)//")
        self.assertNotContains(bad, "alert(1)")
        good = self.client.get("/contact/?pain_area=دیسک کمر")
        self.assertContains(good, 'data-initial-pain-area="دیسک کمر"')

    def test_json_ld_escapes_script_breakout(self):
        clinic = ClinicSettings.objects.first()
        clinic.clinic_name = 'کلینیک </script><script>alert(1)</script>'
        clinic.save()
        resp = self.client.get("/")
        self.assertNotContains(resp, "</script><script>alert(1)")
        self.assertContains(resp, "\\u003c/script\\u003e")

    def test_csrf_blocks_unsigned_post(self):
        csrf_client = Client(enforce_csrf_checks=True)
        resp = csrf_client.post("/engagement/appointment/", {"full_name": "علی", "phone": "09141234567"})
        self.assertEqual(resp.status_code, 403)

    def test_appointment_validation_and_rate_limit(self):
        bad = self.client.post("/engagement/appointment/", {"full_name": "علی", "phone": "123"})
        self.assertEqual(bad.status_code, 200)
        self.assertEqual(AppointmentRequest.objects.count(), 0)

        cache.clear()
        for i in range(5):
            ok = self.client.post("/engagement/appointment/", {
                "full_name": f"بیمار {i}", "phone": "۰۹۱۴۱۲۳۴۵۶۷",
                "pain_area": "دیسک کمر", "treatment_type": "مشاوره",
            })
            self.assertEqual(ok.status_code, 200)
        self.assertEqual(AppointmentRequest.objects.count(), 5)

        blocked = self.client.post("/engagement/appointment/", {
            "full_name": "بیمار ۶", "phone": "09141234567",
            "pain_area": "دیسک کمر", "treatment_type": "مشاوره",
        })
        self.assertEqual(blocked.status_code, 429)

    def test_newsletter_no_enumeration_and_honeypot(self):
        r1 = self.client.post("/engagement/newsletter/", {"mobile": "09141234567"})
        r2 = self.client.post("/engagement/newsletter/", {"mobile": "09141234567"})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r1.content, r2.content)
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

        hp = self.client.post("/engagement/newsletter/", {"mobile": "09149999999", "website": "spam.com"})
        self.assertEqual(hp.status_code, 200)
        self.assertEqual(hp.content, r1.content)
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

    def test_legacy_redirect_blocks_open_redirect(self):
        for bad_url in ("https://evil.com", "//evil.com", "/\\evil.com", "/about/\r\nSet-Cookie: a=b", "javascript:alert(1)"):
            with self.subTest(bad_url=bad_url):
                self.assertFalse(is_safe_internal_path(bad_url))

        LegacyRedirect.objects.create(legacy_id="99", target_url="https://evil.com", status_code=301)
        LegacyRedirect.objects.create(legacy_id="67", legacy_p="0", target_url="/about/", status_code=301)

        evil_resp = self.client.get("/fa/?id=99")
        self.assertNotEqual(evil_resp.status_code, 301)

        # Non-matching p must NOT match legacy_p="0" rule
        mismatch_resp = self.client.get("/fa/?id=67&p=999")
        self.assertNotEqual(mismatch_resp.status_code, 301)

        good_resp = self.client.get("/fa/?id=67&p=0")
        self.assertEqual(good_resp.status_code, 301)
        self.assertEqual(good_resp["Location"], "/about/")

        gone_resp = self.client.get("/fa/?forgot-password=1")
        self.assertEqual(gone_resp.status_code, 410)

    def test_validators_block_unsafe_inputs(self):
        svg = SimpleUploadedFile("xss.svg", b"<svg onload=alert(1)></svg>", content_type="image/svg+xml")
        with self.assertRaises(ValidationError):
            validate_safe_image_upload(svg)

        with self.assertRaises(ValidationError):
            validate_lucide_icon_name('stethoscope" onclick="alert(1)')

        with self.assertRaises(ValidationError):
            validate_visual_theme('from-[#005580] " onclick="alert(1)')

        validate_visual_theme("from-[#005580] via-[#0077b3] to-[#0088cc]")
        validate_lucide_icon_name("heart-pulse")

    def test_phone_list_sanitizes_tel_href(self):
        clinic = ClinicSettings.objects.first()
        clinic.phone_1 = '041-3554-4021" onclick="alert(1)'
        tel_href = clinic.phone_list()[0]["tel"]
        self.assertEqual(tel_href, "tel:041355440211")

