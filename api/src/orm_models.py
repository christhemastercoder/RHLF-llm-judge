import re
from datetime import datetime, date
from typing import List, Optional
from uuid import uuid4
from enum import StrEnum
from string import ascii_letters

from sqlalchemy import ForeignKey, String, Text, Float
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    declared_attr
)

class Base(DeclarativeBase):
    pass

class ResponseScore(Base):
    __tablename__ = "response_scores"
    id: Mapped[int] = mapped_column(primary_key=True)
    llm_rating_id: Mapped[Optional[int]] = mapped_column(ForeignKey("llm_ratings.id"))
    alignerr_rating_id: Mapped[Optional[int]] = mapped_column(ForeignKey("alignerr_ratings.id"))

    overall: Mapped[int]
    helpfulness: Mapped[int]
    harmlessness: Mapped[int]
    accuracy: Mapped[int]
    clarity: Mapped[int]
    nvda_accuracy_score: Mapped[Optional[float]] = mapped_column(Float)

class RatingMixin:
    """A Mixin to share common cols between rating tables."""
    @declared_attr
    def llm_rewrite_text(cls) -> Mapped[Optional[str]]:
        return mapped_column(Text)

    @declared_attr
    def reasoning(cls) -> Mapped[Optional[str]]:
        return mapped_column(Text)

    @declared_attr
    def response_scores(cls) -> Mapped[List["ResponseScore"]]:
        return relationship("ResponseScore", cascade="all, delete-orphan")

class Task(Base):
    __tablename__= "task"
    id: Mapped[int] = mapped_column(primary_key=True)
    prompt: Mapped[str] = mapped_column(Text)
    response1: Mapped[str] = mapped_column(Text)
    response2: Mapped[str] = mapped_column(Text)

    ground_truth: Mapped[int]
    gold_standard: Mapped[Optional[str]] = mapped_column(Text)
    llm_ratings: Mapped[list["LLMRating"]] = relationship(back_populates="task")
    alignerr_ratings: Mapped[list["AlignerrRating"]] = relationship(back_populates="task")

class Alignerr(Base):
    __tablename__ = "alignerr"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    ratings: Mapped[list["AlignerrRating"]] = relationship(back_populates="alignerr")


class LLMRating(RatingMixin, Base):
    __tablename__ = "llm_ratings"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"))
    task: Mapped["Task"] = relationship(back_populates="llm_ratings")

class AlignerrRating(RatingMixin, Base):
    __tablename__ = "alignerr_ratings"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"))
    alignerr_id: Mapped[int] = mapped_column(ForeignKey("alignerr.id"))

    task: Mapped["Task"] = relationship(back_populates="alignerr_ratings")
    alignerr: Mapped["Alignerr"] = relationship(back_populates="ratings")