
from app.agents.state import AgentState
from app.agents.nodes import planner_node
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
        )
    ]

    state: AgentState = {
        "question": "How much did I spend on groceries?",
        "transactions": transactions,
        "status": "pending"
    }

    updates = planner_node(state)

    print("\nPlanner Node Output:")

    print("Status:", updates["status"])

    plan = updates.get("plan")

    if plan is not None:
        print(plan.model_dump_json(indent=4))

    assert updates["status"] == "supported"
    assert plan is not None
    assert plan.operation == "sum"
    assert plan.field == "debit"
    assert plan.keyword is not None
    assert plan.keyword.casefold() == "grocery"
    assert plan.start_date is None
    assert plan.end_date is None

    print("\nAll planner assertions passed.")


if __name__ == "__main__":
    main()
