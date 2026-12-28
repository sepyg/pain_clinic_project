from django.http import HttpResponseGone, HttpResponsePermanentRedirect

from core.models import LegacyRedirect
from core.validators import is_safe_internal_path


class LegacyRedirectMiddleware:
    LEGACY_PATHS = {"/", "/fa", "/fa/", "/index.php", "/fa/index.php"}
    MAX_PARAM_LEN = 30

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.lower() in self.LEGACY_PATHS and request.GET:
            params = {k.lower(): v.strip() for k, v in request.GET.items()}

            if "forgot-password" in params:
                return HttpResponseGone("این صفحه دیگر در دسترس نیست.")

            news_id = params.get("newsid", "")
            legacy_id = params.get("id", "")
            legacy_p = params.get("p", "")

            if len(news_id) > self.MAX_PARAM_LEN or len(legacy_id) > self.MAX_PARAM_LEN or len(legacy_p) > self.MAX_PARAM_LEN:
                return self.get_response(request)

            rule = None
            if news_id:
                rule = LegacyRedirect.objects.filter(legacy_news_id=news_id).first()
            elif legacy_id:
                rule = LegacyRedirect.objects.filter(legacy_id=legacy_id, legacy_p=legacy_p).first()
                if not rule and not legacy_p:
                    rule = LegacyRedirect.objects.filter(legacy_id=legacy_id, legacy_p="").first()

            if rule:
                if rule.status_code == 410 or not rule.target_url:
                    return HttpResponseGone("این صفحه حذف شده است.")
                if is_safe_internal_path(rule.target_url):
                    return HttpResponsePermanentRedirect(rule.target_url)

        return self.get_response(request)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        return response
