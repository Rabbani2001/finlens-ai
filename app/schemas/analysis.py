
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.transaction import Transaction


class AnalysisPlan(BaseModel):

    operation: Literal[
        "sum",
        "count",
        "average",
        "max",
        "min",
        "list",
        "summary"
    ]

    field: Literal[
        "debit",
        "credit",
        "balance"
    ] = "debit"

    keyword: str | None = Field(
        default=None,
        max_length=100
    )

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):

        if (
            self.start_date
            and self.end_date
            and self.start_date > self.end_date
        ):
            raise ValueError(
                "start_date cannot exceed end_date"
            )

        return self


class AnalysisRequest(BaseModel):

    transactions: list[Transaction] = Field(
        min_length=1,
        max_length=100
    )

    plan: AnalysisPlan
