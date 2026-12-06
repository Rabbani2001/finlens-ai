import os
from pathlib import Path
import streamlit as st
from threading import Lock
from time import monotonic
from collections import deque
import requests
from dotenv import load_dotenv


load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)


class FinLensAPIError(Exception):
    pass


@st.cache_resource
def get_request_limiter():
    return Lock(), deque()


def enforce_request_limit():

    lock, timestamps = get_request_limiter()

    with lock:

        now = monotonic()

        while timestamps and now - timestamps[0] >= 60:
            timestamps.popleft()

        if len(timestamps) >= 10:

            raise FinLensAPIError(
                "Demo usage limit reached. "
                "Please try again in a minute."
            )

        timestamps.append(now)


class FinLensAPI:

    def __init__(self):

        self.base_url = os.getenv(
            "FINLENS_API_URL",
            "http://127.0.0.1:8000"
        ).rstrip("/")

        self.api_key = os.getenv("FINLENS_API_KEY")

        if not self.api_key:
            raise FinLensAPIError(
                "API authentication is not configured."
            )

        self.headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }

    def health(self) -> bool:

        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=5
            )

            return response.status_code == 200

        except requests.RequestException:
            return False

    def _post(self, endpoint: str, payload):

        try:
            response = requests.post(
                f"{self.base_url}{endpoint}",
                json=payload,
                headers=self.headers,
                timeout=(5, 100)
            )

        except requests.Timeout:
            raise FinLensAPIError(
                "The request timed out. Please try again."
            )

        except requests.RequestException:
            raise FinLensAPIError(
                "Unable to connect to FinLens AI."
            )

        errors = {
            400: "The request could not be processed.",
            401: "Backend authentication failed.",
            403: "This operation is not available.",
            422: "The request contains invalid data.",
            429: "Request limit reached. Try again shortly.",
            502: "The AI service could not verify the result.",
            503: "The AI service is currently busy."
        }

        if not response.ok:
            raise FinLensAPIError(
                errors.get(
                    response.status_code,
                    "An unexpected service error occurred."
                )
            )

        try:
            return response.json()

        except ValueError:
            raise FinLensAPIError(
                "The backend returned an invalid response."
            )

    def ask_question(self,question: str, transactions: list[dict]) -> dict:
        enforce_request_limit()
        return self._post(
        "/api/v1/chat/ask",
        {
            "question": question,
            "transactions": transactions
        }
    )

    def get_summary(
        self,
        transactions: list[dict]
    ) -> dict:

        return self._post(
            "/api/v1/analysis/summary",
            transactions
        )
