import re
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.utils.http import url_has_allowed_host_and_scheme

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB

http_url_validator = URLValidator(schemes=["https", "http"])

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
_LUCIDE_ICON_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_TAILWIND_GRADIENT_TOKEN_RE = re.compile(
    r"^(?:from|via|to)-(?:\[#[0-9a-fA-F]{3,8}\]|[a-z]+(?:-[0-9]{2,3})?(?:/[0-9]{1,3})?)$"
)


def is_safe_internal_path(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    if _CONTROL_CHAR_RE.search(url) or "\\" in url:
        return False
    if not url.startswith("/") or url.startswith("//"):
        return False
    return url_has_allowed_host_and_scheme(url, allowed_hosts=set(), require_https=False)


def validate_safe_internal_path(value: str) -> None:
    if not value:
        return
    if not is_safe_internal_path(value):
        raise ValidationError("آدرس مقصد باید یک مسیر داخلی معتبر باشد و با / شروع شود.")


def validate_safe_image_upload(file_obj) -> None:
    if not file_obj:
        return
    name = (getattr(file_obj, "name", "") or "").lower()
    if not any(name.endswith(ext) for ext in ALLOWED_IMAGE_EXTENSIONS):
        raise ValidationError("فقط فرمت‌های تصویری JPG، PNG، WEBP و GIF مجاز هستند.")
    size = getattr(file_obj, "size", 0) or 0
    if size > MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError("حجم تصویر نباید بیشتر از ۵ مگابایت باشد.")


def validate_lucide_icon_name(value: str) -> None:
    if not _LUCIDE_ICON_RE.fullmatch(value or ""):
        raise ValidationError("نام آیکون فقط باید شامل حروف کوچک انگلیسی، عدد و خط تیره باشد.")


def validate_visual_theme(value: str) -> None:
    tokens = (value or "").split()
    if not tokens or not all(_TAILWIND_GRADIENT_TOKEN_RE.fullmatch(t) for t in tokens):
        raise ValidationError("کلاس‌های گرادیانت معتبر نیستند (فقط کلاس‌های from-/via-/to- مجاز هستند).")
