from __future__ import annotations

import os

TARGET_BRANDS = ['Bebodywise', 'Man Matters', 'Little Joys']

# Required by Meta Ad Library API
META_ACCESS_TOKEN = os.getenv('META_ACCESS_TOKEN', '')
META_API_VERSION = os.getenv('META_API_VERSION', 'v20.0')
META_AD_COUNTRY = os.getenv('META_AD_COUNTRY', 'IN')
SCRAPE_LOOKBACK_DAYS = int(os.getenv('SCRAPE_LOOKBACK_DAYS', '120'))
SCHEDULE_CRON = os.getenv('SCHEDULE_CRON', '0 4 * * *')  # daily @ 04:00 UTC

COMPETITOR_SEEDS = [
    ('Nua', 'femcare', 'Bebodywise', 'D2C women wellness/femcare brand with overlapping period-care and wellness messaging.'),
    ('Plix', 'nutrition', 'Bebodywise', 'Runs high-volume supplement ads targeting wellness-conscious audience similar to Bodywise product line.'),
    ('Minimalist', 'beauty', 'Bebodywise', 'Strong performance skincare competitor sharing ingredient-led beauty positioning.'),
    ('Wow Skin Science', 'beauty', 'Bebodywise', 'Mass-market skin/hair wellness player competing for beauty supplement + skincare attention.'),
    ('Traya Health', 'haircare', 'Man Matters', 'Direct overlap in hair-fall treatment and clinically framed male/female hair health journeys.'),
    ('Vedic', 'men-wellness', 'Man Matters', 'Ayurvedic men wellness positioning adjacent to sexual wellness and vitality themes.'),
    ('Bold Care', 'men-wellness', 'Man Matters', 'Core men sexual wellness competitor with doctor-backed and celebrity-led ad narratives.'),
    ('The Man Company', 'grooming', 'Man Matters', 'Large male grooming brand competing for similar demographic in performance channels.'),
    ('Mamaearth', 'babycare', 'Little Joys', 'High-share baby/personal care advertiser, close audience match for Little Joys.'),
    ("Moms & Co.", 'babycare', 'Little Joys', 'Pregnancy + baby care line competing in trust/safety messaging.'),
    ('Carmesi', 'femcare', 'Little Joys', 'Women hygiene and intimate-care player relevant for maternal and postpartum journey segments.'),
    ('Kapiva', 'nutrition', 'Little Joys', 'Ayurvedic wellness brand with motherhood and family wellness campaigns.'),
]
