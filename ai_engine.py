"""Handles the actual call to OpenAI's vision model to analyze a chart image."""

import base64
import os

from openai import OpenAI, APIError, APIConnectionError, RateLimitError

from prompt import SYSTEM_PROMPT

_client: OpenAI | None = None


def get_client() -> OpenAI:
    """Lazily creates the OpenAI client so a missing key fails at request time
    with a clear error, rather than crashing the whole app at import time."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Add it to your .env file before starting the server."
            )
        _client = OpenAI(api_key=api_key)
    return _client


class AnalysisError(Exception):
    """Raised when the AI analysis call fails for any reason."""


def analyze_chart(image_bytes: bytes, mime_type: str) -> str:
    """
    Sends the chart image to the vision model along with the STR AI Coach
    system prompt and returns the model's analysis as plain text.
    """
    base64_image = base64.b64encode(image_bytes).decode("utf-8")
    client = get_client()

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=1200,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Analyze this trading chart in detail, following the required output format exactly.",
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{base64_image}"
                            },
                        },
                    ],
                },
            ],
        )
    except RateLimitError as e:
        raise AnalysisError("The AI service is rate-limited right now. Please try again shortly.") from e
    except APIConnectionError as e:
        raise AnalysisError("Couldn't reach the AI service. Check your connection and try again.") from e
    except APIError as e:
        raise AnalysisError(f"The AI service returned an error: {e}") from e

    content = response.choices[0].message.content
    if not content:
        raise AnalysisError("The AI service returned an empty response. Please try again.")

    return content
