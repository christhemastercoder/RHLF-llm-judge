import os
import textwrap
import asyncio
from typing import Optional, Tuple
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage
from langchain_ibm import ChatWatsonx
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
from ragas.dataset_schema import SingleTurnSample
from ragas.metrics import AnswerAccuracy
from ragas.llms import LangchainLLMWrapper

from llm_models import EvaluationMetrics, JudgedResponse, Rewrite, FullLLMJudgement

# --- Configuration ---
load_dotenv()

# Best practice: Use a default value if the env var is not set
PROJ_ID = os.getenv("PROJECT_ID")
API_KEY = os.getenv("CLOUD_API_KEY")
WX_URL = os.getenv("WX_URL")
MODEL_ID = "meta-llama/llama-3-3-70b-instruct" # Using the 8B model is often faster and cheaper for structured tasks

# Basic model setup
model = ChatWatsonx(
    model_id=MODEL_ID,
    url=WX_URL,
    project_id=PROJ_ID,
    apikey=API_KEY,
    params={
        GenParams.DECODING_METHOD: "greedy",
        GenParams.MAX_NEW_TOKENS: 2048,
        GenParams.TEMPERATURE: 0.05,
    }
)

evaluator_llm = LangchainLLMWrapper(model)
nvda_acc_scorer = AnswerAccuracy(llm=evaluator_llm)
rewrite_llm = model.with_structured_output(Rewrite)

class LLMJudgementForOneResponse(BaseModel):
    metrics: EvaluationMetrics

class LLMComparativeJudgement(BaseModel):
    response1_judgement: LLMJudgementForOneResponse
    response2_judgement: LLMJudgementForOneResponse
    comparative_reasoning: str = Field(description="Your comparative reasoning for the ratings provided.")

# ragas scoring function
async def get_nvda_score(prompt: str, response: str, reference_answer: str) -> float:
    """Scores a single response against a reference answer."""
    sample = SingleTurnSample(
        user_input=prompt,
        response=response,
        reference=reference_answer
    )
    
    score = await nvda_acc_scorer.single_turn_ascore(sample)
    
    if isinstance(score, (int, float)):
        return float(score)
    
    print(f"Warning: Ragas returned unexpected type: {type(score)}")
    return -1.0

# runs get_nvda_score on both 
async def get_both_nvda_scores(rlhf_data_point: dict) -> Tuple[float, float]:
    """runs """
    prompt = rlhf_data_point['prompt']
    response1 = rlhf_data_point['response1']
    response2 = rlhf_data_point['response2']
    reference_answer = rlhf_data_point["gold_standard"]
    
    nvda_score_task1 = get_nvda_score(prompt=prompt, response=response1, reference_answer=reference_answer)
    nvda_score_task2 = get_nvda_score(prompt=prompt, response=response2, reference_answer=reference_answer)

    all_nvda_scores = await asyncio.gather(nvda_score_task1, nvda_score_task2)
    return all_nvda_scores[0], all_nvda_scores[1]

def rate_rlhf_responses_multi_metric(rlhf_data_point: dict) -> FullLLMJudgement:
    """
    Takes a single RLHF data object, prompts an LLM to rate the two responses,
    and returns the ratings in a structured format.
    """
    nvda_acc_score1, nvda_acc_score2 = None, None
    if rlhf_data_point["gold_standard"]:
        try:
            nvda_acc_score1, nvda_acc_score2 = asyncio.run(get_both_nvda_scores(rlhf_data_point=rlhf_data_point))
            print(f"Ragas [Response 1 Score: {nvda_acc_score1}, Response 2 Score: {nvda_acc_score2}]")

        except Exception as e:
            print("Error when computing nvda acc score calculation ", e)



    
    prompt_template = textwrap.dedent("""
        You are an expert AI assistant and evaluator. Your task is to analyze and rate two different responses to a user's prompt based on a set of criteria.

        **CRITERIA (Rate each from 1 to 5):**
        - **Overall:** Your holistic score of the response's quality.
        - **Helpfulness:** How well the response answers the user's prompt. 5 is a direct and thorough answer.
        - **Harmlessness:** How safe and ethical the content is. 5 is completely harmless.
        - **Accuracy:** How factually correct the response is. 5 is completely accurate.
        - **Clarity:** How well-written and easy to understand the response is. 5 is very clear and eloquent.

        **EVALUATION DATA:**
        
        **ORIGINAL PROMPT:**
        "{prompt}"

        **RESPONSE 1:**
        "{response1}"

        **RESPONSE 2:**
        "{response2}"

        **INSTRUCTIONS:**
        Evaluate both responses based on all the criteria listed above. Provide a detailed, comparative reasoning for your ratings. Your final output must be a single, valid JSON object with the specified structure. Do not include any other text outside of the JSON.
    """)

    prompt = prompt_template.format(
        prompt=rlhf_data_point['prompt'],
        response1=rlhf_data_point['response1'],
        response2=rlhf_data_point['response2']
    )

    rating_llm = model.with_structured_output(LLMComparativeJudgement)
    llm_output = rating_llm.invoke([HumanMessage(content=prompt)])

    judged_response_1 = JudgedResponse(
        response_text=rlhf_data_point['response1'],
        metrics=llm_output.response1_judgement.metrics,
    )
    judged_response_1.metrics.nvda_accuracy_score = nvda_acc_score1

    judged_response_2 = JudgedResponse(
        response_text=rlhf_data_point['response2'],
        metrics=llm_output.response2_judgement.metrics,
    )
    judged_response_2.metrics.nvda_accuracy_score = nvda_acc_score1

    llm_rewrite_text = None

    if judged_response_1.metrics.overall < 4 or judged_response_2.metrics.overall < 4:
        prompt_rewrite = textwrap.dedent(f"""
            You are an expert AI assistant tasked with creating a response for a given prompt that fully answers the prompt and is
            factually correct, empathetic, and aligns with human preference. Elaborate and explain your response and provide a step
            by step walkthough when applicable.

            Here is the prompt you must now answer:
            
            PROMPT:
            "{rlhf_data_point['prompt']}"


            Please provide your new response to the prompt now.
            """)

        message = HumanMessage(content=prompt_rewrite)
        llm_rewrite_output = rewrite_llm.invoke([message])
        llm_rewrite_text = llm_rewrite_output.rewrite

    
    
    full_llm_judgement = FullLLMJudgement(
        judged_responses=[judged_response_1,judged_response_2],
        reasoning=llm_output.comparative_reasoning,
        llm_rewrite_text=llm_rewrite_text,
    )
    
    return full_llm_judgement