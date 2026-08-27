"""Extract raw design tokens from a single .pptx deck.

Reads both the theme's color/font scheme and the actually-applied
shape/run-level colors and fonts; analyze_tokens.py prefers the observed
values, since many decks leave the theme at its unused template default
and set every color/font directly. See ARCHITECTURE.md > Data Flows >
Extraction.
"""

from collections import Counter
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.dml import MSO_COLOR_TYPE

import analyze_tokens
import config
from models import ColorToken, DeckTokens, FontToken

_THEME_REL_TYPE = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
)
_NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
_CLR_SCHEME_TAGS = [
    "dk1",
    "lt1",
    "dk2",
    "lt2",
    "accent1",
    "accent2",
    "accent3",
    "accent4",
    "accent5",
    "accent6",
]

# Real-world decks (esp. ones authored outside PowerPoint's theme system)
# often leave the theme's color/font scheme at its unused template default
# and set every color/font directly on runs instead. A run's explicit size
# is a simple, reliable signal for heading vs. body role when there's no
# title placeholder to ask.
_HEADING_SIZE_PT_THRESHOLD = 24


def _theme_xml(prs: Presentation) -> etree._Element:
    theme_part = prs.slide_masters[0].part.part_related_by(_THEME_REL_TYPE)
    return etree.fromstring(theme_part.blob)


def _clr_value(clr_el) -> str | None:
    srgb = clr_el.find("a:srgbClr", _NS)
    if srgb is not None:
        return srgb.get("val")
    sys_clr = clr_el.find("a:sysClr", _NS)
    if sys_clr is not None:
        return sys_clr.get("lastClr")
    return None


def extract_theme_colors(prs: Presentation) -> list[ColorToken]:
    scheme = _theme_xml(prs).find(".//a:clrScheme", _NS)
    if scheme is None:
        return []
    tokens = []
    for tag in _CLR_SCHEME_TAGS:
        el = scheme.find(f"a:{tag}", _NS)
        val = _clr_value(el) if el is not None else None
        if val:
            tokens.append(ColorToken(hex=f"#{val.upper()}", frequency=1))
    return tokens


def extract_theme_fonts(prs: Presentation) -> list[FontToken]:
    scheme = _theme_xml(prs).find(".//a:fontScheme", _NS)
    if scheme is None:
        return []
    tokens = []
    for tag, role in (("majorFont", "heading"), ("minorFont", "body")):
        latin = scheme.find(f"a:{tag}/a:latin", _NS)
        name = latin.get("typeface") if latin is not None else None
        if name:
            tokens.append(FontToken(name=name, role=role, frequency=1))
    return tokens


def _iter_runs(prs: Presentation):
    """Yield (run, is_heading) for every text run in every slide."""
    for slide in prs.slides:
        title = slide.shapes.title
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            is_title_shape = title is not None and shape == title
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    if not run.text.strip():
                        continue
                    is_heading = is_title_shape or (
                        run.font.size is not None
                        and run.font.size.pt >= _HEADING_SIZE_PT_THRESHOLD
                    )
                    yield run, is_heading


def extract_observed_colors(prs: Presentation) -> list[ColorToken]:
    counts: Counter[str] = Counter()
    for run, _ in _iter_runs(prs):
        color = run.font.color
        if color.type == MSO_COLOR_TYPE.RGB:
            counts[f"#{color.rgb}"] += 1
    return [ColorToken(hex=hex_val, frequency=n) for hex_val, n in counts.items()]


def extract_observed_fonts(prs: Presentation) -> list[FontToken]:
    counts: Counter[tuple[str, str]] = Counter()
    for run, is_heading in _iter_runs(prs):
        name = run.font.name
        if name:
            counts[(name, "heading" if is_heading else "body")] += 1
    return [
        FontToken(name=name, role=role, frequency=n)
        for (name, role), n in counts.items()
    ]


def extract_deck_tokens(deck_path: Path, is_primary: bool) -> DeckTokens:
    prs = Presentation(deck_path)
    deck_tokens = DeckTokens(
        deck_name=deck_path.name,
        is_primary=is_primary,
        theme_colors=extract_theme_colors(prs),
        theme_fonts=extract_theme_fonts(prs),
        observed_colors=extract_observed_colors(prs),
        observed_fonts=extract_observed_fonts(prs),
    )
    for tokens in (
        deck_tokens.theme_colors,
        deck_tokens.theme_fonts,
        deck_tokens.observed_colors,
        deck_tokens.observed_fonts,
    ):
        for token in tokens:
            token.source_decks = [deck_path.name]
    return deck_tokens


def extract_all() -> list[DeckTokens]:
    deck_paths = sorted(config.SOURCE_DIR.glob("*.pptx"))
    if not deck_paths:
        raise FileNotFoundError(
            f"No .pptx decks found in {config.SOURCE_DIR}. "
            "Drop source decks there before running extraction."
        )
    return [
        extract_deck_tokens(path, is_primary=(path.name == config.PRIMARY_DECK))
        for path in deck_paths
    ]


if __name__ == "__main__":
    all_deck_tokens = extract_all()
    design_tokens = analyze_tokens.merge_deck_tokens(all_deck_tokens)
    analyze_tokens.write_tokens(design_tokens)
    print(f"Wrote {config.OUTPUT_DIR / 'tokens.json'}")
