"""Enrich newly fetched tools with SEO-structured review fields.

Uses an OpenAI-compatible Chat Completions API if OPENAI_API_KEY is set,
or falls back to a clean deterministic template so the pipeline works offline.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TOOLS_PATH = ROOT_DIR / "data" / "tools.json"

SYSTEM_PROMPT = (
    "You are an objective SaaS & AI tool reviewer. Given a tool name, tagline, "
    "category, and URL, return a JSON object with keys: "
    "'summary' (2 concise sentences explaining who it is for and what it solves), "
    "'pricing' (short pricing summary), "
    "'pros' (list of 3 short strings), "
    "'cons' (list of 2 short strings), "
    "'faqs' (list of 2 objects with 'q' and 'a'). "
    "Do not invent fake benchmarks. Output valid JSON only."
)


def call_llm(tool: dict, api_key: str, base_url: str, model: str) -> dict:
    """Call an OpenAI-compatible chat completions endpoint."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    user_msg = (
        f"Name: {tool['name']}\n"
        f"Tagline: {tool.get('tagline', '')}\n"
        f"Category: {tool.get('category', 'Productivity')}\n"
        f"URL: {tool.get('official_url', '')}"
    )
    body = json.dumps(
        {
            "model": model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            "temperature": 0.4,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


def template_fallback(tool: dict) -> dict:
    """Provide structured default content when no LLM API key is configured."""
    name = tool["name"]
    category = tool.get("category", "Productivity")
    tagline = tool.get("tagline", f"{name} is a modern AI tool.")
    return {
        "summary": (
            f"{name} is a {category.lower()} solution designed to help users "
            f"streamline workflows. {tagline}"
        ),
        "pricing": tool.get("pricing") or "Check official site for current pricing tiers.",
        "pros": [
            f"Focused on {category.lower()} use cases",
            "Quick web-based onboarding",
            "Active recent launch and community interest",
        ],
        "cons": [
            "Newer product; verify long-term roadmap before enterprise rollout",
            "Pricing and limits may change as features evolve",
        ],
        "faqs": [
            {
                "q": f"What is {name} used for?",
                "a": f"{name} helps teams and creators in the {category} space: {tagline}",
            },
            {
                "q": f"Does {name} offer a free trial?",
                "a": "Visit the official website via the link above to check current free tier or trial availability.",
            },
        ],
    }


def main() -> None:
    if not TOOLS_PATH.exists():
        print("[generate_content] data/tools.json not found.")
        return

    tools = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.deepseek.com/v1").strip()
    model = os.environ.get("OPENAI_MODEL", "deepseek-chat").strip()

    updated = 0
    for tool in tools:
        if not tool.get("needs_enrichment") and tool.get("summary"):
            continue

        enriched = None
        if api_key:
            try:
                enriched = call_llm(tool, api_key, base_url, model)
                print(f"[generate_content] LLM enriched: {tool['name']}")
            except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
                print(f"[generate_content] LLM failed for {tool['name']}, using fallback: {exc}")

        if enriched is None:
            enriched = template_fallback(tool)
            print(f"[generate_content] Template enriched: {tool['name']}")

        tool["summary"] = enriched.get("summary", tool.get("summary", ""))
        tool["pricing"] = enriched.get("pricing", tool.get("pricing", ""))
        tool["pros"] = enriched.get("pros", [])
        tool["cons"] = enriched.get("cons", [])
        tool["faqs"] = enriched.get("faqs", [])
        tool["needs_enrichment"] = False
        updated += 1

    if updated:
        TOOLS_PATH.write_text(
            json.dumps(tools, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    print(f"[generate_content] Done. {updated} tools enriched.")


if __name__ == "__main__":
    main()
