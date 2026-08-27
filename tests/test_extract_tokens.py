"""Tests for design token extraction and merging.

Fixture decks are built in-memory with python-pptx rather than committed
as binary files, since python-pptx's default template gives a
deterministic theme to assert against.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pytest
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

import config
from analyze_tokens import merge_deck_tokens, write_tokens
from extract_tokens import (
    extract_all,
    extract_deck_tokens,
    extract_observed_colors,
    extract_observed_fonts,
    extract_theme_colors,
    extract_theme_fonts,
)
from models import ColorToken, DeckTokens, DesignTokens, FontToken


def _themed_deck() -> Presentation:
    """A deck with only theme formatting — python-pptx's default template."""
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Title"
    return prs


def _deck_with_explicit_run_formatting() -> Presentation:
    """A deck where a run overrides theme color/font, for fallback scanning."""
    prs = _themed_deck()
    run = prs.slides[0].shapes.title.text_frame.paragraphs[0].runs[0]
    run.font.color.rgb = RGBColor.from_string("FF00AA")
    run.font.name = "Georgia"
    return prs


def test_models_import():
    assert ColorToken(hex="#000000").hex == "#000000"
    assert FontToken(name="Arial", role="body").role == "body"
    assert DesignTokens(palette=[], type_scale=[], generated_from=[]).palette == []


def test_extract_theme_colors_reads_clr_scheme():
    colors = {token.hex for token in extract_theme_colors(_themed_deck())}
    assert "#4F81BD" in colors  # accent1 in python-pptx's default template
    assert "#FFFFFF" in colors  # lt1


def test_extract_theme_fonts_reads_font_scheme():
    fonts = extract_theme_fonts(_themed_deck())
    roles = {token.role: token.name for token in fonts}
    assert roles == {"heading": "Calibri", "body": "Calibri"}


def test_extract_observed_colors_and_fonts_scan_runs():
    prs = _deck_with_explicit_run_formatting()
    colors = extract_observed_colors(prs)
    fonts = extract_observed_fonts(prs)
    assert any(token.hex == "#FF00AA" for token in colors)
    assert any(token.name == "Georgia" and token.role == "heading" for token in fonts)


def test_extract_observed_fonts_uses_size_for_role_without_title_placeholder():
    """Many real decks style headings via text boxes, not title placeholders."""
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout, no title
    assert slide.shapes.title is None

    heading_box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    heading_run = heading_box.text_frame.paragraphs[0].add_run()
    heading_run.text = "Headline"
    heading_run.font.size = Pt(32)
    heading_run.font.name = "Archivo"

    body_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(4), Inches(1))
    body_run = body_box.text_frame.paragraphs[0].add_run()
    body_run.text = "Body copy"
    body_run.font.size = Pt(14)
    body_run.font.name = "IBM Plex Sans"

    fonts = {(t.name, t.role) for t in extract_observed_fonts(prs)}
    assert ("Archivo", "heading") in fonts
    assert ("IBM Plex Sans", "body") in fonts


def test_extract_deck_tokens_tags_source_decks(tmp_path):
    deck_path = tmp_path / "deck.pptx"
    _themed_deck().save(deck_path)

    deck_tokens = extract_deck_tokens(deck_path, is_primary=True)

    assert deck_tokens.deck_name == "deck.pptx"
    assert deck_tokens.is_primary is True
    assert all(
        token.source_decks == ["deck.pptx"] for token in deck_tokens.theme_colors
    )


def test_merge_deck_tokens_weights_primary_deck_higher():
    primary = DeckTokens(
        deck_name="primary.pptx",
        is_primary=True,
        theme_colors=[ColorToken(hex="#111111", frequency=1)],
        theme_fonts=[],
        observed_colors=[],
        observed_fonts=[],
    )
    other = DeckTokens(
        deck_name="other.pptx",
        is_primary=False,
        theme_colors=[
            ColorToken(hex="#111111", frequency=1),
            ColorToken(hex="#222222", frequency=1),
        ],
        theme_fonts=[],
        observed_colors=[],
        observed_fonts=[],
    )

    merged = merge_deck_tokens([primary, other])

    by_hex = {token.hex: token for token in merged.palette}
    # primary weighted 3x (default PRIMARY_WEIGHT) + 1 from other = 4
    assert by_hex["#111111"].frequency == 4
    assert by_hex["#222222"].frequency == 1
    assert merged.palette[0].hex == "#111111"  # sorted by frequency, descending
    assert merged.generated_from == ["primary.pptx", "other.pptx"]


def test_merge_deck_tokens_falls_back_to_theme_when_no_observed():
    deck = DeckTokens(
        deck_name="images-only.pptx",
        is_primary=False,
        theme_colors=[ColorToken(hex="#ABCDEF", frequency=2)],
        theme_fonts=[FontToken(name="Georgia", role="body", frequency=2)],
        observed_colors=[],
        observed_fonts=[],
    )

    merged = merge_deck_tokens([deck])

    assert merged.palette[0].hex == "#ABCDEF"
    assert merged.type_scale[0].name == "Georgia"


def test_merge_deck_tokens_prefers_observed_over_theme():
    """Direct run formatting is the real design; theme is often an unused default."""
    deck = DeckTokens(
        deck_name="deck.pptx",
        is_primary=False,
        theme_colors=[ColorToken(hex="#4472C4", frequency=1)],
        theme_fonts=[FontToken(name="Calibri", role="body", frequency=1)],
        observed_colors=[ColorToken(hex="#044154", frequency=5)],
        observed_fonts=[FontToken(name="IBM Plex Sans", role="body", frequency=5)],
    )

    merged = merge_deck_tokens([deck])

    assert [t.hex for t in merged.palette] == ["#044154"]
    assert [t.name for t in merged.type_scale] == ["IBM Plex Sans"]


def test_write_tokens_preserves_curated_sections_across_reruns(tmp_path, monkeypatch):
    output_dir = tmp_path / "design-system"
    monkeypatch.setattr(config, "OUTPUT_DIR", output_dir)

    curated = DesignTokens(
        palette=[ColorToken(hex="#111111", frequency=1)],
        type_scale=[],
        generated_from=["v1.pptx"],
        type_roles={"heading": "Archivo"},
        backgrounds={"cover_section": "#FFFFFF"},
        stats_slide={"background": "#F2F4F5"},
    )
    write_tokens(curated)

    # A later pipeline re-run (e.g. after adding more source decks) builds
    # a fresh DesignTokens with no knowledge of the curated sections.
    rerun = DesignTokens(
        palette=[ColorToken(hex="#222222", frequency=1)],
        type_scale=[],
        generated_from=["v1.pptx", "v2.pptx"],
    )
    write_tokens(rerun)

    written = json.loads((output_dir / "tokens.json").read_text())
    assert written["generated_from"] == ["v1.pptx", "v2.pptx"]
    assert written["palette"][0]["hex"] == "#222222"
    assert written["type_roles"] == {"heading": "Archivo"}
    assert written["backgrounds"] == {"cover_section": "#FFFFFF"}
    assert written["stats_slide"] == {"background": "#F2F4F5"}


def test_extract_all_raises_without_source_decks(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SOURCE_DIR", tmp_path)

    with pytest.raises(FileNotFoundError):
        extract_all()


def test_end_to_end_pipeline_writes_tokens_json(tmp_path, monkeypatch):
    source_dir = tmp_path / "source"
    output_dir = tmp_path / "design-system"
    source_dir.mkdir()
    _themed_deck().save(source_dir / "primary.pptx")
    _deck_with_explicit_run_formatting().save(source_dir / "secondary.pptx")

    monkeypatch.setattr(config, "SOURCE_DIR", source_dir)
    monkeypatch.setattr(config, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(config, "PRIMARY_DECK", "primary.pptx")

    deck_tokens = extract_all()
    design_tokens = merge_deck_tokens(deck_tokens)
    write_tokens(design_tokens)

    out_path = output_dir / "tokens.json"
    assert out_path.exists()
    written = json.loads(out_path.read_text())
    assert written["generated_from"] == ["primary.pptx", "secondary.pptx"]
    assert any(c["hex"] == "#4F81BD" for c in written["palette"])
