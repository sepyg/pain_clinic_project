import argparse
import hashlib
import json
import mimetypes
import re
import time
from collections import deque
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse

import httpx
from bs4 import BeautifulSoup, Comment

try:
    import lxml  # noqa: F401
    HTML_PARSER = "lxml"
except ImportError:
    HTML_PARSER = "html.parser"

ALLOWED_HOSTS = {"godrati.com", "www.godrati.com", "godrati.ir", "www.godrati.ir"}
CANONICAL_BASE = "https://www.godrati.com"

SEED_PATHS = [
    "/",
    "/fa/",
    "/fa/?id=50&p=43",
    "/fa/?id=63&p=54",
    "/fa/?id=67&p=0",
    "/fa/?id=13&p=12",
    "/fa/?forgot-password=1",
    "/fa/?newsID=38",
    "/fa/?newsID=39",
    "/fa/?newsID=42",
]

SKIP_EXTS = {
    ".pdf", ".zip", ".rar", ".doc", ".docx", ".xls", ".xlsx",
    ".mp4", ".mp3", ".avi", ".css", ".js", ".ico", ".xml",
}

ALLOWED_TAGS = {
    "h1", "h2", "h3", "h4", "p", "br", "ul", "ol", "li",
    "strong", "b", "em", "i", "blockquote", "a", "img",
    "table", "thead", "tbody", "tr", "th", "td", "iframe",
}

ARCHIVE_DIR = Path("archive")
RAW_DIR = ARCHIVE_DIR / "raw_html"
MEDIA_DIR = ARCHIVE_DIR / "media"


def normalize_url(raw_url: str, base_url: str = CANONICAL_BASE) -> str | None:
    if not raw_url:
        return None
    raw_url = raw_url.strip()
    if raw_url.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    parsed = urlparse(urljoin(base_url, raw_url))
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ALLOWED_HOSTS:
        return None
    path = parsed.path or "/"
    if any(path.lower().endswith(ext) for ext in SKIP_EXTS):
        return None
    norm_query = urlencode(sorted(parse_qsl(parsed.query, keep_blank_values=False)))
    return urlunparse(("https", "www.godrati.com", path, "", norm_query, ""))


def _is_allowed_embed_url(raw_url: str) -> bool:
    parsed = urlparse((raw_url or "").strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    allowed_suffixes = ("aparat.com", "youtube.com", "youtube-nocookie.com")
    return any(host == s or host.endswith(f".{s}") for s in allowed_suffixes)


def _is_safe_href(raw_url: str) -> bool:
    parsed = urlparse((raw_url or "").strip())
    return parsed.scheme in ("", "http", "https", "mailto", "tel")


def url_hash(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]


MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def download_image(client: httpx.Client, img_url: str, media_index: dict[str, str]) -> str | None:
    if not img_url or img_url.startswith("data:"):
        return None
    if img_url in media_index:
        return media_index[img_url]
    try:
        resp = client.get(img_url, timeout=15.0)
        if resp.status_code != 200 or len(resp.content) > MAX_IMAGE_BYTES:
            return None
        ctype = resp.headers.get("content-type", "").split(";")[0].strip().lower()
        if not ctype.startswith("image/") or ctype == "image/svg+xml":
            return None
        ext = Path(urlparse(img_url).path).suffix.lower()
        if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
            guessed = mimetypes.guess_extension(ctype) or ".jpg"
            ext = guessed if guessed in {".jpg", ".jpeg", ".png", ".webp", ".gif"} else ".jpg"
        filename = f"{url_hash(img_url)}{ext}"
        (MEDIA_DIR / filename).write_bytes(resp.content)
        rel_path = f"media/{filename}"
        media_index[img_url] = rel_path
        return rel_path
    except httpx.HTTPError:
        return None


def select_main_container(soup: BeautifulSoup, custom_selector: str | None = None):
    if custom_selector:
        found = soup.select_one(custom_selector)
        if found:
            return found
    for sel in ("main", "article", ".news-content", ".post-content", ".page-content", "#content", ".col-md-9"):
        el = soup.select_one(sel)
        if el and len(el.get_text(strip=True)) > 80:
            return el
    body = soup.body or soup
    for noise in body.select("header, nav, footer, aside, script, style, noscript, form"):
        noise.decompose()
    best_node, best_len = body, 0
    for div in body.find_all(["div", "section", "td"]):
        tlen = len(div.get_text(" ", strip=True))
        if 100 < tlen < 30000 and tlen > best_len:
            best_node, best_len = div, tlen
    return best_node


def clean_html(container, page_url: str, client: httpx.Client, media_index: dict[str, str]):
    frag = BeautifulSoup(str(container), HTML_PARSER)
    root = frag.body or frag
    for comment in root.find_all(string=lambda t: isinstance(t, Comment)):
        comment.extract()
    for bad in root.select("script, style, noscript, form, nav, footer"):
        bad.decompose()

    images, videos = [], []
    for tag in list(root.find_all(True)):
        name = tag.name.lower()
        if name == "iframe":
            src = tag.get("src", "").strip()
            if _is_allowed_embed_url(src):
                videos.append(src)
                tag.attrs = {"src": src}
            else:
                tag.decompose()
            continue
        if name not in ALLOWED_TAGS:
            tag.unwrap()
            continue
        if name == "a":
            href = tag.get("href", "").strip()
            resolved_href = urljoin(page_url, href) if href else ""
            if resolved_href and _is_safe_href(resolved_href):
                if _is_allowed_embed_url(resolved_href):
                    videos.append(resolved_href)
                tag.attrs = {"href": resolved_href}
            else:
                tag.attrs = {}
        elif name == "img":
            raw_src = tag.get("src") or tag.get("data-src") or ""
            abs_src = urljoin(page_url, raw_src.strip())
            local_path = download_image(client, abs_src, media_index)
            alt = (tag.get("alt") or "").strip()
            if local_path:
                images.append({"original_url": abs_src, "local_path": local_path, "alt": alt})
                tag.attrs = {"src": local_path, "alt": alt}
            else:
                tag.decompose()
        else:
            tag.attrs = {}

    for el in list(root.find_all(["p", "div", "span"])):
        if not el.get_text(strip=True) and not el.find(["img", "iframe"]):
            el.decompose()

    cleaned = re.sub(r"\n{3,}", "\n\n", "".join(str(c) for c in root.contents).strip())
    return cleaned, images, sorted(set(videos))


def parse_page(url: str, html: str, client: httpx.Client, media_index: dict[str, str], selector: str | None):
    soup = BeautifulSoup(html, HTML_PARSER)
    links = [n for a in soup.find_all("a", href=True) if (n := normalize_url(a["href"], url))]

    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    meta_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    meta_desc = meta_tag.get("content", "").strip() if meta_tag else ""
    h1_tag = soup.find("h1")
    h1 = h1_tag.get_text(" ", strip=True) if h1_tag else ""

    container = select_main_container(soup, selector)
    body_html, images, videos = clean_html(container, url, client, media_index)
    plain = BeautifulSoup(body_html, HTML_PARSER).get_text(" ", strip=True)

    parsed = urlparse(url)
    params = dict(parse_qsl(parsed.query))
    record = {
        "url": url,
        "path": parsed.path,
        "query": parsed.query,
        "legacy_id": params.get("id", ""),
        "legacy_p": params.get("p", ""),
        "legacy_news_id": params.get("newsID", ""),
        "title": title,
        "h1": h1,
        "meta_description": meta_desc,
        "word_count": len(plain.split()),
        "plain_text_preview": plain[:280],
        "body_html": body_html,
        "images": images,
        "videos": videos,
        "raw_html_file": f"raw_html/{url_hash(url)}.html",
    }
    return record, links


def crawl(args: argparse.Namespace) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    queue = deque(n for p in SEED_PATHS if (n := normalize_url(p)))
    if args.probe_news:
        for nid in range(1, args.max_news_id + 1):
            queue.append(f"{CANONICAL_BASE}/fa/?newsID={nid}")

    visited, pages, errors, media_index = set(), [], [], {}
    headers = {"User-Agent": "GodratiMigrationBot/1.0", "Accept-Language": "fa-IR,fa;q=0.9,en;q=0.8"}

    with httpx.Client(headers=headers, follow_redirects=True, verify=not args.insecure, timeout=20.0) as client:
        while queue and len(visited) < args.max_pages:
            url = queue.popleft()
            if url in visited:
                continue
            visited.add(url)
            try:
                resp = client.get(url)
            except httpx.HTTPError as exc:
                errors.append({"url": url, "error": str(exc)})
                print(f"[ERR]  {url} -> {exc}")
                continue
            if resp.status_code != 200 or "text/html" not in resp.headers.get("content-type", "").lower():
                if resp.status_code != 200:
                    errors.append({"url": url, "status": resp.status_code})
                    print(f"[{resp.status_code}]  {url}")
                continue

            resp.encoding = resp.encoding or "utf-8"
            html = resp.text
            (RAW_DIR / f"{url_hash(url)}.html").write_text(html, encoding="utf-8")

            record, links = parse_page(url, html, client, media_index, args.selector)
            record["final_url"] = str(resp.url)
            pages.append(record)
            print(f"[OK]   ({len(pages):03d}) {url} | {record['word_count']} words | {len(record['images'])} imgs")

            for link in links:
                if link not in visited:
                    queue.append(link)
            time.sleep(args.delay)

    (ARCHIVE_DIR / "pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
    (ARCHIVE_DIR / "crawl_errors.json").write_text(json.dumps(errors, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDone! Archived {len(pages)} pages, {len(media_index)} images, {len(errors)} errors.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Crawl and archive godrati.com")
    p.add_argument("--delay", type=float, default=0.5)
    p.add_argument("--max-pages", type=int, default=300)
    p.add_argument("--probe-news", action="store_true")
    p.add_argument("--max-news-id", type=int, default=80)
    p.add_argument("--selector", type=str, default=None)
    p.add_argument("--insecure", action="store_true")
    crawl(p.parse_args())