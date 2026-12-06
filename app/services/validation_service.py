from decimal import Decimal

from app.schemas.transaction import Transaction


def validate_transactions(transactions: list[Transaction]) -> dict:

    errors = []
    checked = 0

    for index, transaction in enumerate(transactions):
        if transaction.debit > 0 and transaction.credit > 0:
            errors.append({
                "transaction_id": transaction.transaction_id,
                "error": "Both debit and credit are positive"
            })

        if index == 0:
            continue

        previous = transactions[index - 1]

        if previous.balance is None:
            continue

        if transaction.balance is None:
            continue

        checked += 1

        expected_balance = (previous.balance + transaction.credit - transaction.debit)

        difference = abs(expected_balance - transaction.balance)

        if difference > Decimal("0.01"):

            errors.append({
                "transaction_id": transaction.transaction_id,
                "expected_balance": str(expected_balance),
                "actual_balance": str(transaction.balance),
                "difference": str(difference)
            })

    return {
        "is_valid": len(errors) == 0 and checked > 0,
        "total_transactions": len(transactions),
        "balance_checks": checked,
        "total_errors": len(errors),
        "errors": errors
    }

def validate_statement(
    transactions: list[Transaction],
    opening_balance: Decimal,
    closing_balance: Decimal,
    declared_debits: Decimal,
    declared_credits: Decimal,
    declared_count: int
) -> dict:

    validation = validate_transactions(transactions)

    errors = list(validation["errors"])

    total_debits = sum(
        (txn.debit for txn in transactions),
        Decimal("0.00")
    )

    total_credits = sum(
        (txn.credit for txn in transactions),
        Decimal("0.00")
    )

    expected_closing = (
        opening_balance
        + total_credits
        - total_debits
    )

    if total_debits != declared_debits:
        errors.append("Total debit mismatch")

    if total_credits != declared_credits:
        errors.append("Total credit mismatch")

    if expected_closing != closing_balance:
        errors.append("Closing balance mismatch")

    if len(transactions) != declared_count:
        errors.append("Transaction count mismatch")

    if transactions:

        first = transactions[0]

        expected_first_balance = (
            opening_balance
            + first.credit
            - first.debit
        )

        if first.balance != expected_first_balance:
            errors.append("Opening balance reconciliation failed")

        if transactions[-1].balance != closing_balance:
            errors.append("Final running balance mismatch")

    else:
        errors.append("No transactions found")

    return {
        "is_valid": len(errors) == 0,
        "transaction_count": len(transactions),
        "balance_checks": validation["balance_checks"],
        "opening_balance": str(opening_balance),
        "total_debits": str(total_debits),
        "total_credits": str(total_credits),
        "closing_balance": str(closing_balance),
        "calculated_closing_balance": str(expected_closing),
        "net_cash_flow": str(total_credits - total_debits),
        "errors": errors
    }