# Celesta Glow CRM Platform - PRD

## Original Problem Statements (chronological)
1. Iter 1 — Clone `shadnazar/Sales-crm` and have it running.
2. Iter 2 — Build full Agent Sales ecosystem.
3. Iter 3 — Mobile-first storefront redesign + Razorpay LIVE + withdraws.
4. Iter 4 (this) — Fix alignments, simplify bottom nav to 3 items, swap seed catalogue with user's exact 5 products + Anti-Aging Kit, redesign featured kit card to match user reference, enrich cart + checkout with trust elements + reviews + FAQ + upsell, inventory auto-deduction on SM approval (combos deduct children), commission expense logging, agent-payout expense logging, SM withdraw view, agent vs telecaller order badges in main orders page.

## Architecture
- Backend: FastAPI + MongoDB. Agent Store = `backend/agent_store.py` (~1350 LOC) mounted at the bottom of `server.py`.
- Frontend:
  - `pages/Storefront.jsx` — mobile-first storefront + agent portal (3-item bottom nav: Home / Categories / Cart).
  - `components/AgentSalesPanel.jsx` — Sales Manager Agent Sales tab + SM read-only withdraw view.
  - `components/StoreAdminPanel.jsx` — Admin Razorpay + products/combos editor.
  - `components/AgentWithdrawPanel.jsx` — HR / Admin / Finance withdraw processing.

## What's Been Implemented (cumulative)

### Iter 4 — Polish + Connections (this session) ✅

**Storefront polish**
- Header → 3-column grid: hamburger left | CELESTA centered | search + cart right (no more off-center alignment).
- Bottom navigation reduced to **Home / Categories / Cart** (removed Routine + Account).
- **Mandatory Anti-Aging Kit card** (matches user IMG_2022 design):
  - Photo on top, dark green gradient body, amber `SAVE ₹600` pill, serif title, 5-star rating + reviews, "What's Inside" checklist (Cleanser/Serum/Eye Cream/Night Cream/Sunscreen), big ₹1,899 price + ₹2,499 strikethrough, gradient orange "Add Complete Kit" CTA.
- Now picks the "Complete Anti-Aging Kit" combo first by name match (not array index).

**Cart page (was empty — now rich)**
- Promo code card (WELCOME50 → ₹50 OFF).
- "You save ₹X" green callout.
- Free-shipping unlock progress message ("Add ₹X more to unlock FREE shipping").
- 3-column trust strip (100% Secure / Fast Shipping / 30-Day Returns).
- **Customer reviews carousel** (horizontal swipe).
- "You may also like" upsell carousel (real products with quick-add).
- FAQ accordion (shipping / COD / returns).

**Checkout page (now feels premium)**
- "Secure Checkout" heading with "SSL encrypted • PCI compliant • Powered by Razorpay" sub-line.
- 3-step indicator (Cart → Details → Done).
- Sectioned form (📞 Contact, 📦 Shipping Address, 💳 Payment).
- Payment cards with incentive labels: COD +₹40 vs Pay Online "Save ₹40".
- Gradient trust strip (100% Safe / Fast Delivery / 30-Day Returns).
- Reviews carousel + SSL/Brand/FSSAI trust seals at bottom.
- Gradient green "🔒 Place Order" CTA.

**Product catalogue (replaced with user's exact 5 products + kit)**
1. Celesta Glow Gentle Cleanser — ₹299 / MRP ₹399 (100 ml)
2. Celesta Glow Daily Defense Sunscreen SPF 50 PA+++ — ₹399 / ₹499 (100 ml)
3. Celesta Glow Caffeine Under Eye Cream — ₹349 / ₹449 (15 g)
4. Celesta Glow Advanced Retinoid Night Cream — ₹499 / ₹599 (50 ml)
5. Celesta Glow Advanced Face Serum — ₹449 / ₹549 (30 ml)
- Combos: Celesta Glow Anti-Aging Skincare Kit (all 5) ₹1,899 / ₹2,499 SAVE ₹600; Day Glow Routine ₹999 / ₹1,347; Night Renewal Routine ₹1,099 / ₹1,447.
- Each product has full ingredients list, tagline, benefits, how-to-use, suitability — all editable from Admin → 🛍 Store → Products (MRP + sale price both editable separately).

**Backend connections**
- **Inventory auto-deduction** on `POST /sales-manager/agent-orders/{oid}/approve`. Combos deduct CHILD products (combo's own stock untouched). Idempotent: only deducts if order was actually `pending`.
- **Commission expense reservation** — on approve, writes to `db.expenses` with `id=comm-{oid}`, `type=agent_commission`, `status=reserved`, `category=Sales / Agent Commission`.
- **Agent-payout expense** — on HR mark-paid, writes `db.expenses` with `id=wd-{wid}`, `type=agent_payout`, `status=paid`, `transaction_ref`, `paid_by`, `category=Agent Payout`.
- **Sales Manager withdraw view** — `GET /api/sales-manager/withdraw-requests` (read-only; admin sees all, SM sees only their agents'). New "Withdraws" sub-tab in Agent Sales panel.
- **Orders source badge** — `OrdersPanel.js` now shows `🌟 AGENT · {agent_name}` for orders with `source=agent_store`, and `📞 TELECALLER` otherwise. Visible in admin / sales-manager / district-manager orders sections.

### Testing
- Iter 4: **38/38 backend tests passed** (13 new + 25 regression). 3 minor advisory items — idempotency guard added in `/approve` so re-approval no longer double-deducts.

## Test Credentials
See `/app/memory/test_credentials.md`. Live Razorpay keys are configured.

## Deferred (P1/P2 still open)
- Admin → Products linkage to store_products with a "Connect to Store" button (mentioned but not fully built — store products are independently editable via Admin → 🛍 Store).
- Daily report generation overhaul for content/digital/social/HR roles.
- HR Employees — role-grouped dropdown.
- Telecaller-specific sales dropdown.
- Auto WhatsApp + Email customer on SM approval.

## Date
- 2026-01 (clone), 2026-05-26 (Iter 2 + 3 + 4)
