
import os

from dotenv import load_dotenv

load_dotenv()


class Settings:

    @property
    def api_key(self) -> str:
        key = os.getenv("FINLENS_API_KEY", "")

        if len(key) < 32:
            raise RuntimeError(
                "FINLENS_API_KEY must be configured securely"
            )

        return key


settings = Settings()
