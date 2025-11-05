from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import os
from dotenv import load_dotenv
from typing import Generator

load_dotenv()

# URL de conexão
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:pwdNingi123@localhost:5432/ningipoints",
)

# Criação do engine — SQLAlchemy 2.0
engine = create_engine(DATABASE_URL, echo=True, future=True)

# Criação da SessionLocal (fábrica de sessões)
SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, class_=Session
)


def get_db() -> Generator[Session, None, None]:
    """Dependency que gera e fecha uma sessão de banco."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
