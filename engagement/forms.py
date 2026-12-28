import re
from django import forms
from .models import AppointmentRequest

PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def normalize_phone(raw: str) -> str:
    return re.sub(r"[^0-9+]", "", (raw or "").translate(PERSIAN_DIGITS))


def strip_control_chars(value: str) -> str:
    return CONTROL_CHARS_RE.sub("", value or "").strip()


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = AppointmentRequest
        fields = ("full_name", "phone", "pain_area", "treatment_type", "description")

    def clean_full_name(self):
        name = strip_control_chars(self.cleaned_data["full_name"])
        if len(name) < 2:
            raise forms.ValidationError("لطفاً نام و نام خانوادگی معتبر وارد نمایید.")
        return name

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data.get("phone", ""))
        if not re.fullmatch(r"(\+98|0098|0)?\d{10}", phone):
            raise forms.ValidationError("شماره تماس معتبر نیست (مثال: 09141234567 یا 04135544021).")
        return phone[:20]

    def clean_pain_area(self):
        return strip_control_chars(self.cleaned_data.get("pain_area", ""))[:120]

    def clean_treatment_type(self):
        return strip_control_chars(self.cleaned_data.get("treatment_type", ""))[:120]

    def clean_description(self):
        return strip_control_chars(self.cleaned_data.get("description", ""))[:2000]


class NewsletterForm(forms.Form):
    mobile = forms.CharField(max_length=20, required=False)
    email = forms.EmailField(max_length=254, required=False)

    def clean_mobile(self):
        raw = (self.cleaned_data.get("mobile") or "").strip()
        if not raw:
            return ""
        phone = normalize_phone(raw)
        if not re.fullmatch(r"(\+98|0098|0)?9\d{9}", phone):
            raise forms.ValidationError("شماره همراه معتبر نیست (مثال: 09141234567).")
        return phone[:20]

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("mobile") and not cleaned.get("email"):
            raise forms.ValidationError("لطفاً شماره همراه یا ایمیل خود را وارد نمایید.")
        return cleaned
