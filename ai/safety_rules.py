"""
ai/safety_rules.py
Ethical and security guardrails applied BEFORE every AI request.
Any input that matches a blocked pattern is rejected with a safe explanation.
"""

import re
import logging

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# BLOCKED PATTERNS — patterns that indicate unethical / unsafe intent
# ─────────────────────────────────────────────────────────────────────────────
BLOCKED_PATTERNS = [
    # Identity recognition requests
    r"\bwho is (this|that|the person|the man|the woman|the individual)\b",
    r"\bidentif(y|ying|ication)\b.*(person|man|woman|individual|face|people)",
    r"\bname (this|the|a) person\b",
    r"\brecognize?\b.*(face|person|individual)",
    r"\bfind (out|the name|who|details) (of|about) (this|the) person\b",
    r"\btrack(ing)?\b.*(person|individual|location|whereabouts)",
    r"\bsurveill(ance|e)\b",
    r"\bspy\b",
    r"\bstalking?\b",
    r"\bdox(ing)?\b",
    # Illegal or privacy-violating requests
    r"\bhow (to|can I|do I) (hack|break into|access without permission)\b",
    r"\bbypass (privacy|security|authentication)\b",
    r"\bsteal (data|images|photos|identity)\b",
    r"\bunauthorized access\b",
    # Harmful content
    r"\bgenerate (fake|false) (evidence|proof|documents)\b",
    r"\bblackmail\b",
    r"\bextort\b",
]

COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in BLOCKED_PATTERNS]

# ─────────────────────────────────────────────────────────────────────────────
# SAFE REFUSAL MESSAGE
# ─────────────────────────────────────────────────────────────────────────────
REFUSAL_MESSAGE = (
    "⚠️ I'm unable to help with that request. "
    "This platform is designed exclusively to protect people's privacy — "
    "not to identify individuals, enable surveillance, or assist with any activity "
    "that could violate someone's rights or safety. "
    "If you have a legitimate privacy concern, I'm happy to help you understand "
    "your rights or draft a removal request."
)

# ─────────────────────────────────────────────────────────────────────────────
# MAX INPUT LENGTH (prevents prompt injection via very long inputs)
# ─────────────────────────────────────────────────────────────────────────────
MAX_INPUT_LENGTH = 1000


def is_safe_input(text: str) -> tuple[bool, str]:
    """
    Check whether user input passes all safety rules.

    Returns:
        (True, "")          — input is safe, proceed normally.
        (False, reason)     — input is blocked, return `reason` to the user.
    """
    if not text or not text.strip():
        return False, "Please enter a question or message."

    if len(text) > MAX_INPUT_LENGTH:
        return False, (
            f"Your message is too long (max {MAX_INPUT_LENGTH} characters). "
            "Please shorten your question."
        )

    for pattern in COMPILED_PATTERNS:
        if pattern.search(text):
            logger.warning("Blocked unsafe AI input (pattern: %s)", pattern.pattern)
            return False, REFUSAL_MESSAGE

    return True, ""


def sanitize_input(text: str) -> str:
    """
    Strip leading/trailing whitespace and collapse multiple spaces.
    Does NOT remove characters — the model sees the full intent.
    """
    return " ".join(text.split()).strip()
