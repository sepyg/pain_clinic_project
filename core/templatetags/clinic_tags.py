import json

from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_JSON_LD_ESCAPES = {
    "<": "\\u003c",
    ">": "\\u003e",
    "&": "\\u0026",
    "\u2028": "\\u2028",
    "\u2029": "\\u2029",
}


def _safe_json_dumps(data: dict) -> str:
    raw = json.dumps(data, ensure_ascii=False)
    for ch, escaped in _JSON_LD_ESCAPES.items():
        raw = raw.replace(ch, escaped)
    return raw


@register.simple_tag(takes_context=True)
def clinic_json_ld(context, clinic):
    if not clinic:
        return ""
    request = context.get("request")
    base_url = f"{request.scheme}://{request.get_host()}/" if request else ""
    payload = {
        "@context": "https://schema.org",
        "@type": "MedicalClinic",
        "name": clinic.clinic_name,
        "url": base_url,
        "telephone": clinic.phone_1,
        "medicalSpecialty": "PainManagement",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": clinic.address_short,
            "addressLocality": "تبریز",
            "addressCountry": "IR",
        },
        "physician": {
            "@type": "Physician",
            "name": clinic.doctor_name,
            "description": clinic.doctor_title,
        },
    }
    return mark_safe(f'<script type="application/ld+json">{_safe_json_dumps(payload)}</script>')
