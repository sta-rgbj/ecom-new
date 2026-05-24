# Celesta Glow — Product Requirements

## Original problem statement
Clone https://github.com/shadnazar/Ecomtest.git and run it as-is.
Reference live deployment: https://prelauch.celestaglow.com

## Stack
- React (CRA + craco) + TailwindCSS + Shadcn UI
- FastAPI (async) + Motor (MongoDB)
- Razorpay (checkout), Delhivery (shipping), Cloudinary (image hosting)
- SendGrid + Gmail SMTP (transactional email)
- Emergent LLM key (Claude Sonnet for AI auto-fill, Gemini Nano Banana for image AI)

## Core features (already implemented in repo)
- Niche browsing: Anti-Aging / Skincare / Cosmetics
- Product catalog, combos, coupons, referrals
- Customer email-OTP auth + cart + order tracking
- Cart + Razorpay checkout + COD
- Admin panel (catalog, banners, combos, coupons, employees, withdrawals, subcategories)
- Employee panel with permissions
- AI auto-fill for products, blog generator, skin analyzer
- SEO/AEO: dynamic sitemap, JSON-LD schema, robots.txt
- MongoDB-backed sessions (multi-pod safe)
- 27 sample products seeded automatically on first boot

## Setup done (2026-02-XX)
- Cloned repo into /app (preserved .env files)
- Installed Python deps via pip, frontend deps via yarn
- Set EMERGENT_LLM_KEY in backend/.env
- Default ADMIN_PASSWORD=celestaglow2024
- Third-party keys left blank (Razorpay/Cloudinary/SendGrid/Delhivery/SMTP)
  — app falls back gracefully: COD-only checkout, no email sends, no Cloudinary upload, no auto-shipping.

## Backlog
- 🟡 P1: Add 3rd-party keys when ready: Razorpay, Cloudinary, SendGrid, Delhivery, Gmail SMTP
- 🟡 P1: Run full end-to-end test of customer flow with testing agent
- 🟢 P2: Razorpay Payouts API for automated referral withdrawal
- 🟢 P2: AI image generation button next to image uploader (Nano Banana)

## Test credentials
- Admin: password `celestaglow2024` at /admin
