# AIToolRadar — Automated AI & SaaS Affiliate Hub

A zero-dependency Python pipeline that automatically discovers trending AI tools, generates SEO-structured reviews, builds a static website, and deploys daily via GitHub Actions + GitHub Pages (or Cloudflare Pages).

## Project Structure

- `data/site_config.json` — Site name, domain (`site_url`), and categories.
- `data/affiliates.json` — Your affiliate tracking URLs mapped by tool `slug`.
- `data/tools.json` — Tool database (seed + auto-fetched entries).
- `scripts/fetch_tools.py` — Fetches recent AI launches from Hacker News Show HN.
- `scripts/generate_content.py` — Enriches new tools via OpenAI-compatible LLM (falls back to template mode if `OPENAI_API_KEY` is unset).
- `scripts/build_site.py` — Compiles `dist/` with `index.html`, `tools/<slug>.html`, `sitemap.xml`, and `robots.txt`.
- `.github/workflows/auto_publish.yml` — Daily cron workflow.

## Quick Local Test

```bash
python scripts/fetch_tools.py
python scripts/generate_content.py
python scripts/build_site.py
```

Then open `dist/index.html` in your browser (or run `python -m http.server 8000 -d dist`).

## How to Monetize (Step-by-Step)

1. **Apply to SaaS Affiliate Networks**:
   - **PartnerStack** (Make, ElevenLabs, Notion, Gorgias, etc. — 20%–50% commissions)
   - **Impact.com** & **FirstPromoter** (Jasper, Copy.ai, Semrush, etc.)
2. **Update `data/affiliates.json`**:
   - Replace `YOUR_AFFILIATE_ID` with your approved tracking links.
3. **Set Up Free Automated Hosting**:
   - Push this folder to a GitHub repository.
   - Enable **Settings → Pages → Source: GitHub Actions** (or connect the repo to **Cloudflare Pages** with build command `python scripts/build_site.py` and output `dist`).
   - Add `OPENAI_API_KEY` in **Settings → Secrets and variables → Actions** for AI-written reviews.
4. **Get Google Traffic**:
   - Buy a low-cost `.com` / `.ai` / `.io` domain (~$10/yr), update `site_url` in `data/site_config.json`, and submit `sitemap.xml` to **Google Search Console**.
