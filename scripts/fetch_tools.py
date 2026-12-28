"""Fetch trending AI & SaaS tool launches from public APIs (Hacker News Show HN).

Uses only Python standard library so it runs anywhere with zero extra packages.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TOOLS_PATH = ROOT_DIR / "data" / "tools.json"
HN_API_URL = (
    "https://hn.algolia.com/api/v1/search_by_date"
    "?query=AI&tags=show_hn&hitsPerPage=20"
)
MAX_NEW_PER_RUN = 3


def slugify(text: str) -> str:
    """Convert a tool title into a clean URL slug."""
    cleaned = re.sub(r"^show\s+hn:\s*", "", text.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", cleaned).strip("-").lower()
    return cleaned[:48] or "ai-tool"


def clean_name(title: str) -> str:
    """Extract a readable tool name from a Show HN title."""
    without_prefix = re.sub(r"^show\s+hn:\s*", "", title.strip(), flags=re.IGNORECASE)
    # Split on common separators like " - ", " – ", "-", ": ", or " | "
    for sep in (" – ", " - ", "- ", ": ", " | "):
        if sep in without_prefix:
            candidate = without_prefix.split(sep, 1)[0].strip()
            if 2 <= len(candidate) <= 45:
                return candidate
    if len(without_prefix) <= 50:
        return without_prefix
    return without_prefix[:50].rsplit(" ", 1)[0]


def guess_category(text: str) -> str:
    """Assign a broad site category based on keywords."""
    lower = text.lower()
    if any(k in lower for k in ("video", "voice", "audio", "podcast", "image")):
        return "Video & Audio"
    if any(k in lower for k in ("code", "dev", "api", "sql", "git", "debug", "cli")):
        return "Coding & Dev"
    if any(k in lower for k in ("automat", "workflow", "agent", "scrape", "bot")):
        return "Automation"
    if any(k in lower for k in ("write", "seo", "blog", "content", "copy")):
        return "Writing & SEO"
    return "Productivity"


def load_tools() -> list[dict]:
    if not TOOLS_PATH.exists():
        return []
    return json.loads(TOOLS_PATH.read_text(encoding="utf-8"))


def save_tools(tools: list[dict]) -> None:
    TOOLS_PATH.write_text(
        json.dumps(tools, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def fetch_hn_launches() -> list[dict]:
    req = urllib.request.Request(
        HN_API_URL,
        headers={"User-Agent": "AIToolRadarBot/1.0 (+https://example.com)"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("hits", [])


def main() -> None:
    tools = load_tools()
    existing_slugs = {t["slug"] for t in tools}
    existing_urls = {t.get("official_url", "").rstrip("/") for t in tools}

    try:
        hits = fetch_hn_launches()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[fetch_tools] Network/API error, skipping fetch: {exc}")
        return

    added = 0
    today = dt.date.today().isoformat()

    for hit in hits:
        if added >= MAX_NEW_PER_RUN:
            break
        url = (hit.get("url") or "").strip().rstrip("/")
        title = (hit.get("title") or "").strip()
        if not url or not title or url in existing_urls:
            continue
        # Skip GitHub repos or social links if we want product landing pages
        if "news.ycombinator.com" in url:
            continue

        name = clean_name(title)
        slug = slugify(name)
        if slug in existing_slugs:
            continue

        tools.append(
            {
                "slug": slug,
                "name": name,
                "tagline": re.sub(r"^show\s+hn:\s*", "", title, flags=re.IGNORECASE),
                "category": guess_category(title),
                "official_url": url,
                "pricing": "Check official site for latest pricing",
                "source": "hacker_news",
                "added_at": today,
                "needs_enrichment": True,
            }
        )
        existing_slugs.add(slug)
        existing_urls.add(url)
        added += 1
        print(f"[fetch_tools] Added: {name} ({url})")

    if added:
        save_tools(tools)
    print(f"[fetch_tools] Done. {added} new tools added (total: {len(tools)}).")


if __name__ == "__main__":
    main()
