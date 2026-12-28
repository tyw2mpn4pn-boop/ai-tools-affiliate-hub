"""Build a fast, SEO-ready static website in dist/ from data/tools.json."""

from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"

BASE_CSS = """
:root {
  --bg: #0b0f19;
  --surface: #131a2a;
  --border: #232d45;
  --text: #e6ecf5;
  --muted: #93a1bd;
  --accent: #4f8cff;
  --accent-hover: #3b76e8;
  --green: #22c55e;
  --red: #ef4444;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.container { max-width: 1080px; margin: 0 auto; padding: 0 20px; }
header {
  border-bottom: 1px solid var(--border);
  padding: 18px 0;
  background: rgba(11, 15, 25, 0.9);
  position: sticky;
  top: 0;
  backdrop-filter: blur(8px);
}
.nav { display: flex; justify-content: space-between; align-items: center; }
.brand { font-size: 1.25rem; font-weight: 700; color: var(--text); }
.hero { padding: 48px 0 28px; text-align: center; }
.hero h1 { font-size: 2.2rem; margin: 0 0 12px; }
.hero p { color: var(--muted); max-width: 640px; margin: 0 auto 24px; }
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
  margin-bottom: 32px;
}
.search-input {
  width: 100%;
  max-width: 420px;
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-size: 0.95rem;
}
.pill {
  padding: 7px 14px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  cursor: pointer;
  font-size: 0.85rem;
}
.pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 18px;
  margin-bottom: 48px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.badge {
  display: inline-block;
  font-size: 0.75rem;
  padding: 3px 9px;
  border-radius: 6px;
  background: rgba(79, 140, 255, 0.15);
  color: var(--accent);
  margin-bottom: 10px;
}
.card h2 { font-size: 1.15rem; margin: 0 0 8px; }
.card p { color: var(--muted); font-size: 0.92rem; margin: 0 0 14px; }
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  border-top: 1px solid var(--border);
  padding-top: 12px;
  font-size: 0.85rem;
}
.card-footer a { white-space: nowrap; }
.btn {
  display: inline-block;
  background: var(--accent);
  color: #fff !important;
  padding: 9px 16px;
  border-radius: 8px;
  font-weight: 600;
  text-decoration: none !important;
}
.btn:hover { background: var(--accent-hover); }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin: 24px 0; }
@media (max-width: 700px) { .two-col { grid-template-columns: 1fr; } }
.box {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 18px;
}
.box h3 { margin-top: 0; }
.pros li::marker { color: var(--green); }
.cons li::marker { color: var(--red); }
footer {
  border-top: 1px solid var(--border);
  padding: 28px 0;
  color: var(--muted);
  font-size: 0.85rem;
  text-align: center;
}
"""


def resolve_outbound_url(tool: dict, affiliates: dict, default_ref: str) -> tuple[str, bool]:
    """Return (outbound_url, is_affiliate)."""
    slug = tool["slug"]
    if slug in affiliates and affiliates[slug].get("affiliate_url"):
        return affiliates[slug]["affiliate_url"], True
    base = tool.get("official_url", "#")
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}{default_ref}", False


def render_head(title: str, description: str, canonical: str, extra_jsonld: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <link rel="canonical" href="{html.escape(canonical)}" />
  <style>{BASE_CSS}</style>
  {extra_jsonld}
</head>"""


def render_header(site_name: str, home_href: str) -> str:
    return f"""
<header>
  <div class="container nav">
    <a class="brand" href="{home_href}">{html.escape(site_name)}</a>
    <span style="color: var(--muted); font-size: 0.85rem;">Daily AI & SaaS Reviews</span>
  </div>
</header>"""


def render_footer(site_name: str) -> str:
    year = dt.date.today().year
    return f"""
<footer>
  <div class="container">
    <p><strong>Affiliate Disclosure:</strong> Some outbound links on {html.escape(site_name)} are affiliate links. If you sign up through them, we may earn a commission at no extra cost to you.</p>
    <p>&copy; {year} {html.escape(site_name)}. All rights reserved.</p>
  </div>
</footer>"""


def build_index(config: dict, tools: list[dict], comparisons: list[dict]) -> str:
    site_name = config["site_name"]
    tagline = config["site_tagline"]
    site_url = config["site_url"].rstrip("/")

    comp_links = "".join(
        f'<li><a href="compare/{html.escape(c["slug"])}.html">{html.escape(c["title"])}</a></li>'
        for c in comparisons
    )
    comparisons_section = (
        f'<section class="box" style="margin-bottom:48px;"><h2>Popular Comparisons</h2><ul>{comp_links}</ul></section>'
        if comparisons
        else ""
    )

    categories = sorted({t.get("category", "Productivity") for t in tools})
    pills = '<button class="pill active" data-cat="all">All</button>' + "".join(
        f'<button class="pill" data-cat="{html.escape(c)}">{html.escape(c)}</button>'
        for c in categories
    )

    cards = []
    for t in tools:
        cards.append(
            f"""
      <article class="card" data-cat="{html.escape(t.get('category', 'Productivity'))}" data-search="{html.escape((t['name'] + ' ' + t.get('tagline', '')).lower())}">
        <div>
          <span class="badge">{html.escape(t.get('category', 'Productivity'))}</span>
          <h2><a href="tools/{html.escape(t['slug'])}.html">{html.escape(t['name'])}</a></h2>
          <p>{html.escape(t.get('tagline', ''))}</p>
        </div>
        <div class="card-footer">
          <span style="color: var(--muted);">{html.escape(t.get('pricing', 'See review'))}</span>
          <a href="tools/{html.escape(t['slug'])}.html">Read Review &rarr;</a>
        </div>
      </article>"""
        )

    head = render_head(f"{site_name} — {tagline}", tagline, f"{site_url}/")
    return f"""{head}
<body>
{render_header(site_name, "index.html")}
<main class="container">
  <section class="hero">
    <h1>{html.escape(site_name)}</h1>
    <p>{html.escape(tagline)}</p>
    <div class="controls">
      <input id="searchInput" class="search-input" type="search" placeholder="Search AI tools (e.g., voice, automation, SEO)..." />
    </div>
    <div class="controls" id="catPills">
      {pills}
    </div>
  </section>
  <section class="grid" id="toolGrid">
    {''.join(cards)}
  </section>
  {comparisons_section}
</main>
{render_footer(site_name)}
<script>
  const searchInput = document.getElementById('searchInput');
  const pills = document.querySelectorAll('#catPills .pill');
  const cards = document.querySelectorAll('#toolGrid .card');
  let activeCat = 'all';

  function filterCards() {{
    const q = searchInput.value.trim().toLowerCase();
    cards.forEach(card => {{
      const catMatch = activeCat === 'all' || card.dataset.cat === activeCat;
      const textMatch = !q || card.dataset.search.includes(q);
      card.style.display = (catMatch && textMatch) ? 'flex' : 'none';
    }});
  }}

  searchInput.addEventListener('input', filterCards);
  pills.forEach(btn => {{
    btn.addEventListener('click', () => {{
      pills.forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      activeCat = btn.dataset.cat;
      filterCards();
    }});
  }});
</script>
</body>
</html>
"""


def build_tool_page(config: dict, tool: dict, all_tools: list[dict], affiliates: dict) -> str:
    site_name = config["site_name"]
    site_url = config["site_url"].rstrip("/")
    slug = tool["slug"]
    outbound_url, is_aff = resolve_outbound_url(tool, affiliates, config.get("default_ref_param", "ref=site"))
    rel_attr = "sponsored nofollow noopener" if is_aff else "nofollow noopener"

    pros_html = "".join(f"<li>{html.escape(p)}</li>" for p in tool.get("pros", []))
    cons_html = "".join(f"<li>{html.escape(c)}</li>" for c in tool.get("cons", []))
    faqs_html = "".join(
        f"<div style='margin-bottom:14px;'><strong>{html.escape(f['q'])}</strong><p style='margin:4px 0;color:var(--muted);'>{html.escape(f['a'])}</p></div>"
        for f in tool.get("faqs", [])
    )

    related = [x for x in all_tools if x["slug"] != slug][:3]
    related_html = "".join(
        f'<li><a href="{html.escape(x["slug"])}.html">{html.escape(x["name"])}</a> — {html.escape(x.get("tagline", ""))}</li>'
        for x in related
    )

    schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": tool["name"],
        "applicationCategory": tool.get("category", "BusinessApplication"),
        "description": tool.get("summary", tool.get("tagline", "")),
        "url": tool.get("official_url", ""),
    }
    jsonld = f'<script type="application/ld+json">{json.dumps(schema)}</script>'

    title = f"{tool['name']} Review ({dt.date.today().year}): Pricing, Pros & Cons | {site_name}"
    desc = tool.get("summary") or tool.get("tagline", "")
    head = render_head(title, desc[:155], f"{site_url}/tools/{slug}.html", jsonld)

    return f"""{head}
<body>
{render_header(site_name, "../index.html")}
<main class="container" style="padding: 36px 20px;">
  <p><a href="../index.html">&larr; Back to all AI tools</a></p>
  <span class="badge">{html.escape(tool.get('category', 'Productivity'))}</span>
  <h1 style="margin: 6px 0 10px;">{html.escape(tool['name'])} Review</h1>
  <p style="font-size: 1.1rem; color: var(--muted);">{html.escape(tool.get('tagline', ''))}</p>

  <div class="box" style="margin: 24px 0; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;">
    <div>
      <strong>Pricing:</strong> <span style="color: var(--muted);">{html.escape(tool.get('pricing', 'See official site'))}</span><br/>
      <small style="color: var(--muted);">Updated: {html.escape(tool.get('added_at', ''))}</small>
    </div>
    <a class="btn" href="{html.escape(outbound_url)}" target="_blank" rel="{rel_attr}">Visit {html.escape(tool['name'])} &rarr;</a>
  </div>

  <section class="box">
    <h2>Overview</h2>
    <p>{html.escape(tool.get('summary', ''))}</p>
  </section>

  <section class="two-col">
    <div class="box">
      <h3>Pros</h3>
      <ul class="pros">{pros_html}</ul>
    </div>
    <div class="box">
      <h3>Cons</h3>
      <ul class="cons">{cons_html}</ul>
    </div>
  </section>

  <section class="box" style="margin-bottom: 24px;">
    <h2>Frequently Asked Questions</h2>
    {faqs_html}
  </section>

  <section class="box">
    <h2>Compare Other Tools</h2>
    <ul>{related_html}</ul>
  </section>
</main>
{render_footer(site_name)}
</body>
</html>
"""


def build_comparison_page(
    config: dict, comp: dict, tools_by_slug: dict, affiliates: dict
) -> str:
    site_name = config["site_name"]
    site_url = config["site_url"].rstrip("/")
    tool_a = tools_by_slug.get(comp["tool_a"], {"name": comp["tool_a"], "slug": comp["tool_a"], "official_url": "#"})
    outbound_a, is_aff_a = resolve_outbound_url(tool_a, affiliates, config.get("default_ref_param", "ref=site"))
    rel_a = "sponsored nofollow noopener" if is_aff_a else "nofollow noopener"

    rows_html = "".join(
        f"<tr><td style='padding:10px;border-bottom:1px solid var(--border);font-weight:600;'>{html.escape(r[0])}</td>"
        f"<td style='padding:10px;border-bottom:1px solid var(--border);'>{html.escape(r[1])}</td>"
        f"<td style='padding:10px;border-bottom:1px solid var(--border);color:var(--muted);'>{html.escape(r[2])}</td></tr>"
        for r in comp.get("rows", [])
    )

    head = render_head(f"{comp['title']} | {site_name}", comp["verdict"][:155], f"{site_url}/compare/{comp['slug']}.html")
    return f"""{head}
<body>
{render_header(site_name, "../index.html")}
<main class="container" style="padding: 36px 20px;">
  <p><a href="../index.html">&larr; Back to all AI tools</a></p>
  <h1>{html.escape(comp['title'])}</h1>
  <div class="box" style="margin: 20px 0;">
    <h2>Quick Verdict</h2>
    <p>{html.escape(comp['verdict'])}</p>
    <a class="btn" href="{html.escape(outbound_a)}" target="_blank" rel="{rel_a}">Try {html.escape(tool_a['name'])} &rarr;</a>
  </div>
  <div class="box" style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;text-align:left;">
      <thead>
        <tr>
          <th style="padding:10px;border-bottom:1px solid var(--border);">Feature</th>
          <th style="padding:10px;border-bottom:1px solid var(--border);">{html.escape(tool_a['name'])}</th>
          <th style="padding:10px;border-bottom:1px solid var(--border);">{html.escape(comp['tool_b_name'])}</th>
        </tr>
      </thead>
      <tbody>{rows_html}</tbody>
    </table>
  </div>
</main>
{render_footer(site_name)}
</body>
</html>
"""


def build_sitemap(site_url: str, tools: list[dict], comparisons: list[dict]) -> str:
    base = site_url.rstrip("/")
    today = dt.date.today().isoformat()
    urls = [f"<url><loc>{base}/</loc><lastmod>{today}</lastmod></url>"]
    for t in tools:
        urls.append(
            f"<url><loc>{base}/tools/{html.escape(t['slug'])}.html</loc><lastmod>{today}</lastmod></url>"
        )
    for c in comparisons:
        urls.append(
            f"<url><loc>{base}/compare/{html.escape(c['slug'])}.html</loc><lastmod>{today}</lastmod></url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main() -> None:
    config = json.loads((DATA_DIR / "site_config.json").read_text(encoding="utf-8"))
    affiliates = json.loads((DATA_DIR / "affiliates.json").read_text(encoding="utf-8"))
    tools = json.loads((DATA_DIR / "tools.json").read_text(encoding="utf-8"))
    comp_path = DATA_DIR / "comparisons.json"
    comparisons = json.loads(comp_path.read_text(encoding="utf-8")) if comp_path.exists() else []
    tools_by_slug = {t["slug"]: t for t in tools}

    tools_dir = DIST_DIR / "tools"
    compare_dir = DIST_DIR / "compare"
    tools_dir.mkdir(parents=True, exist_ok=True)
    compare_dir.mkdir(parents=True, exist_ok=True)

    (DIST_DIR / "index.html").write_text(build_index(config, tools, comparisons), encoding="utf-8")
    for tool in tools:
        (tools_dir / f"{tool['slug']}.html").write_text(
            build_tool_page(config, tool, tools, affiliates),
            encoding="utf-8",
        )
    for comp in comparisons:
        (compare_dir / f"{comp['slug']}.html").write_text(
            build_comparison_page(config, comp, tools_by_slug, affiliates),
            encoding="utf-8",
        )

    (DIST_DIR / "sitemap.xml").write_text(
        build_sitemap(config["site_url"], tools, comparisons), encoding="utf-8"
    )
    (DIST_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {config['site_url'].rstrip('/')}/sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"[build_site] Built {len(tools)} tool pages and {len(comparisons)} comparison pages into {DIST_DIR}")


if __name__ == "__main__":
    main()
