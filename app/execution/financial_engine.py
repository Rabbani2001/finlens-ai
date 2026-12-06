
from decimal import Decimal


def filter_transactions(transactions, plan):

    filtered = []

    keyword = plan.get("keyword")
    start_date = plan.get("start_date")
    end_date = plan.get("end_date")

    for txn in transactions:

        if keyword:

            if keyword.casefold() not in (
                txn["description"].casefold()
            ):
                continue

        if start_date:

            if txn["transaction_date"] < start_date:
                continue

        if end_date:

            if txn["transaction_date"] > end_date:
                continue

        filtered.append(txn)

    return filtered


def execute_analysis(transactions, plan):

    filtered = filter_transactions(
        transactions,
        plan
    )

    operation = plan["operation"]
    field = plan.get("field", "debit")

    if operation == "summary":

        total_debits = sum(
            (Decimal(t["debit"]) for t in filtered),
            Decimal("0.00")
        )

        total_credits = sum(
            (Decimal(t["credit"]) for t in filtered),
            Decimal("0.00")
        )

        return {
            "operation": "summary",
            "transaction_count": len(filtered),
            "total_debits": str(total_debits),
            "total_credits": str(total_credits),
            "net_cash_flow": str(
                total_credits - total_debits
            )
        }

    if operation == "list":

        return {
            "operation": "list",
            "transaction_count": len(filtered),
            "transactions": filtered
        }

    matched = []

    for txn in filtered:

        if txn.get(field) is None:
            continue

        amount = Decimal(txn[field])

        if field in ("debit", "credit"):
            if amount <= 0:
                continue

        matched.append(txn)

    values = [
        Decimal(txn[field])
        for txn in matched
    ]

    if operation == "count":

        result = len(matched)

    elif operation == "sum":

        result = sum(
            values,
            Decimal("0.00")
        )

    elif operation == "average":

        result = (
            round(sum(values) / len(values), 2)
            if values else None
        )

    elif operation == "max":

        result = max(values) if values else None

    elif operation == "min":

        result = min(values) if values else None

    else:

        raise ValueError("Unsupported operation")

    if operation in ("max", "min") and result is not None:

        matched = [
            txn for txn in matched
            if Decimal(txn[field]) == result
        ]

    return {
        "operation": operation,
        "field": field,
        "result": (
            str(result)
            if isinstance(result, Decimal)
            else result
        ),
        "matched_transactions": len(matched),
        "evidence": matched
    }
