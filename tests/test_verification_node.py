
from copy import deepcopy

from app.agents.state import AgentState
from app.agents.nodes import verification_node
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
        keyword="GROCERY"
    )

    correct_result = {
        "operation": "sum",
        "field": "debit",
        "result": "4300.00",
        "matched_transactions": 2,
        "evidence": [
            transactions[0].model_dump(mode="json"),
            transactions[1].model_dump(mode="json")
        ]
    }

    state: AgentState = {
        "question": "How much did I spend on groceries?",
        "transactions": transactions,
        "plan": plan,
        "status": "executed",
        "analysis_result": correct_result,
        "validation_passed": False,
        "retry_count": 0
    }

    # TEST 1: Correct result

    print("\nTEST 1: Correct result")

    updates = verification_node(state)

    assert updates["status"] == "verified"
    assert updates["validation_passed"] is True

    print("PASSED")


    # TEST 2: Incorrect financial amount

    print("\nTEST 2: Incorrect amount")

    invalid_state = deepcopy(state)

    invalid_state["analysis_result"]["result"] = "4500.00"

    updates = verification_node(invalid_state)

    assert updates["status"] == "failed"
    assert updates["validation_passed"] is False

    print("Error:", updates["error"])
    print("PASSED")


    # TEST 3: Incorrect transaction count

    print("\nTEST 3: Incorrect transaction count")

    invalid_state = deepcopy(state)

    invalid_state["analysis_result"]["matched_transactions"] = 3

    updates = verification_node(invalid_state)

    assert updates["status"] == "failed"
    assert updates["validation_passed"] is False

    print("Error:", updates["error"])
    print("PASSED")


    # TEST 4: Incorrect transaction evidence

    print("\nTEST 4: Incorrect evidence")

    invalid_state = deepcopy(state)

    invalid_state["analysis_result"]["evidence"][1] = (
        transactions[2].model_dump(mode="json")
    )

    updates = verification_node(invalid_state)

    assert updates["status"] == "failed"
    assert updates["validation_passed"] is False

    print("Error:", updates["error"])
    print("PASSED")


    # TEST 5: Missing analysis result

    print("\nTEST 5: Missing result")

    invalid_state = deepcopy(state)

    invalid_state["analysis_result"] = None

    updates = verification_node(invalid_state)

    assert updates["status"] == "failed"
    assert updates["validation_passed"] is False

    print("Error:", updates["error"])
    print("PASSED")

    print("\nAll verification assertions passed.")


if __name__ == "__main__":
    main()
