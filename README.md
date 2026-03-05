# Mosaic Competitive Intelligence System

Production-ready starter to scrape **real Meta Ad Library data** for Mosaic brands (Bebodywise, Man Matters, Little Joys), classify creative/messaging patterns, and deliver a daily-updating dashboard + weekly AI brief.

## Competitor universe (researched + mapped)

| Competitor | Primary overlap | Mapped Mosaic brand | Why it is a relevant competitor |
|---|---|---|---|
| Nua | Femcare / menstrual wellness | Bebodywise | Competes on women wellness/femcare problem-solution messaging and D2C paid channels. |
| Plix | Nutrition supplements | Bebodywise | Shares wellness + ingestible beauty audience and high paid social intensity. |
| Minimalist | Ingredient-led skincare | Bebodywise | Competes for science-first beauty attention and performance media budget. |
| Wow Skin Science | Beauty and haircare | Bebodywise | Broad D2C beauty footprint with offer-led, funnel-heavy Meta activity. |
| Traya Health | Hair treatment | Man Matters | Direct overlap in hair-fall treatment narratives and clinical positioning. |
| Vedic | Men wellness | Man Matters | Competes in Ayurvedic vitality and men-focused wellness stories. |
| Bold Care | Sexual wellness for men | Man Matters | Highly adjacent category with authority + celebrity-driven ad playbooks. |
| The Man Company | Male grooming | Man Matters | Same male audience pool across grooming and performance acquisition channels. |
| Mamaearth | Baby/family care | Little Joys | Massive share of voice in baby-safe product messaging and parenting segments. |
| Moms & Co. | Pregnancy and baby care | Little Joys | Strong overlap in maternal trust/safety narratives. |
| Carmesi | Women hygiene | Little Joys | Relevant to postpartum/female care journeys and trust-focused creatives. |
| Kapiva | Family wellness / Ayurveda | Little Joys | Competes for household wellness outcomes and family-oriented ad hooks. |

> Supports 12 seeded competitors out-of-the-box and can expand via dashboard live search/add.

## What it does

1. Pulls data from Meta Ad Library API (`ads_archive`) for each competitor daily.
2. Auto-tags ads by:
   - Ad type: static/video/carousel
   - Message theme: UGC, doctor authority, discount, problem-solution, community
   - Creative format: UGC testimonial, doctor-backed, promotion-first, animated, product-shot
3. Computes trend insights and weekly brief including:
   - Share shifts over time windows (e.g., UGC share now vs previous window)
   - Brand-level narrative shifts
   - Longest-running ads (longevity signal)
   - Gap detection (formats/themes not used)
4. Provides a filterable web dashboard with live competitor search and ad filtering by brand, format, recency, theme.

## Real data requirement

This system uses **real Meta Ad Library public access** through the Graph API endpoint:

- `https://graph.facebook.com/{version}/ads_archive`

You must provide:

- `META_ACCESS_TOKEN` with Ad Library API access.

Without token, ingestion fails intentionally (to avoid fake/mock outputs).

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export META_ACCESS_TOKEN="<your-token>"
uvicorn app.main:app --reload
```

Open `http://localhost:8000`.

## Daily updates

- Built-in APScheduler job runs daily (`SCHEDULE_CRON`, default `0 4 * * *` UTC).
- Also callable manually:

```bash
python scripts/run_pipeline.py
```

## Deploy to cloud

### Option A: Render / Railway / Fly.io
- Use included `Dockerfile`.
- Set env vars: `META_ACCESS_TOKEN`, `META_AD_COUNTRY`, `SCHEDULE_CRON`.
- Mount persistent volume for `/app/data`.

### Option B: Any container platform

```bash
docker compose up --build
```

## API endpoints

- `GET /api/ads?brand=&format=&theme=&recency_days=`
- `GET /api/competitors/search?q=...`
- `POST /api/competitors` (add new competitor)
- `POST /api/run-ingestion` (trigger now)
- `GET /api/insights` (longevity + gap analysis)

## Notes for production hardening

- Add retry/backoff + pagination cursor traversal for full archive depth.
- Add warehouse (Postgres/BigQuery) for long-term trend analysis.
- Add LLM summarizer for richer weekly briefs with anomaly detection.
- Add authentication/role-based access for team use.
