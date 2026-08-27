"""Extract raw design tokens from a single .pptx deck.

Reads theme colors/fonts first; falls back to scanning shape/run-level
colors and fonts for decks without a clean theme. See ARCHITECTURE.md >
Data Flows > Extraction.
"""

from pathlib import Path

from pptx import Presentation

from models import ColorToken, DeckTokens, FontToken


def extract_theme_colors(prs: Presentation) -> list[ColorToken]:
    # TODO: read prs.slide_masters[0].element theme XML color scheme
    # (accent1-6, dk1/2, lt1/2) via the theme part's XML tree —
    # python-pptx has no high-level API for this, so pull it from
    # prs.slide_masters[0].part.package theme part directly.
    raise NotImplementedError


def extract_theme_fonts(prs: Presentation) -> list[FontToken]:
    # TODO: read majorFont/minorFont from the theme XML, same theme part
    # as extract_theme_colors.
    raise NotImplementedError


def extract_observed_colors(prs: Presentation) -> list[ColorToken]:
    # TODO: fallback scan — walk every slide/shape/text run and collect
    # explicit RGB colors set on runs or shape fills, when no theme is
    # present or theme colors are too sparse.
    raise NotImplementedError


def extract_observed_fonts(prs: Presentation) -> list[FontToken]:
    # TODO: fallback scan — walk every slide/shape/text run and collect
    # explicit font names set on runs.
    raise NotImplementedError


def extract_deck_tokens(deck_path: Path, is_primary: bool) -> DeckTokens:
    prs = Presentation(deck_path)
    return DeckTokens(
        deck_name=deck_path.name,
        is_primary=is_primary,
        theme_colors=extract_theme_colors(prs),
        theme_fonts=extract_theme_fonts(prs),
        observed_colors=extract_observed_colors(prs),
        observed_fonts=extract_observed_fonts(prs),
    )


if __name__ == "__main__":
    # TODO: iterate config.SOURCE_DIR, call extract_deck_tokens for each
    # .pptx, marking config.PRIMARY_DECK as is_primary=True, and pass the
    # results into analyze_tokens.merge_deck_tokens().
    raise NotImplementedError
