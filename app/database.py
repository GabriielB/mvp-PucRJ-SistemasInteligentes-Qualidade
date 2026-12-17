from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

PASTA_BANCO = Path(__file__).resolve().parent.parent / "database"
PASTA_BANCO.mkdir(exist_ok=True)

engine = create_engine(
    f"sqlite:///{PASTA_BANCO / 'pacientes.db'}",
    connect_args={"check_same_thread": False},
)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()
