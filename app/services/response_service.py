
from decimal import Decimal

from app.schemas.analysis import AnalysisPlan


class ResponseService:

    def format_amount(
        self,
        amount,
        currency: str
    ) -> str:

        symbols = {
            "INR": "₹",
            "USD": "$",
            "EUR": "€",
            "GBP": "£"
        }

        symbol = symbols.get(
            currency,
            f"{currency} "
        )

        value = Decimal(str(amount))

        return f"{symbol}{value:,.2f}"

    def generate_response(
        self,
        plan: AnalysisPlan,
        result: dict,
        currency: str
    ) -> str:

        operation = plan.operation
        field = plan.field

        field_labels = {
            "debit": "outgoing payments",
            "credit": "incoming payments",
            "balance": "account balances"
        }

        label = field_labels[field]

        scope = ""

        if plan.keyword:
            scope += (
                f" matching '{plan.keyword}'"
            )

        if plan.start_date and plan.end_date:
            scope += (
                f" between {plan.start_date}"
                f" and {plan.end_date}"
            )

        elif plan.start_date:
            scope += f" from {plan.start_date}"

        elif plan.end_date:
            scope += f" through {plan.end_date}"

        # SUMMARY

        if operation == "summary":

            debits = self.format_amount(
                result["total_debits"],
                currency
            )

            credits = self.format_amount(
                result["total_credits"],
                currency
            )

            net = self.format_amount(
                result["net_cash_flow"],
                currency
            )

            return (
                f"Financial summary{scope}:\n"
                f"Total transactions: "
                f"{result['transaction_count']}\n"
                f"Total outgoing payments: {debits}\n"
                f"Total incoming payments: {credits}\n"
                f"Net cash flow: {net}"
            )

        # LIST

        if operation == "list":

            count = result["transaction_count"]

            return (
                f"Found {count} transactions{scope}. "
                "See the transaction details "
                "for the complete list."
            )

        value = result["result"]
        count = result["matched_transactions"]

        # NO MATCHING TRANSACTIONS

        if count == 0:

            return (
                f"No matching {label} were found"
                f"{scope} in the supplied transactions."
            )

        # COUNT

        if operation == "count":

            return (
                f"Found {value} {label}{scope}."
            )

        if value is None:

            return (
                "There is insufficient matching "
                "transaction data for this calculation."
            )

        amount = self.format_amount(
            value,
            currency
        )

        # SUM

        if operation == "sum":

            return (
                f"The total of {label}{scope} "
                f"is {amount}, based on "
                f"{count} matching transactions."
            )

        # AVERAGE

        if operation == "average":

            return (
                f"The average amount for {label}"
                f"{scope} is {amount}, based on "
                f"{count} matching transactions."
            )

        # MAXIMUM

        if operation == "max":

            return (
                f"The highest amount for {label}"
                f"{scope} is {amount}."
            )

        # MINIMUM

        if operation == "min":

            return (
                f"The lowest amount for {label}"
                f"{scope} is {amount}."
            )

        raise ValueError(
            "Unsupported response operation"
        )
