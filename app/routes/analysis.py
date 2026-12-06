
from fastapi import APIRouter, HTTPException

from app.schemas.transaction import Transaction
from app.schemas.analysis import AnalysisPlan, AnalysisRequest

from app.services.analysis_service import FinancialAnalysisService
from app.services.verification_service import VerificationService


router = APIRouter(
    prefix="/api/v1/analysis",
    tags=["Financial Analysis"]
)

analysis_service = FinancialAnalysisService()
verification_service = VerificationService()


def run_analysis(request: AnalysisRequest):

    if any(
        not txn.transaction_id.startswith("TEST")
        for txn in request.transactions
    ):
        raise HTTPException(
            status_code=400,
            detail="Only synthetic test data is supported"
        )

    if len({t.currency for t in request.transactions}) != 1:

        raise HTTPException(
            status_code=400,
            detail="Mixed currencies are not supported"
        )

    try:

        result = analysis_service.execute(request)

        verification = verification_service.verify(
            transactions=request.transactions,
            plan=request.plan,
            actual_result=result
        )

        if not verification["is_valid"]:

            raise HTTPException(
                status_code=502,
                detail="Financial result verification failed"
            )

        return {
            "status": "success",
            "verified": True,
            "execution_environment": "local-python",
            "plan": request.plan.model_dump(mode="json"),
            "analysis": result
        }

    except (ValueError, ArithmeticError):

        raise HTTPException(
            status_code=502,
            detail="Financial analysis failed"
        )


@router.post("/summary")
def generate_summary(transactions: list[Transaction]):

    if not transactions:

        raise HTTPException(
            status_code=400,
            detail="No transactions provided"
        )

    if len(transactions) > 100:

        raise HTTPException(
            status_code=400,
            detail="Maximum 100 transactions for demo"
        )

    request = AnalysisRequest(
        transactions=transactions,
        plan=AnalysisPlan(operation="summary")
    )

    return run_analysis(request)


@router.post("/execute")
def execute_analysis(request: AnalysisRequest):

    return run_analysis(request)
