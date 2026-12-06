from datetime import datetime
from decimal import Decimal
import re


def normalize_amount(value) -> Decimal:

    if value is None:
        return Decimal("0.00")

    value = str(value).strip()

    if value in ("", "-", "—"):
        return Decimal("0.00")

    value = value.replace(",", "")
    value = value.replace("₹", "")
    value = value.strip()

    amount = Decimal(value)

    if not amount.is_finite():
        raise ValueError("Invalid transaction amount")

    return amount


def normalize_date(value: str):

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d %b %Y",
        "%d-%b-%Y",
        "%Y-%m-%d"
    ]

    for date_format in formats:

        try:
            return datetime.strptime(
                value.strip(),
                date_format
            ).date()

        except ValueError:
            continue

    raise ValueError(
        f"Unsupported date format: {value}"
    )


def normalize_description(value: str) -> str:

    if not value:
        return ""

    return re.sub(r"\s+", " ", value).strip()