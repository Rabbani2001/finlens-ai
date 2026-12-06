
import re

from app.parsers.base_parser import BaseBankParser
from app.schemas.transaction import Transaction

from app.services.transaction_service import (
    normalize_amount,
    normalize_date,
    normalize_description
)


class DemoBankParser(BaseBankParser):

    AMOUNT = r"(?:-|\d[\d,]*\.\d{2})"

    TRANSACTION_PATTERN = re.compile(
        rf"^(?P<date>\d{{2}}/\d{{2}}/\d{{4}})\s+"
        rf"(?P<description>.+?)\s+"
        rf"(?P<reference>TEST\d+)\s+"
        rf"(?P<debit>{AMOUNT})\s+"
        rf"(?P<credit>{AMOUNT})\s+"
        rf"(?P<balance>{AMOUNT})$"
    )

    def can_parse(self, pages: list[dict]) -> bool:

        return any(
            "DEMO BANK" in page.get("text", "").upper()
            for page in pages
        )

    def parse(self, pages: list[dict]) -> list[Transaction]:

        transactions = []

        for page in pages:

            page_number = page["page_number"]
            lines = page.get("text", "").splitlines()

            for line in lines:

                line = line.strip()

                match = self.TRANSACTION_PATTERN.fullmatch(line)

                if not match:

                    if re.match(r"^\d{2}/\d{2}/\d{4}", line):
                        raise ValueError(
                            f"Unrecognized transaction on page {page_number}"
                        )

                    continue

                data = match.groupdict()

                if data["balance"] == "-":
                    raise ValueError("Missing running balance")

                transaction = Transaction(
                    transaction_id=data["reference"],
                    transaction_date=normalize_date(
                        data["date"]
                    ),
                    description=normalize_description(
                        data["description"]
                    ),
                    debit=normalize_amount(
                        data["debit"]
                    ),
                    credit=normalize_amount(
                        data["credit"]
                    ),
                    balance=normalize_amount(
                        data["balance"]
                    ),
                    source_page=page_number,
                    currency="INR"
                )

                transactions.append(transaction)

        if not transactions:
            raise ValueError("No transactions extracted")

        return transactions

    def extract_metadata(self, pages: list[dict]) -> dict:

        text = "\n".join(
            page.get("text", "")
            for page in pages
        )

        patterns = {
            "opening_balance": r"Opening balance:\s*INR\s*([\d,.]+)",
            "closing_balance": r"Closing balance:\s*INR\s*([\d,.]+)",
            "declared_debits": r"Total debits:\s*INR\s*([\d,.]+)",
            "declared_credits": r"Total credits:\s*INR\s*([\d,.]+)",
            "declared_count": r"Transactions:\s*(\d+)"
        }

        metadata = {}

        for key, pattern in patterns.items():

            match = re.search(pattern, text)

            if not match:
                raise ValueError(
                    f"Missing statement metadata: {key}"
                )

            value = match.group(1)

            if key == "declared_count":
                metadata[key] = int(value)

            else:
                metadata[key] = normalize_amount(value)

        return metadata
