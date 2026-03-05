from sqlmodel import Session, SQLModel, create_engine

DB_URL = 'sqlite:///data/mosaic_ci.db'
engine = create_engine(DB_URL, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
