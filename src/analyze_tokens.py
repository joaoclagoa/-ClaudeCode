"""Merge per-deck raw tokens into a single weighted design system.

The primary/reference deck (see config.PRIMARY_DECK) counts
config.PRIMARY_WEIGHT times toward frequency; every other deck counts
once. Per deck, observed (actually-applied) colors/fonts are preferred
over the theme's color/font scheme, since many decks leave the theme at
its unused template default and set every color/font directly on runs;
theme data is only used as a fallback when a deck has no observed runs
at all. See ARCHITECTURE.md > Data Flows > Analysis.
"""

import json
from dataclasses import asdict

import config
from models import ColorToken, DeckTokens, DesignTokens, FontToken


def _deck_weight(deck: DeckTokens) -> int:
    return config.PRIMARY_WEIGHT if deck.is_primary else 1


def _merge_colors(decks: list[DeckTokens]) -> list[ColorToken]:
    merged: dict[str, ColorToken] = {}
    for deck in decks:
        colors = deck.observed_colors or deck.theme_colors
        weight = _deck_weight(deck)
        for token in colors:
            existing = merged.setdefault(
                token.hex, ColorToken(hex=token.hex, frequency=0, source_decks=[])
            )
            existing.frequency += token.frequency * weight
            existing.source_decks.append(deck.deck_name)
    return sorted(merged.values(), key=lambda t: t.frequency, reverse=True)


def _merge_fonts(decks: list[DeckTokens]) -> list[FontToken]:
    merged: dict[tuple[str, str], FontToken] = {}
    for deck in decks:
        fonts = deck.observed_fonts or deck.theme_fonts
        weight = _deck_weight(deck)
        for token in fonts:
            key = (token.name, token.role)
            existing = merged.setdefault(
                key, FontToken(name=token.name, role=token.role, frequency=0, source_decks=[])
            )
            existing.frequency += token.frequency * weight
            existing.source_decks.append(deck.deck_name)
    return sorted(merged.values(), key=lambda t: t.frequency, reverse=True)


def merge_deck_tokens(decks: list[DeckTokens]) -> DesignTokens:
    return DesignTokens(
        palette=_merge_colors(decks),
        type_scale=_merge_fonts(decks),
        generated_from=[deck.deck_name for deck in decks],
    )


_CURATED_KEYS = ("type_roles", "backgrounds", "stats_slide")


def write_tokens(tokens: DesignTokens) -> None:
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = config.OUTPUT_DIR / "tokens.json"
    data = asdict(tokens)
    if out_path.exists():
        existing = json.loads(out_path.read_text())
        for key in _CURATED_KEYS:
            if existing.get(key):
                data[key] = existing[key]
    with out_path.open("w") as f:
        json.dump(data, f, indent=2)
