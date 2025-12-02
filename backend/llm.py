import os
import logging
from typing import Optional

# We avoid importing langchain at module import time so tests can run when
# langchain/langchain_community are not installed. The OpenAI wrapper will be
# imported lazily inside `_openai_generate` when needed.

# Try to import VolcEngine Ark SDK (if installed). If not available we'll
# provide an HTTP fallback using `requests`.
try:
    from volcenginesdkarkruntime import Ark  # noqa: F401
    _ARK_SDK_AVAILABLE = True
except Exception:
    Ark = None
    _ARK_SDK_AVAILABLE = False
    import requests

API_KEY = os.getenv("OPENAI_API_KEY")
ARK_API_KEY = os.getenv("ARK_API_KEY")
ARK_BASE_URL = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")

logger = logging.getLogger("backend.llm")


def _require_api_key():
    if not API_KEY:
        raise RuntimeError(
            "OPENAI_API_KEY not set. Set the env var OPENAI_API_KEY to use the LLM endpoint."
        )


def generate_text(prompt: str, max_tokens: int = 150, temperature: float = 0.2) -> str:
    """Generate text from the given prompt using LangChain OpenAI wrapper.

    This function reads `OPENAI_API_KEY` from environment. It raises RuntimeError
    if the key is not set.
    """
    # If ARK is configured, prefer Ark provider
    if ARK_API_KEY:
        try:
            return _generate_via_ark(prompt, model=os.getenv("ARK_MODEL", "doubao-seed-1-6-251015"))
        except Exception:
            logger.exception("Ark generation failed, falling back to OpenAI")

    # Fall back to OpenAI via LangChain (lazy import)
    _require_api_key()
    try:
        return _openai_generate(prompt, max_tokens=max_tokens, temperature=temperature)
    except Exception as e:
        logger.exception("LLM generation failed: %s", e)
        raise


def _generate_via_ark(prompt: str, model: str = "doubao-seed-1-6-251015") -> str:
    """Generate text using VolcEngine Ark provider.

    This tries to use the Ark SDK if installed; otherwise uses HTTP POST to
    `{ARK_BASE_URL}/chat/completions` with a Bearer token header.
    """
    # Prefer SDK if available
    if _ARK_SDK_AVAILABLE and Ark is not None:
        client = Ark(api_key=ARK_API_KEY, base_url=ARK_BASE_URL)
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        # Try common shapes to extract text
        try:
            choice = completion.choices[0]
            # some SDKs may have `message` attribute
            msg = getattr(choice, "message", None)
            if msg is None:
                # might be a dict-like
                msg = getattr(choice, "content", None) or choice
            # If msg itself has 'content'
            content = getattr(msg, "content", None)
            if content:
                return content
            # Fallback to string conversion
            return str(msg)
        except Exception:
            # last resort: stringify entire completion
            return str(completion)

    # SDK not available: use HTTP
    url = f"{ARK_BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {ARK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    # Try to extract in common locations
    try:
        return data["choices"][0]["message"]["content"]
    except Exception:
        pass
    try:
        return data["data"][0]["choices"][0]["message"]["content"]
    except Exception:
        pass
    # Fallback: return JSON string for debugging
    import json

    return json.dumps(data, ensure_ascii=False)


def _openai_generate(prompt: str, max_tokens: int = 150, temperature: float = 0.2) -> str:
    """Lazy import and call of LangChain OpenAI wrapper.

    This avoids importing langchain at module import time, which lets tests
    import this module even when langchain is not installed. If langchain is
    missing, raise a RuntimeError with a helpful message.
    """
    try:
        try:
            from langchain_community.llms import OpenAI
        except Exception:
            try:
                from langchain.llms import OpenAI
            except Exception:
                from langchain import OpenAI
    except Exception:
        raise RuntimeError(
            "langchain (or langchain_community) is not installed.\n"
            "Install with: pip install langchain langchain-community"
        )

    llm = OpenAI(openai_api_key=API_KEY, temperature=temperature, max_tokens=max_tokens)
    return llm(prompt)
