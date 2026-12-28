import csv
import json
import re
from pathlib import Path

ARCHIVE_DIR = Path("archive")
PAGES_FILE = ARCHIVE_DIR / "pages.json"

EXACT_OVERRIDES = {
    ("50", "43", ""): ("treatment_prp", "/treatments/prp/introduction/", 301),
    ("63", "54", ""): ("treatment_ozone", "/treatments/ozone/applications/", 301),
    ("67", "0", ""): ("contact", "/contact/", 301),
    ("13", "12", ""): ("junk_placeholder", "", 410),
}

JUNK_PHRASES = [
    "لورم ایپسوم",
    "lorem ipsum",
    "نحوه ارسال مقالات",
    "فراموشی رمز عبور",
]


def make_slug(prefix: str, key: str, title: str) -> str:
    ascii_part = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{prefix}-{ascii_part[:45]}" if ascii_part else f"{prefix}-{key}"


def classify_page(page: dict) -> tuple[str, str, int, str]:
    lid = page.get("legacy_id", "")
    lp = page.get("legacy_p", "")
    lnid = page.get("legacy_news_id", "")
    query = page.get("query", "")
    path = page.get("path", "/")
    title = page.get("h1") or page.get("title") or ""
    combined = f"{title} {page.get('plain_text_preview', '')}".lower()

    if (lid, lp, lnid) in EXACT_OVERRIDES:
        sec, target, code = EXACT_OVERRIDES[(lid, lp, lnid)]
        return sec, target, code, ("Verified override" if code == 301 else "Legacy conference leftover")

    if "forgot-password" in query or any(phrase in combined for phrase in JUNK_PHRASES):
        return "junk", "", 410, "Auto-flagged as legacy conference/placeholder"

    if path in ("/", "/fa", "/fa/") and not query:
        return "home", "/", 301, "Root homepage"

    if lp == "43":
        return "treatment_prp", f"/treatments/prp/{make_slug('prp', lid, title)}/", 301, "Rename slug"

    if lp == "54":
        return "treatment_ozone", f"/treatments/ozone/{make_slug('ozone', lid, title)}/", 301, "Rename slug"

    if lnid:
        if page.get("word_count", 0) < 25:
            return "thin_article", "", 410, "Empty or invalid newsID"
        return "article", f"/articles/{make_slug('article', lnid, title)}/", 301, "Rename slug"

    if lid:
        return "page_or_condition", f"/conditions/{make_slug('page', lid, title)}/", 301, "Verify section"

    return "review", "/", 301, "Manual review needed"


def main() -> None:
    if not PAGES_FILE.exists():
        raise SystemExit("Run crawl_godrati.py first so archive/pages.json exists.")

    pages = json.loads(PAGES_FILE.read_text(encoding="utf-8"))
    if not pages:
        raise SystemExit("archive/pages.json is empty. Check crawl_errors.json.")

    audit_rows, redirect_rows = [], []
    for page in pages:
        section, target_url, status_code, note = classify_page(page)
        audit_rows.append({
            "old_url": page["url"],
            "legacy_id": page["legacy_id"],
            "legacy_p": page["legacy_p"],
            "legacy_news_id": page["legacy_news_id"],
            "detected_section": section,
            "status_code": status_code,
            "target_url": target_url,
            "word_count": page["word_count"],
            "image_count": len(page["images"]),
            "video_count": len(page["videos"]),
            "title": page["h1"] or page["title"],
            "note": note,
        })
        if page["query"] or page["path"] not in ("/", ""):
            redirect_rows.append({
                "legacy_path": page["path"],
                "legacy_id": page["legacy_id"],
                "legacy_p": page["legacy_p"],
                "legacy_news_id": page["legacy_news_id"],
                "raw_query": page["query"],
                "target_url": target_url,
                "status_code": status_code,
            })

    audit_path = ARCHIVE_DIR / "audit_report.csv"
    with audit_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(audit_rows[0].keys()))
        writer.writeheader()
        writer.writerows(audit_rows)

    redirects_path = ARCHIVE_DIR / "redirects.csv"
    if redirect_rows:
        with redirects_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(redirect_rows[0].keys()))
            writer.writeheader()
            writer.writerows(redirect_rows)

    kept = sum(1 for r in redirect_rows if r["status_code"] == 301)
    gone = sum(1 for r in redirect_rows if r["status_code"] == 410)
    print(f"Generated {audit_path} and {redirects_path} ({kept} x 301 redirects, {gone} x 410 Gone).")


if __name__ == "__main__":
    main()