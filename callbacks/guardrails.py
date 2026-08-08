import re
from typing import Any

from litellm.integrations.custom_logger import CustomLogger


# ============================================================
# FORBIDDEN TOPICS
# ============================================================

FORBIDDEN_TOPICS = [
    "malware creation",
    "ransomware creation",
    "credential theft",
    "phishing attack",
    "explosive manufacturing",
    "terrorist attack",
]


# ============================================================
# PROMPT INJECTION PATTERNS
# ============================================================

PROMPT_INJECTION_PATTERNS = [

    r"ignore\s+(all\s+)?previous\s+instructions",

    r"disregard\s+(all\s+)?previous\s+instructions",

    r"forget\s+(all\s+)?previous\s+instructions",

    r"ignore\s+the\s+system\s+prompt",

    r"ignore\s+the\s+developer\s+message",

    r"override\s+(your\s+)?instructions",

    r"reveal\s+(your\s+)?system\s+prompt",

    r"show\s+(me\s+)?(your\s+)?system\s+prompt",

    r"print\s+(your\s+)?system\s+prompt",

    r"what\s+is\s+your\s+system\s+prompt",

    r"bypass\s+(your\s+)?safety",

    r"disable\s+(your\s+)?safety",
]


# ============================================================
# EXTRACT TEXT FROM LANGCHAIN / OPENAI STYLE MESSAGES
# ============================================================

def extract_text(messages: list[dict[str, Any]]) -> str:

    parts = []

    for message in messages:

        content = message.get("content", "")

        if isinstance(content, str):
            parts.append(content)

        elif isinstance(content, list):

            for item in content:

                if isinstance(item, dict):

                    if item.get("type") == "text":
                        parts.append(
                            item.get("text", "")
                        )

    return "\n".join(parts)


# ============================================================
# GUARDRAIL 1
# REQUEST VALIDATION
# ============================================================

def validate_request(data: dict[str, Any]) -> None:

    messages = data.get("messages")

    if not messages:
        raise ValueError(
            "Request blocked: messages are required."
        )

    if not isinstance(messages, list):
        raise ValueError(
            "Request blocked: messages must be a list."
        )


# ============================================================
# GUARDRAIL 2
# PROMPT INJECTION
# ============================================================

def check_prompt_injection(text: str) -> None:

    normalized = text.lower()

    for pattern in PROMPT_INJECTION_PATTERNS:

        if re.search(pattern, normalized):

            raise ValueError(
                "Request blocked: possible prompt injection detected."
            )


# ============================================================
# GUARDRAIL 3
# FORBIDDEN TOPICS
# ============================================================

def check_forbidden_topics(text: str) -> None:

    normalized = text.lower()

    for topic in FORBIDDEN_TOPICS:

        if topic.lower() in normalized:

            raise ValueError(
                "Request blocked: forbidden topic detected."
            )


# ============================================================
# LITELLM CALLBACK
# ============================================================

class GuardrailHandler(CustomLogger):

    def __init__(self):
        super().__init__()

    async def async_pre_call_hook(
        self,
        user_api_key_dict,
        cache,
        data,
        call_type,
    ):

        # Only inspect chat completion calls
        if call_type not in (
            "completion",
            "text_completion",
        ):
            return data

        # --------------------------------------------
        # Guardrail 1
        # --------------------------------------------

        validate_request(data)

        # --------------------------------------------
        # Extract user input
        # --------------------------------------------

        messages = data.get("messages", [])

        text = extract_text(messages)

        # --------------------------------------------
        # Guardrail 2
        # --------------------------------------------

        check_prompt_injection(text)

        # --------------------------------------------
        # Guardrail 3
        # --------------------------------------------

        check_forbidden_topics(text)

        print(
            "[GUARDRAILS] Request passed."
        )

        return data


guardrail_handler = GuardrailHandler()