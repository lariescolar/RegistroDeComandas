"""Configuração do banco de dados (SQLAlchemy + MySQL)."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from modelos import Base

# Carrega o .env ANTES de ler as variáveis de ambiente abaixo.
load_dotenv()

URL_BANCO = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "lanchonete"),
)

engine = create_engine(URL_BANCO)


def criar_tabelas() -> None:
    """Cria as tabelas que ainda não existem no banco."""
    Base.metadata.create_all(engine)


def criar_sessao() -> Session:
    """Cria uma nova sessão associada ao banco configurado."""
    return Session(engine)