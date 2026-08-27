"""Minimal smoke test for token extraction.

TODO: replace with a real fixture deck under tests/fixtures/ once
extract_tokens.py is implemented, and assert on actual extracted
colors/fonts rather than just import success.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


def test_models_import():
    from models import ColorToken, DesignTokens, FontToken

    assert ColorToken(hex="#000000").hex == "#000000"
    assert FontToken(name="Arial", role="body").role == "body"
    assert DesignTokens(palette=[], type_scale=[], generated_from=[]).palette == []
