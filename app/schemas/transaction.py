from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class Transaction(BaseModel):
    transaction_id: str
    transaction_date: date
    description: str
    debit: Decimal = Field(default=Decimal("0.00"),ge=0)
    credit: Decimal = Field(default=Decimal("0.00"),ge=0)
    balance: Decimal | None = None
    source_page: int | None = None
    currency: str = "INR"