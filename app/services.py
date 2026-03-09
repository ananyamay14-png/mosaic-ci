from __future__ import annotations

import json
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any, Iterable

import httpx
from sqlmodel import Session, select

from .config import COMPETITOR_SEEDS, META_ACCESS_TOKEN, META_AD_COUNTRY, META_API_VERSION
from .models import Ad, Competitor, InsightSnapshot, WeeklyBrief
from .classification import classify_ad_type, classify_creative_format, classify_theme


META_ENDPOINT = f'https://graph.facebook.com/{META_API_VERSION}/ads_archive'


def seed_competitors(session: Session) -> None:
    for name, category, target_brand, rationale in COMPETITOR_SEEDS:
        exists = session.exec(select(Competitor).where(Competitor.name == name)).first()
        if not exists:
            session.add(
                Competitor(
                    name=name,
                    category=category,
                    target_brand=target_brand,
                    rationale=rationale,
                )
            )
    session.commit()


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    return datetime.strptime(value, '%Y-%m-%d').date()


def fetch_meta_ads(query: str, limit: int = 100) -> list[dict[str, Any]]:
    if not META_ACCESS_TOKEN:
        raise RuntimeError('META_ACCESS_TOKEN missing. Set env var to fetch real Meta Ad Library data.')

    params = {
        'access_token': META_ACCESS_TOKEN,
        'ad_reached_countries': f"['{META_AD_COUNTRY}']",
        'search_terms': query,
        'ad_type': 'ALL',
        'ad_active_status': 'ALL',
        'fields': ','.join(
            [
                'id',
                'ad_creation_time',
                'ad_delivery_start_time',
                'ad_delivery_stop_time',
                'ad_creative_bodies',
                'ad_creative_link_captions',
                'ad_creative_link_descriptions',
                'ad_creative_link_titles',
                'page_name',
                'publisher_platforms',
                'spend',
                'impressions',
            ]
        ),
        'limit': min(limit, 300),
    }
    with httpx.Client(timeout=45) as client:
        response = client.get(META_ENDPOINT, params=params)
        response.raise_for_status()
        payload = response.json()
        return payload.get('data', [])


def ingest_competitor_ads(session: Session, competitor: Competitor) -> int:
    ads = fetch_meta_ads(competitor.name)
    upserts = 0
    for item in ads:
        ad_text = ' '.join(item.get('ad_creative_bodies') or [])
        ad_archive_id = str(item.get('id'))
        existing = session.exec(select(Ad).where(Ad.ad_archive_id == ad_archive_id)).first()

        data = {
            'ad_archive_id': ad_archive_id,
            'competitor_name': competitor.name,
            'page_name': item.get('page_name', competitor.name),
            'ad_type': classify_ad_type(item),
            'creative_format': classify_creative_format(item, ad_text),
            'message_theme': classify_theme(ad_text),
            'ad_text': ad_text[:4000],
            'ad_delivery_start': _parse_date(item.get('ad_delivery_start_time')),
            'ad_delivery_stop': _parse_date(item.get('ad_delivery_stop_time')),
            'is_active': item.get('ad_delivery_stop_time') is None,
            'spend_lower': (item.get('spend') or {}).get('lower_bound'),
            'spend_upper': (item.get('spend') or {}).get('upper_bound'),
            'impressions_lower': (item.get('impressions') or {}).get('lower_bound'),
            'impressions_upper': (item.get('impressions') or {}).get('upper_bound'),
            'publisher_platforms': json.dumps(item.get('publisher_platforms') or []),
            'raw_json': json.dumps(item),
            'last_seen_at': datetime.utcnow(),
        }

        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
        else:
            session.add(Ad(**data))
        upserts += 1

    session.commit()
    return upserts


def run_daily_ingestion(session: Session) -> dict[str, int]:
    counts: dict[str, int] = {}
    competitors = session.exec(select(Competitor).where(Competitor.active == True)).all()
    for competitor in competitors:
        counts[competitor.name] = ingest_competitor_ads(session, competitor)
    return counts


def _share(counter: Counter[str], key: str) -> float:
    total = sum(counter.values())
    return 0.0 if total == 0 else round((counter.get(key, 0) / total) * 100, 1)


def generate_insights(session: Session, window_days: int = 90) -> str:
    end = datetime.utcnow().date()
    start = end - timedelta(days=window_days)
    previous_start = start - timedelta(days=window_days)

    current_ads = session.exec(select(Ad).where(Ad.ad_delivery_start >= start)).all()
    previous_ads = session.exec(
        select(Ad).where(Ad.ad_delivery_start >= previous_start).where(Ad.ad_delivery_start < start)
    ).all()

    c_counter = Counter([a.creative_format for a in current_ads])
    p_counter = Counter([a.creative_format for a in previous_ads])

    ugc_now = _share(c_counter, 'UGC-style testimonial')
    ugc_prev = _share(p_counter, 'UGC-style testimonial')

    lines = [
        f"- {ugc_now}% of competitor ads are UGC-style testimonials, vs {ugc_prev}% in the prior {window_days}-day window.",
    ]

    for brand in {a.competitor_name for a in current_ads}:
        brand_current = [a for a in current_ads if a.competitor_name == brand]
        brand_previous = [a for a in previous_ads if a.competitor_name == brand]
        bc = Counter([a.creative_format for a in brand_current])
        bp = Counter([a.creative_format for a in brand_previous])
        if not brand_current:
            continue
        top_now = bc.most_common(1)[0][0]
        top_prev = bp.most_common(1)[0][0] if bp else 'n/a'
        if top_now != top_prev and top_prev != 'n/a':
            lines.append(f"- {brand} shifted from {top_prev} to {top_now} this period.")

    markdown = '\n'.join(lines)
    session.add(InsightSnapshot(time_window_days=window_days, summary_markdown=markdown))
    session.commit()
    return markdown


def longest_running_ads(session: Session, top_n: int = 10) -> list[Ad]:
    ads = session.exec(select(Ad)).all()
    now = datetime.utcnow().date()
    ranked = sorted(
        ads,
        key=lambda a: ((a.ad_delivery_stop or now) - (a.ad_delivery_start or now)).days,
        reverse=True,
    )
    return ranked[:top_n]


def detect_gaps(session: Session) -> dict[str, list[str]]:
    all_ads = session.exec(select(Ad)).all()
    formats = {a.creative_format for a in all_ads}
    themes = {a.message_theme for a in all_ads}

    ideal_formats = {'UGC-style testimonial', 'doctor-backed authority', 'promotion-first', 'animated explainer'}
    ideal_themes = {'ugc/testimonial', 'doctor/expert authority', 'offer/discount', 'community/storytelling'}

    return {
        'unused_formats': sorted(list(ideal_formats - formats)),
        'underused_themes': sorted(list(ideal_themes - themes)),
    }


def generate_weekly_brief(session: Session) -> str:
    insights = generate_insights(session, window_days=30)
    gaps = detect_gaps(session)
    long_ads = longest_running_ads(session, top_n=5)

    brief = [
        '# Weekly Competitive Intelligence Brief',
        insights,
        '## Longevity Signals',
    ]

    for ad in long_ads:
        if ad.ad_delivery_start:
            days_live = ((ad.ad_delivery_stop or datetime.utcnow().date()) - ad.ad_delivery_start).days
            brief.append(f"- {ad.competitor_name}: ad {ad.ad_archive_id} running {days_live} days ({ad.creative_format} / {ad.message_theme}).")

    brief.append('## White-Space Opportunities')
    brief.append(f"- Creative formats not currently used: {', '.join(gaps['unused_formats']) or 'None'}")
    brief.append(f"- Message themes underused: {', '.join(gaps['underused_themes']) or 'None'}")

    week_end = datetime.utcnow().date()
    week_start = week_end - timedelta(days=6)
    markdown = '\n'.join(brief)
    session.add(WeeklyBrief(week_start=week_start, week_end=week_end, brief_markdown=markdown))
    session.commit()
    return markdown


def search_competitors(session: Session, q: str) -> list[Competitor]:
    pattern = f'%{q.strip()}%'
    return session.exec(select(Competitor).where(Competitor.name.like(pattern))).all()
