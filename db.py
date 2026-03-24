from typing import Annotated
from sqlmodel import Session, SQLModel, create_engine
from fastapi import Depends, FastAPI



sqlite_name = "db.sqlite3"
sqlite_url = f"sqlite:///{sqlite_name}"

engine = create_engine(sqlite_url)

def get_session():
    with Session(engine) as session:
        yield session

def create_db_and_tables(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield

SessionDep = Annotated[Session, Depends(get_session)]