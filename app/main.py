from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from .config import SCHEDULE_CRON
from .database import get_session, init_db
from .models import Ad, Competitor
from .services import (
    detect_gaps,
    generate_weekly_brief,
    longest_running_ads,
    run_daily_ingestion,
    search_competitors,
    seed_competitors,
)

scheduler = BackgroundScheduler()


def scheduled_job():
    with next(get_session()) as session:
        run_daily_ingestion(session)
        if datetime.utcnow().weekday() == 0:
            generate_weekly_brief(session)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with next(get_session()) as session:
        seed_competitors(session)

    minute, hour, *_ = SCHEDULE_CRON.split()
    scheduler.add_job(scheduled_job, CronTrigger(minute=minute, hour=hour), id='daily_meta_ingestion', replace_existing=True)
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title='Mosaic Competitive Intelligence', lifespan=lifespan)
app.mount('/static', StaticFiles(directory='app/static'), name='static')
templates = Jinja2Templates(directory='app/templates')


@app.get('/', response_class=HTMLResponse)
def dashboard(request: Request, session: Session = Depends(get_session)):
    competitors = session.exec(select(Competitor).where(Competitor.active == True)).all()
    return templates.TemplateResponse('dashboard.html', {'request': request, 'competitors': competitors})


@app.get('/api/ads')
def ads(
    brand: str | None = None,
    ad_format: str | None = Query(default=None, alias='format'),
    theme: str | None = None,
    recency_days: int = 30,
    session: Session = Depends(get_session),
):
    q = select(Ad)
    if brand:
        q = q.where(Ad.competitor_name == brand)
    if ad_format:
        q = q.where(Ad.ad_type == ad_format)
    if theme:
        q = q.where(Ad.message_theme == theme)

    ads_data = session.exec(q).all()
    now = datetime.utcnow().date()
    ads_data = [a for a in ads_data if a.ad_delivery_start and (now - a.ad_delivery_start).days <= recency_days]
    return {'count': len(ads_data), 'items': [a.model_dump() for a in ads_data]}


@app.get('/api/competitors/search')
def competitor_search(q: str, session: Session = Depends(get_session)):
    return {'items': [c.model_dump() for c in search_competitors(session, q)]}


@app.post('/api/competitors')
def add_competitor(payload: dict, session: Session = Depends(get_session)):
    name = payload.get('name', '').strip()
    if not name:
        raise HTTPException(400, 'name is required')
    existing = session.exec(select(Competitor).where(Competitor.name == name)).first()
    if existing:
        raise HTTPException(409, 'competitor already exists')

    competitor = Competitor(
        name=name,
        category=payload.get('category', 'unknown'),
        target_brand=payload.get('target_brand', 'unmapped'),
        rationale=payload.get('rationale', 'Added via live dashboard search.'),
        active=True,
    )
    session.add(competitor)
    session.commit()
    session.refresh(competitor)
    return competitor


@app.post('/api/run-ingestion')
def run_ingestion(session: Session = Depends(get_session)):
    counts = run_daily_ingestion(session)
    return {'status': 'ok', 'upserts': counts}


@app.get('/api/insights')
def insights(session: Session = Depends(get_session)):
    return {
        'longest_running': [a.model_dump() for a in longest_running_ads(session, top_n=10)],
        'gaps': detect_gaps(session),
    }


@app.get('/health')
def health():
    return JSONResponse({'ok': True})
