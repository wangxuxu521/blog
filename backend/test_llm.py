import os
import pytest

from pathlib import Path

# ensure backend package path is importable when running tests from repo root
BASE = Path(__file__).parent
if str(BASE) not in __import__('sys').path:
    __import__('sys').path.insert(0, str(BASE))

import llm


@pytest.mark.skipif(
    not (os.environ.get("ARK_API_KEY") or os.environ.get("OPENAI_API_KEY")),
    reason="No ARK_API_KEY or OPENAI_API_KEY configured",
)
def test_llm_generate_smoke():
    """Simple smoke test for LLM integration.

    This test performs a real API call if `ARK_API_KEY` or `OPENAI_API_KEY` is present.
    It asserts that a non-empty string is returned. The test is skipped when no
    API key is available to avoid accidental external calls in CI.
    """
    prompt = "Say hello in one short sentence."
    try:
        text = llm.generate_text(prompt, max_tokens=3200, temperature=0.1)
    except Exception as e:
        pytest.fail(f"LLM call raised an exception: {e}")

    # Print the returned text so running `pytest -s` shows the model output
    # (useful for manual inspection during development).
    print("LLM returned:", text)

    assert isinstance(text, str), "LLM did not return a string"
    assert text.strip(), "LLM returned empty text"
