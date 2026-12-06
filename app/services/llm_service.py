
import os
import json

from dotenv import load_dotenv
from groq import Groq

from app.prompts.planner_prompt import PLANNER_PROMPT
from app.schemas.question import PlannerResponse


load_dotenv()


class LLMService:

    def __init__(self):

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured"
            )

        self.client = Groq(
            api_key=api_key,
            timeout=30.0,
            max_retries=1
        )

    def generate_plan(
        self,
        question: str,
        statement_start: str | None = None,
        statement_end: str | None = None
    ) -> PlannerResponse:

        user_input = {
            "question": question,
            "statement_start": statement_start,
            "statement_end": statement_end
        }

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": PLANNER_PROMPT
                },
                {
                    "role": "user",
                    "content": json.dumps(user_input)
                }
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "financial_analysis_plan",
                    "strict": False,
                    "schema": (
                        PlannerResponse.model_json_schema()
                    )
                }
            },
            reasoning_effort="low",
            temperature=0.1,
            max_completion_tokens=2048
        )

        choice = response.choices[0]

        if choice.finish_reason != "stop":
            raise ValueError(
                "LLM response was incomplete"
            )

        content = choice.message.content

        if not content:
            raise ValueError(
                "LLM returned an empty response"
            )

        result = PlannerResponse.model_validate_json(
            content
        )

        return result
