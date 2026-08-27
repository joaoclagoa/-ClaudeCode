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
    """Final, merged design system output written to tokens.json.

    ``palette`` and ``type_scale`` are raw extraction facts (what's
    actually in the source decks, with observed frequency) and are
    reproduced by re-running the pipeline. ``type_roles``, ``backgrounds``,
    and ``stats_slide`` are curated design decisions made *from* that raw
    data during interactive refinement (see ARCHITECTURE.md > Data Flows
    > Refinement) — the pipeline never populates them, and
    analyze_tokens.write_tokens() preserves them across re-runs so a
    later extraction pass (e.g. adding more source decks) doesn't wipe
    out the applied decisions.
    """

    palette: list[ColorToken]
    type_scale: list[FontToken]
    generated_from: list[str]  # deck filenames used in the merge
    type_roles: dict[str, str] = field(default_factory=dict)
    backgrounds: dict[str, str] = field(default_factory=dict)
    stats_slide: dict = field(default_factory=dict)
