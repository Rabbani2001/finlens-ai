from app.schemas.analysis import AnalysisRequest
from app.services.analysis_service import FinancialAnalysisService
from app.agents.state import AgentState
from app.services.llm_service import LLMService
from app.services.response_service import ResponseService
from app.services.verification_service import VerificationService


def planner_node(state: AgentState) -> dict:

    print("[PLANNER] Generating analysis plan...")

    question = state["question"]
    transactions = state["transactions"]

    if not transactions:
        return {
            "status": "failed",
            "plan": None,
            "error": "No transactions available"
        }

    statement_start = min(
        t.transaction_date
        for t in transactions
    ).isoformat()

    statement_end = max(
        t.transaction_date
        for t in transactions
    ).isoformat()

    llm_service = LLMService()

    planner_response = llm_service.generate_plan(
        question=question,
        statement_start=statement_start,
        statement_end=statement_end
    )

    if planner_response.status == "unsupported":

        print("[PLANNER] Unsupported question")

        return {
            "status": "unsupported",
            "plan": None,
            "final_answer": (
                planner_response.reason
                or "This question is not supported."
            ),
            "error": None
        }

    print("[PLANNER] Analysis plan generated")

    return {
        "status": "supported",
        "plan": planner_response.plan,
        "validation_passed": False,
        "analysis_result": None,
        "final_answer": None,
        "error": None
    }



def executor_node(state: AgentState) -> dict:

    print("[EXECUTOR] Starting financial analysis...")

    plan = state.get("plan")
    transactions = state["transactions"]

    if plan is None or not transactions:

        return {
            "status": "failed",
            "analysis_result": None,
            "validation_passed": False,
            "error": "Analysis plan or transactions missing"
        }

    analysis_request = AnalysisRequest(
        transactions=transactions,
        plan=plan
    )

    analysis_service = FinancialAnalysisService()

    try:

        result = analysis_service.execute(
            analysis_request
        )

    except (ValueError, ArithmeticError):

        return {
            "status": "failed",
            "analysis_result": None,
            "validation_passed": False,
            "error": "Financial analysis failed"
        }

    if not isinstance(result, dict):

        return {
            "status": "failed",
            "analysis_result": None,
            "validation_passed": False,
            "error": "Invalid financial result"
        }

    print("[EXECUTOR] Financial analysis completed")

    return {
        "status": "executed",
        "analysis_result": result,
        "validation_passed": False,
        "error": None
    }


def verification_node(state: AgentState) -> dict:

    print("[VERIFIER] Verifying financial result...")

    plan = state.get("plan")
    transactions = state["transactions"]
    analysis_result = state.get("analysis_result")

    if plan is None or analysis_result is None:

        return {
            "status": "failed",
            "validation_passed": False,
            "error": "Analysis plan or result is missing"
        }

    verification_service = VerificationService()

    verification = verification_service.verify(
        transactions=transactions,
        plan=plan,
        actual_result=analysis_result
    )

    if not verification["is_valid"]:

        print("[VERIFIER] Verification failed")

        return {
            "status": "failed",
            "validation_passed": False,
            "error": "; ".join(
                verification["errors"]
            )
        }

    print("[VERIFIER] Verification successful")

    return {
        "status": "verified",
        "validation_passed": True,
        "error": None
    }


def response_node(state: AgentState) -> dict:

    print("[RESPONDER] Generating final response...")

    status = state.get("status")

    # CASE 1: Unsupported question

    if status == "unsupported":

        return {
            "status": "unsupported",
            "final_answer": (
                state.get("final_answer")
                or "This question is not supported."
            )
        }

    # CASE 2: Failed execution or verification

    if status == "failed":

        return {
            "status": "failed",
            "final_answer": (
                "Unable to produce a verified "
                "financial answer."
            )
        }

    # CASE 3: Unverified result

    if (
        status != "verified"
        or state.get("validation_passed") is not True
    ):

        return {
            "status": "failed",
            "final_answer": (
                "The financial result could not "
                "be verified."
            ),
            "error": "Result verification required"
        }

    plan = state.get("plan")
    result = state.get("analysis_result")
    transactions = state["transactions"]

    # CASE 4: Missing required data

    if plan is None or result is None or not transactions:

        return {
            "status": "failed",
            "final_answer": (
                "Unable to generate the financial answer."
            ),
            "error": "Missing response data"
        }

    currencies = {
        txn.currency for txn in transactions
    }

    if len(currencies) != 1:

        return {
            "status": "failed",
            "final_answer": (
                "Mixed currencies are not supported."
            ),
            "error": "Currency mismatch"
        }

    currency = transactions[0].currency

    # CASE 5: Verified financial result

    response_service = ResponseService()

    final_answer = response_service.generate_response(
        plan=plan,
        result=result,
        currency=currency
    )

    print("[RESPONDER] Final response generated")

    return {
        "status": "success",
        "final_answer": final_answer,
        "error": None
    }

