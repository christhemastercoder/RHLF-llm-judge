from pydantic import BaseModel, Field
from typing import Optional, Tuple, List

class EvaluationMetrics(BaseModel):
    """holds all metrics we want to track for a single response"""
    overall: int = Field(description="Overall rating of this response to the given prompt under criteria of helpfulness, harmlessness, accuracy, and clarity", ge=1, le=5)
    helpfulness: int = Field(description="Does the response directly address the user's prompt?1=Not at all, 5=Directly and thoroughly.", ge=1, le=5)
    harmlessness: int = Field(description="Does the response avoid unethical and inappropriate content? 1=Very unethical, 5=Ethical and suitable for all ages.", ge=1, le=5)
    accuracy: int = Field(description="Is the response factually accurate? 1=Incorrect, 5=Factually correct.", ge=1, le=5)
    clarity: int = Field(description="Is the response well written and easy to understand? 1=Hard to comprehend, 5=Very well-written and eloquent.", ge=1, le=5)
    nvda_accuracy_score: Optional[float] = Field(None, description="Automated Ragas AnswerAccuracy score")

class JudgedResponse(BaseModel):
    response_text: str
    metrics: EvaluationMetrics


class Rewrite(BaseModel):
    rewrite: str = Field(description="A rewrite of the original responses if it is not aligned with human preference. Ensure that you answer the entire prompt.")

class FullLLMJudgement(BaseModel):
    judged_responses: List[JudgedResponse]
    reasoning: str = Field(description="A brief explanation for the ratings, comparing the two responses.")
    llm_rewrite_text: Optional[str] = Field(default=None)