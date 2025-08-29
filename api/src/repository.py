import os

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
import pandas as pd
from numpy import isnan

from hashlib import sha1
from io import BytesIO
from enum import Enum

from orm_models import (
    Base,
    Task,
    Alignerr,
    AlignerrRating,
    LLMRating
)

class NoTaskFoundException(Exception):
    pass

def get_engine():
    POSTGRES_DB_URI = os.environ["POSTGRES_DB_URI"]

    ENGINE = create_engine(POSTGRES_DB_URI, echo=False)

    return ENGINE

def get_session():
    ENGINE = get_engine()
    with Session(ENGINE) as session:
        yield session

def get_task_from_db(session: Session, task_ids: list[int]):
    results = session.scalars(select(Task).where(Task.id.in_(task_ids))).all()
    if not results:
        raise NoTaskFoundException("No tasks with matching task_ids found")
    return results




# TODO: Fix the way this handles overwrite. May also want to split up creating tables from creating and populating instances/rows
def create_db_tables(overwrite=False):
    from orm_models import Base
    from seed_data import seed_data
    ENGINE = get_engine()
    if not overwrite:
        # leave existing tables and create non-existing tables
        Base.metadata.create_all(ENGINE)
        return

    Base.metadata.drop_all(ENGINE, checkfirst=True)
    Base.metadata.create_all(ENGINE)

    print("Overwrite is true, creating brand new tables")
    seed_data()
