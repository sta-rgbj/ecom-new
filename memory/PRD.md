# Celesta Glow — Product Requirements

## Original problem statement
Clone https://github.com/shadnazar/Ecomtest.git and run it; iterate from there.

## Stack
- React (CRA + craco) + TailwindCSS + Shadcn UI
- FastAPI (async) + Motor (MongoDB)
- Razorpay, Delhivery, Cloudinary, SendGrid + Gmail SMTP
- Emergent LLM key (Claude Sonnet / Haiku + Gemini Nano Banana)

## Implemented (date log)
- 2026-02-XX — Repo cloned to /app, dependencies installed, services up.
- **2026-02-XX — Bulk Product Import engine (NEW)**:
  • `routes/bulk_import.py` — admin-only endpoints: upload xlsx, start/pause/resume/cancel job, list jobs, get live status.
  • `services/bulk_import_service.py` — parses Excel (all sheets = brands), normalizes pricing (uses sheet column if present, else Band Margin Model <300=15% / 300-1000=10% / >1000=7%), runs async worker pool (configurable concurrency) that for each row: (1) scrapes brand-direct website via Shopify `/search/suggest.json` or generic `/search?q=` + OG-image extract; (2) calls Claude Haiku 4.5 via emergentintegrations with brand+name+scraped context → returns JSON {description, key_ingredients, benefits, niche, category, concerns, size, how_to_use, image_search_query}; (3) inserts product doc.
  • `services/brand_scraper.py` + `services/brand_websites.py` — 45+ brand → website mapping with Shopify auto-detection. Falls back to generic search + product page OG/meta scrape.
  • Resumable: items are individually statused in `import_jobs.items[]`; worker survives pod restarts via simple in-memory ACTIVE_JOBS flags (pause/cancel honored).
  • Dedup by slug — re-runs skip already-imported products.
  • Admin UI: `/admin/bulk-import` (linked in sidebar) — drag-and-drop upload, live progress bar (done/failed/skipped), brand-counts chips, latest-activity feed polled every 2s, start/pause/resume/cancel buttons, jobs list table.
- **2026-02-XX — Pricing strategy from "Universal Website Profitability Strategy.docx"**:
  • Free shipping ≥ ₹999 (was ₹200)
  • ₹99 flat convenience-and-delivery fee when cart < ₹999 (was ₹50)
  • MOQ block at ₹300 — checkout disabled with banner "Add ₹X more to checkout"
  • All 3 rules enforced server-side (`/api/cart/validate` AND `/api/orders` POST), surfaced in cart UI.

## Verified
- Smoke-tested 76-product run from real 9,706-row pricing workbook. Niche/category classification correct on every spot-check (sunscreen → sunscreen, retinol C23 → anti-aging, AHA liquid → exfoliators, snail cream → moisturizer-cream). Brand-site scrape successful for Shopify-hosted brands (Mirabelle, Cosrx subset).

## Backlog
- 🟡 P1: Cart breakdown line for convenience fee — already wired, verify mobile rendering after first real import.
- 🟢 P2: Improve brand-image accuracy — most non-Shopify brand sites need bespoke scrapers. Currently we fall back to OG-image from search page (sometimes generic).
- 🟢 P2: After a full import, add an "Apply Brand SEO" cron that re-runs the LLM enrichment with stronger description for high-velocity SKUs.
- 🟢 P2: Razorpay Payouts API for automated referral withdrawal.

## Test credentials
- Admin: `celestaglow2024` at /admin → then /admin/bulk-import
