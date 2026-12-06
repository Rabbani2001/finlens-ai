
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.transaction import Transaction
from app.schemas.analysis import AnalysisPlan


class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=500
    )

    transactions: list[Transaction] = Field(
        min_length=1,
        max_length=100
    )


class PlannerResponse(BaseModel):

    status: Literal[
        "supported",
        "unsupported"
    ]

    plan: AnalysisPlan | None

    reason: str | None

    @model_validator(mode="after")
    def validate_response(self):

        if self.status == "supported" and self.plan is None:
            raise ValueError(
                "Supported questions require a plan"
            )

        if self.status == "unsupported" and self.plan is not None:
            raise ValueError(
                "Unsupported questions cannot contain a plan"
            )

        return self
