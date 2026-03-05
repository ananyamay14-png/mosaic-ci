from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Competitor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    category: str = Field(index=True)
    target_brand: str = Field(index=True)
    rationale: str
    active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Ad(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ad_archive_id: str = Field(index=True, unique=True)
    competitor_name: str = Field(index=True)
    page_name: str = Field(index=True)
    ad_type: str = Field(index=True)
    creative_format: str = Field(index=True)
    message_theme: str = Field(index=True)
    ad_text: str
    ad_delivery_start: Optional[date] = Field(default=None, index=True)
    ad_delivery_stop: Optional[date] = Field(default=None, index=True)
    is_active: bool = Field(default=False, index=True)
    spend_lower: Optional[float] = None
    spend_upper: Optional[float] = None
    impressions_lower: Optional[int] = None
    impressions_upper: Optional[int] = None
    publisher_platforms: str = Field(default='[]')
    raw_json: str
    last_seen_at: datetime = Field(default_factory=datetime.utcnow, index=True)


class InsightSnapshot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    generated_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    time_window_days: int = 90
    summary_markdown: str


class WeeklyBrief(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    week_start: date = Field(index=True)
    week_end: date = Field(index=True)
    brief_markdown: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
