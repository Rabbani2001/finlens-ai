from app.parsers.demo_bank_parser import DemoBankParser


class ParserFactory:
    parsers = [DemoBankParser()]

    @classmethod
    def get_parser(cls, pages: list[dict]):
        for parser in cls.parsers:
            if parser.can_parse(pages):
                return parser

        raise ValueError("Unsupported bank statement format")