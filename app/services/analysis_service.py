
from app.schemas.analysis import AnalysisRequest
from app.execution.financial_engine import execute_analysis


class FinancialAnalysisService:

    def execute(self, request: AnalysisRequest) -> dict:

        data = request.model_dump(mode="json")

        result = execute_analysis(
            transactions=data["transactions"],
            plan=data["plan"]
        )

        return result
