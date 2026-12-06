
from decimal import Decimal

from app.agents.state import AgentState
from app.agents.nodes import executor_node
from app.schemas.transaction import Transaction
from app.schemas.analysis import AnalysisPlan


def main():

    transactions = [
        Transaction(
            transaction_id="TEST00002",
            transaction_date="2026-11-02",
            description="UPI - GROCERY MART",
            debit="2450.00",
            credit="0.00",
            balance="97550.00",
            source_page=1,
            currency="INR"
        ),
        Transaction(
            transaction_id="TEST00017",
            transaction_date="2026-11-17",
            description="UPI - GROCERY MART",
            debit="1850.00",
            credit="0.00",
            balance="64511.00",
            source_page=1,
            currency="INR"
        ),
        Transaction(
            transaction_id="TEST00005",
            transaction_date="2026-11-05",
            description="ATM CASH WITHDRAWAL",
            debit="5000.00",
            credit="0.00",
            balance="74230.00",
            source_page=1,
            currency="INR"
        )
    ]

    plan = AnalysisPlan(
        operation="sum",
        field="debit",
        keyword="GROCERY",
        start_date=None,
        end_date=None
    )

    state: AgentState = {
        "question": "How much did I spend on groceries?",
        "transactions": transactions,
        "plan": plan,
        "status": "supported",
        "retry_count": 0,
        "validation_passed": False
    }

    updates = executor_node(state)

    print("\nExecutor Node Output:")

    print("Status:", updates["status"])

    result = updates["analysis_result"]

    print("Analysis Result:", result)

    assert updates["status"] == "executed"
    assert result is not None
    assert result["operation"] == "sum"
    assert result["field"] == "debit"

    assert Decimal(result["result"]) == Decimal("4300.00")

    assert result["matched_transactions"] == 2

    evidence_ids = {
        txn["transaction_id"]
        for txn in result["evidence"]
    }

    assert evidence_ids == {
        "TEST00002",
        "TEST00017"
    }

    assert updates["validation_passed"] is False

    print("\nAll executor assertions passed.")


if __name__ == "__main__":
    main()
