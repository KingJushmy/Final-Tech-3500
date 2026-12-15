import json
import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def is_llm_enabled() -> bool:
    """Return True when OpenAI usage is enabled and an API key is configured."""
    if os.getenv("AI_CYBER_LAB_DISABLE_LLM") == "1":
        return False

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    return bool(api_key)


def call_json_llm(system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
    """Call OpenAI chat completions expecting a JSON object, or return None on failure."""
    if not is_llm_enabled():
        return None

    try:
        base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=base_url,
            max_retries=0,
        )
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
            response_format={"type": "json_object"},
            temperature=0.2,
            timeout=12.0,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            return None

        parsed = json.loads(content)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None
