from app.database import init_db, engine
from sqlmodel import Session
from app.services import seed_competitors, run_daily_ingestion, generate_weekly_brief

init_db()
with Session(engine) as session:
    seed_competitors(session)
    print(run_daily_ingestion(session))
    print(generate_weekly_brief(session))
