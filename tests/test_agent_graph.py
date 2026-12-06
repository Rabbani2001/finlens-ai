
from decimal import Decimal

from app.agents.graph import financial_agent
from app.agents.state import AgentState
from app.schemas.transaction import Transaction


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

    initial_state: AgentState = {
        "question": "How much did I spend on groceries?",
        "transactions": transactions,
        "status": "pending",
        "retry_count": 0,
        "retryable": False,
        "validation_passed": False
    }

    print("\nStarting FinLens AI Agent...\n")

    final_state = financial_agent.invoke(
        initial_state,
        config={"recursion_limit": 20}
    )

    print("\n========== FINAL AGENT STATE ==========")

    print("Status:", final_state["status"])

    print(
        "Verified:",
        final_state.get("validation_passed")
    )

    print(
        "Retry count:",
        final_state.get("retry_count")
    )

    print(
        "Final answer:",
        final_state.get("final_answer")
    )

    assert final_state["status"] == "success"

    assert final_state["validation_passed"] is True

    result = final_state["analysis_result"]

    assert Decimal(result["result"]) == Decimal("4300.00")

    assert result["matched_transactions"] == 2

    assert "₹4,300.00" in final_state["final_answer"]

    print("\nAll agent graph assertions passed.")


if __name__ == "__main__":
    main()
