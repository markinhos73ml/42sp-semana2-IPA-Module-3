from sqlalchemy import create_engine
from models import Base
import os
from dotenv import load_dotenv

load_dotenv()

# URL do banco de dados
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:pwdNingi123@localhost:5432/ningipoints",
)


def build_tables() -> None:
    """
    Cria as tabelas 'accounts' e 'operations' no banco de dados
    se elas não existirem.
    """
    engine = create_engine(DATABASE_URL, echo=True)
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas com sucesso!")


if __name__ == "__main__":
    build_tables()
