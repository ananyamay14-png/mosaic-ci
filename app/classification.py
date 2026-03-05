from __future__ import annotations

import json
from typing import Any


def classify_ad_type(ad_payload: dict[str, Any]) -> str:
    text = json.dumps(ad_payload).lower()
    if 'video' in text:
        return 'video'
    if 'carousel' in text or 'multi_image' in text:
        return 'carousel'
    return 'static'


def classify_theme(ad_text: str) -> str:
    t = (ad_text or '').lower()
    rules = {
        'ugc/testimonial': ['review', 'real story', 'my journey', 'testimonial', 'before and after'],
        'doctor/expert authority': ['doctor', 'dermatologist', 'clinically', 'expert recommended'],
        'offer/discount': ['off', 'discount', 'sale', 'buy 1', 'limited time'],
        'problem-solution': ['hair fall', 'acne', 'period pain', 'pcos', 'stamina', 'intimate'],
        'community/storytelling': ['moms like you', 'community', 'stories', 'share your'],
    }
    for theme, keywords in rules.items():
        if any(k in t for k in keywords):
            return theme
    return 'other'


def classify_creative_format(ad_payload: dict[str, Any], ad_text: str) -> str:
    t = (ad_text or '').lower()
    raw = json.dumps(ad_payload).lower()
    if any(k in t for k in ['ugc', 'my story', 'i tried', 'testimonial']) or 'creator' in raw:
        return 'UGC-style testimonial'
    if any(k in t for k in ['doctor', 'dermatologist', 'clinical']):
        return 'doctor-backed authority'
    if any(k in t for k in ['offer', 'discount', '% off']):
        return 'promotion-first'
    if 'animation' in raw:
        return 'animated explainer'
    return 'brand-forward product shot'
