
from app.services.llm_service import LLMService


def main():

    llm_service = LLMService()

    question = "How much did I spend on groceries?"

    result = llm_service.generate_plan(
        question=question,
        statement_start="2026-11-01",
        statement_end="2026-11-30"
    )

    print("Question:", question)

    print("\nGenerated analysis plan:")

    print(result.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
