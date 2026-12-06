from datetime import date
from decimal import Decimal
from app.schemas.transaction import Transaction
from app.services.validation_service import (
    validate_transactions
)


transactions = [

    Transaction(
        transaction_id="TXN001",
        transaction_date=date(2026, 12, 1),
        description="Salary",
        credit=Decimal("50000"),
        debit=Decimal("0"),
        balance=Decimal("50000")
    ),

    Transaction(
        transaction_id="TXN002",
        transaction_date=date(2026, 12, 2),
        description="Swiggy",
        debit=Decimal("500"),
        credit=Decimal("0"),
        balance=Decimal("49500")
    ),

    Transaction(
        transaction_id="TXN003",
        transaction_date=date(2026, 12, 3),
        description="Amazon",
        debit=Decimal("2500"),
        credit=Decimal("0"),
        balance=Decimal("47000")
    )

]

result = validate_transactions(transactions)

print(result)

assert result["is_valid"] is True
assert result["balance_checks"] == 2