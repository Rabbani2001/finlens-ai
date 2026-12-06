
from groq import APIError, RateLimitError

from fastapi import APIRouter, HTTPException

from langgraph.errors import GraphRecursionError

from app.schemas.question import QuestionRequest
from app.agents.graph import financial_agent
from app.agents.state import AgentState


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["AI Financial Assistant"]
)


@router.post("/ask")
def ask_question(request: QuestionRequest):

    if any(
        not txn.transaction_id.startswith("TEST")
        for txn in request.transactions
    ):
        raise HTTPException(
            status_code=400,
            detail="Only synthetic data is supported"
        )

    currencies = {
        txn.currency
        for txn in request.transactions
    }

    if len(currencies) != 1:
        raise HTTPException(
            status_code=400,
            detail="Mixed currencies are not supported"
        )

    initial_state: AgentState = {
        "question": request.question,
        "transactions": request.transactions,
        "status": "pending",
        "plan": None,
        "analysis_result": None,
        "validation_passed": False,
        "final_answer": None,
        "error": None
    }

    try:

        final_state = financial_agent.invoke(
            initial_state,
            config={"recursion_limit": 20}
        )

        status = final_state.get("status")

        if status == "unsupported":

            return {
                "status": "unsupported",
                "question": request.question,
                "reason": final_state.get("final_answer"),
                "verified": False
            }

        if status == "failed":

            raise HTTPException(
                status_code=502,
                detail={
                    "status": "failed",
                    "message": final_state.get("final_answer"),
                    "verified": False
                }
            )

        if (
            status != "success"
            or final_state.get("validation_passed") is not True
        ):

            raise HTTPException(
                status_code=502,
                detail="Financial result verification failed"
            )

        plan = final_state.get("plan")
        analysis = final_state.get("analysis_result")
        answer = final_state.get("final_answer")

        if plan is None or analysis is None or not answer:

            raise HTTPException(
                status_code=502,
                detail="Incomplete agent response"
            )

        return {
            "status": "success",
            "question": request.question,
            "answer": answer,
            "verified": True,
            "currency": request.transactions[0].currency,
            "execution_environment": "local-python",
            "orchestration": "langgraph",
            "plan": plan.model_dump(mode="json"),
            "analysis": analysis
        }

    except RateLimitError:

        raise HTTPException(
            status_code=429,
            detail="Groq API rate limit or quota exceeded"
        )

    except APIError:

        raise HTTPException(
            status_code=502,
            detail="Groq LLM service failed"
        )

    except GraphRecursionError:

        raise HTTPException(
            status_code=502,
            detail="Agent execution limit exceeded"
        )

    except ValueError:

        raise HTTPException(
            status_code=502,
            detail="Invalid agent response"
        )
