from typing import Annotated
from fastapi import APIRouter, Depends, Body, UploadFile, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from repository import get_session
from service import (
    get_tasks_and_serialize,
    hello,
    llm_judge_and_save_tasks
)
from api_models import TaskPublic, LLMRatingPublic, TaskList

SessionDep = Annotated[Session, Depends(get_session)]


router = APIRouter()

@router.get("/")
def root():
    return RedirectResponse("/docs")


@router.get("/healthcheck", status_code=200)
def healthcheck():
    return {"status": "ok"}


@router.post("/hello")
def hello_world():
    return {"message": hello()}


@router.get("/get_tasks")
def get_tasks(session: SessionDep, ids: list[int] = Query(...)) -> list[TaskPublic]:
    tasks = get_tasks_and_serialize(task_ids=ids, session=session)
    return tasks

@router.post("/llm_judge", response_model=list[LLMRatingPublic])
def run_llm_judge(request: TaskList, session: SessionDep):
    """
    accepts list of task ids, gets llm ratings for them, saves llm rating, returns llm ratings
    """
    newly_created_ratings = llm_judge_and_save_tasks(
        task_ids=request.task_ids,
        session=session
    )
    return newly_created_ratings