"""Shared data shapes for design token extraction and analysis."""

from dataclasses import dataclass, field


@dataclass
class ColorToken:
    hex: str
    frequency: int = 0
    source_decks: list[str] = field(default_factory=list)


@dataclass
class FontToken:
    name: str
    role: str  # "heading" | "body" | "other"
    frequency: int = 0
    source_decks: list[str] = field(default_factory=list)


@dataclass
class DeckTokens:
    """Raw tokens extracted from a single source deck."""

    deck_name: str
    is_primary: bool
    theme_colors: list[ColorToken]
    theme_fonts: list[FontToken]
    observed_colors: list[ColorToken]  # fallback: run-level scan
    observed_fonts: list[FontToken]  # fallback: run-level scan


@dataclass
class DesignTokens:
    """Final, merged design system output written to tokens.json."""

    palette: list[ColorToken]
    type_scale: list[FontToken]
    generated_from: list[str]  # deck filenames used in the merge
