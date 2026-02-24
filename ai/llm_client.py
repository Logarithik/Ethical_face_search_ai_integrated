"""
ai/llm_client.py
Handles all LLM API communication for the Ethical Face Search System.
Supports OpenAI, Google Gemini, and Anthropic Claude via environment variables.
"""

import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Configure logging — no sensitive data stored
logging.basicConfig(level=logging.INFO, format="%(asctime)s [AI] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# Provider selection — set LLM_PROVIDER in your .env
# Options: "openai" | "gemini" | "claude"
# ─────────────────────────────────────────────────────────────
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
LLM_API_KEY  = os.getenv("LLM_API_KEY", "")
LLM_MODEL    = os.getenv("LLM_MODEL", "")  # leave blank to use provider default


def _get_openai_client():
    """Return an OpenAI client instance."""
    try:
        from openai import OpenAI
        return OpenAI(api_key=LLM_API_KEY)
    except ImportError:
        raise RuntimeError("openai package not installed. Run: pip install openai")


def _get_gemini_model():
    """Return a configured Gemini GenerativeModel instance."""
    try:
        import google.generativeai as genai
        genai.configure(api_key=LLM_API_KEY)
        model_name = LLM_MODEL or "gemini-1.5-flash"
        return genai.GenerativeModel(model_name)
    except ImportError:
        raise RuntimeError("google-generativeai not installed. Run: pip install google-generativeai")


def _get_anthropic_client():
    """Return an Anthropic client instance."""
    try:
        import anthropic
        return anthropic.Anthropic(api_key=LLM_API_KEY)
    except ImportError:
        raise RuntimeError("anthropic package not installed. Run: pip install anthropic")


def call_llm(system_prompt: str, user_message: str, max_tokens: int = 800) -> str:
    """
    Central LLM dispatcher.

    Args:
        system_prompt: Instruction/persona for the model.
        user_message:  The actual user/context content.
        max_tokens:    Maximum response length.

    Returns:
        str — model response text, or an error string on failure.
    """
    if not LLM_API_KEY:
        logger.error("LLM_API_KEY is not set in environment variables.")
        return "AI service is not configured. Please contact the administrator."

    logger.info("AI request dispatched via provider: %s", LLM_PROVIDER)

    try:
        # ── OpenAI ────────────────────────────────────────────
        if LLM_PROVIDER == "openai":
            client = _get_openai_client()
            model  = LLM_MODEL or "gpt-4o-mini"
            resp   = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_message},
                ],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return resp.choices[0].message.content.strip()

        # ── Google Gemini ─────────────────────────────────────
        elif LLM_PROVIDER == "gemini":
            model   = _get_gemini_model()
            prompt  = f"{system_prompt}\n\nUser: {user_message}"
            resp    = model.generate_content(prompt)
            return resp.text.strip()

        # ── Anthropic Claude ──────────────────────────────────
        elif LLM_PROVIDER == "claude":
            client = _get_anthropic_client()
            model  = LLM_MODEL or "claude-3-haiku-20240307"
            resp   = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            )
            return resp.content[0].text.strip()

        else:
            logger.error("Unknown LLM_PROVIDER: %s", LLM_PROVIDER)
            return "AI provider is not supported. Please set LLM_PROVIDER to openai, gemini, or claude."

    except Exception as exc:
        logger.error("LLM call failed: %s", str(exc))
        return "The AI assistant is temporarily unavailable. Please try again shortly."
