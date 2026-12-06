
from typing import TypedDict, Literal, NotRequired

from app.schemas.transaction import Transaction
from app.schemas.analysis import AnalysisPlan


class AgentState(TypedDict):

    question: str

    transactions: list[Transaction]

    plan: NotRequired[AnalysisPlan | None]

    status: NotRequired[
        Literal[
            "pending",
            "supported",
            "unsupported",
            "executed",
            "verified",
            "failed",
            "success"
        ]
    ]

    analysis_result: NotRequired[dict | None]

    validation_passed: NotRequired[bool]

    final_answer: NotRequired[str | None]

    error: NotRequired[str | None]
