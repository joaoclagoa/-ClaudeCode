"""Run configuration for a design-token extraction pass.

Edit PRIMARY_DECK before each run to point at the current reference deck
(see claude.md > Next Steps). The primary deck's tokens are weighted
higher than the rest of decks/source/ during analysis.
"""

from pathlib import Path

SOURCE_DIR = Path("decks/source")
OUTPUT_DIR = Path("design-system")
ASSETS_DIR = Path("assets/generated")

# TODO: set to the filename (relative to SOURCE_DIR) of the current
# reference deck, e.g. "2026-08-current-project.pptx"
PRIMARY_DECK: str | None = None

# How much more heavily the primary deck's tokens count vs. every other
# deck in SOURCE_DIR when merging (see src/analyze_tokens.py).
PRIMARY_WEIGHT = 3
