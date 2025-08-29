from repository import (
    get_task_from_db,
    NoTaskFoundException
)

from orm_models import (
    Task,
    LLMRating,
    ResponseScore
)
from llm_judge import rate_rlhf_responses_multi_metric
from api_models import TaskPublic

from sqlalchemy.orm import Session
from fastapi.exceptions import HTTPException


def llm_judge_and_save_tasks(task_ids: list[int], session: Session) -> list[LLMRating]:
    """
    fetches tasks according to task_ids, uses judge llm to rate them, saves back to db
    """
    tasks_to_judge = get_task_from_db(session=session, task_ids=task_ids)

    new_ratings = []
    for task in tasks_to_judge:
        task_data_dict = {
            "prompt": task.prompt,
            "response1": task.response1,
            "response2": task.response2,
            "gold_standard": task.gold_standard
        }

        llm_result = rate_rlhf_responses_multi_metric(task_data_dict)

        metrics1 = llm_result.judged_responses[0].metrics
        metrics2 = llm_result.judged_responses[1].metrics

        # create child ResponseScore objects
        response_score1 = ResponseScore(
            overall=metrics1.overall,
            helpfulness=metrics1.helpfulness,
            harmlessness=metrics1.harmlessness,
            accuracy=metrics1.accuracy,
            clarity=metrics1.clarity,
            nvda_accuracy_score=metrics1.nvda_accuracy_score
        )
        response_score2 = ResponseScore(
            overall=metrics2.overall,
            helpfulness=metrics2.helpfulness,
            harmlessness=metrics2.harmlessness,
            accuracy=metrics2.accuracy,
            clarity=metrics2.clarity,
            nvda_accuracy_score=metrics2.nvda_accuracy_score
        )

        # Create the parent LLMRating object and attach the scores
        new_rating = LLMRating(
            task_id=task.id,
            reasoning=llm_result.reasoning,
            llm_rewrite_text=llm_result.llm_rewrite_text,
            # SQLAlchemy handles linking these through the relationship
            response_scores=[response_score1, response_score2] 
        )


        new_ratings.append(new_rating)
    
    session.add_all(new_ratings)
    session.commit()

    # refresh obj to get DB assigned IDs
    for rating in new_ratings:
        session.refresh(rating)
    
    return new_ratings


def hello():
    return "Hello World"

def get_tasks_and_serialize(
        task_ids: list[int], session: Session
) -> list[TaskPublic]:
    try:
        tasks = get_task_from_db(task_ids=task_ids, session=session)
    except NoTaskFoundException:
        raise HTTPException(
            status_code=404, detail=f"Tasks with ids {task_ids} not found"
        )
    
    return [TaskPublic.model_validate(task) for task in tasks]

