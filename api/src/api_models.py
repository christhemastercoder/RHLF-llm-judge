from pydantic import BaseModel, ConfigDict
from typing import Optional, List

class ResponseScorePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    overall: int
    helpfulness: int
    harmlessness: int
    accuracy: int
    clarity: int
    nvda_accuracy_score: Optional[float] = None

class TaskList(BaseModel):
    """Request body specifying task IDs"""
    task_ids: list[int]

class LLMRatingPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int
    reasoning: Optional[str] = None

    llm_rewrite_text: Optional[str] = None
    response_scores: List[ResponseScorePublic]


class TaskPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    prompt: str
    response1: str
    response2: str
    ground_truth: int
    gold_standard: Optional[str] = None
