
from decimal import Decimal

from app.schemas.transaction import Transaction
from app.schemas.analysis import AnalysisPlan


class VerificationService:

    def calculate_expected_result(
        self,
        transactions: list[Transaction],
        plan: AnalysisPlan
    ) -> dict:

        filtered = [
            txn for txn in transactions
            if (
                plan.keyword is None
                or plan.keyword.casefold()
                in txn.description.casefold()
            )
            and (
                plan.start_date is None
                or txn.transaction_date >= plan.start_date
            )
            and (
                plan.end_date is None
                or txn.transaction_date <= plan.end_date
            )
        ]

        operation = plan.operation
        field = plan.field

        if operation == "summary":

            total_debits = sum(
                (txn.debit for txn in filtered),
                Decimal("0.00")
            )

            total_credits = sum(
                (txn.credit for txn in filtered),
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
                "transactions": [
                    txn.model_dump(mode="json")
                    for txn in filtered
                ]
            }

        matched = []

        for txn in filtered:

            amount = getattr(txn, field)

            if amount is None:
                continue

            if field in ("debit", "credit") and amount <= 0:
                continue

            matched.append(txn)

        values = [
            getattr(txn, field)
            for txn in matched
        ]

        if operation == "sum":

            expected = sum(
                values,
                Decimal("0.00")
            )

        elif operation == "count":

            expected = len(values)

        elif operation == "average":

            expected = (
                round(sum(values) / len(values), 2)
                if values else None
            )

        elif operation == "max":

            expected = max(values) if values else None

        elif operation == "min":

            expected = min(values) if values else None

        else:

            raise ValueError("Unsupported operation")

        if operation in ("max", "min") and expected is not None:

            matched = [
                txn for txn in matched
                if getattr(txn, field) == expected
            ]

        return {
            "operation": operation,
            "field": field,
            "result": (
                str(expected)
                if isinstance(expected, Decimal)
                else expected
            ),
            "matched_transactions": len(matched),
            "evidence": [
                txn.model_dump(mode="json")
                for txn in matched
            ]
        }

    def verify(
        self,
        transactions: list[Transaction],
        plan: AnalysisPlan,
        actual_result: dict
    ) -> dict:

        expected_result = self.calculate_expected_result(
            transactions,
            plan
        )

        errors = []

        for key, expected_value in expected_result.items():

            if key not in actual_result:

                errors.append(
                    f"Missing result field: {key}"
                )

                continue

            actual_value = actual_result[key]

            if actual_value != expected_value:

                errors.append(
                    f"Mismatch in field: {key}"
                )

        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }
