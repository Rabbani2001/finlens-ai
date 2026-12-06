from abc import ABC, abstractmethod

from app.schemas.transaction import Transaction


class BaseBankParser(ABC):

    @abstractmethod
    def can_parse(self, pages: list[dict]) -> bool:
        pass

    @abstractmethod
    def parse(
        self,
        pages: list[dict]
    ) -> list[Transaction]:
        pass