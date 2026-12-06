
from copy import deepcopy

from app.agents.state import AgentState
from app.agents.nodes import response_node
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
        )
    ]

    state: AgentState = {
        "question": "How much did I spend on groceries?",
        "transactions": transactions,
        "plan": AnalysisPlan(
            operation="sum",
            field="debit",
            keyword="GROCERY"
        ),
        "status": "verified",
        "validation_passed": True,
        "analysis_result": {
            "operation": "sum",
            "field": "debit",
            "result": "4300.00",
            "matched_transactions": 2,
            "evidence": [
                txn.model_dump(mode="json")
                for txn in transactions
            ]
        }
    }

    # TEST 1: Verified financial result

    print("\nTEST 1: Verified result")

    updates = response_node(state)

    assert updates["status"] == "success"
    assert "₹4,300.00" in updates["final_answer"]
    assert "2 matching transactions" in updates["final_answer"]

    print(updates["final_answer"])
    print("PASSED")


    # TEST 2: Unsupported question

    print("\nTEST 2: Unsupported question")

    unsupported_state: AgentState = {
        "question": "Predict my spending next year",
        "transactions": transactions,
        "status": "unsupported",
        "final_answer": "Future predictions are not supported."
    }

    updates = response_node(unsupported_state)

    assert updates["status"] == "unsupported"

    print(updates["final_answer"])
    print("PASSED")


    # TEST 3: Failed verification

    print("\nTEST 3: Failed verification")

    invalid_state = deepcopy(state)

    invalid_state["status"] = "failed"
    invalid_state["validation_passed"] = False

    updates = response_node(invalid_state)

    assert updates["status"] == "failed"
    assert "₹4,300.00" not in updates["final_answer"]

    print(updates["final_answer"])
    print("PASSED")


    # TEST 4: Execution completed but not verified

    print("\nTEST 4: Unverified result")

    invalid_state = deepcopy(state)

    invalid_state["status"] = "executed"
    invalid_state["validation_passed"] = False

    updates = response_node(invalid_state)

    assert updates["status"] == "failed"
    assert "₹4,300.00" not in updates["final_answer"]

    print(updates["final_answer"])
    print("PASSED")


    # TEST 5: No matching transactions

    print("\nTEST 5: No matching transactions")

    empty_state = deepcopy(state)

    empty_state["plan"] = AnalysisPlan(
        operation="sum",
        field="debit",
        keyword="AIRLINE"
    )

    empty_state["analysis_result"] = {
        "operation": "sum",
        "field": "debit",
        "result": "0.00",
        "matched_transactions": 0,
        "evidence": []
    }

    updates = response_node(empty_state)

    assert updates["status"] == "success"
    assert "No matching" in updates["final_answer"]

    print(updates["final_answer"])
    print("PASSED")

    print("\nAll response assertions passed.")


if __name__ == "__main__":
    main()
