"""Merge per-deck raw tokens into a single weighted design system.

The primary/reference deck (see config.PRIMARY_DECK) counts
config.PRIMARY_WEIGHT times toward frequency; every other deck counts
once. See ARCHITECTURE.md > Data Flows > Analysis.
"""

import json

from config import OUTPUT_DIR, PRIMARY_WEIGHT
from models import DeckTokens, DesignTokens


def merge_deck_tokens(decks: list[DeckTokens]) -> DesignTokens:
    # TODO: combine theme_colors (falling back to observed_colors when a
    # deck has no theme) across all decks, weighting each deck's counts
    # by PRIMARY_WEIGHT if deck.is_primary else 1, then sort by frequency
    # to produce the final palette. Same approach for fonts -> type_scale.
    raise NotImplementedError


def write_tokens(tokens: DesignTokens) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / "tokens.json"
    # TODO: serialize DesignTokens (dataclasses) to tokens.json
    with out_path.open("w") as f:
        json.dump({}, f, indent=2)  # placeholder


if __name__ == "__main__":
    # TODO: called from extract_tokens.py main, or standalone against
    # already-extracted deck data.
    raise NotImplementedError
