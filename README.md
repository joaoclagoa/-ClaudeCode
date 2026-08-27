# Presentation Specialist

Turns a batch of existing PowerPoint decks into a codified, reusable
design system (colors, fonts, layout, and generated brand imagery), so
new presentations built in Claude Design automatically stay on-brand.

See [`claude.md`](claude.md) for mission/success criteria and
[`ARCHITECTURE.md`](ARCHITECTURE.md) for how the pieces fit together.

## How this is used

This is not a deployed app — it's a toolkit you run **inside a Claude
Code / Claude Design web session**. There's no server to start.

## Setup

```bash
pip install -r requirements.txt
```

No environment variables/secrets are required today (see
`.env.example` for why it's there anyway).

## Usage

1. Drop your source decks into `decks/source/` (a mix of old decks is
   fine). Pick the most recent/most representative one and set it as
   `PRIMARY_DECK` in `src/config.py` — it's weighted higher during
   analysis.

2. Ask Claude, in this session, to run the extraction + analysis
   pipeline:

   ```bash
   python src/extract_tokens.py
   ```

   This writes a draft `design-system/tokens.json`.

3. Review the draft with Claude — tell it what you like/don't like
   (colors to keep, fonts to drop, etc.). Claude adjusts `tokens.json`
   directly based on your feedback.

4. Ask Claude to generate the supporting brand imagery (icons,
   background textures, chart/diagram styling) into
   `assets/generated/`.

5. Once tokens are finalized, ask Claude to fill in
   `design-system/style-guide.md` and
   `design-system/reference-canvas.dc.html` from `tokens.json`.

6. Commit `design-system/` and `assets/generated/` — that's the
   reusable design system for future work.

7. In a later Claude Design session, point Claude at `design-system/`
   and `assets/generated/` as the brand brief for a new presentation.
   Export the finished canvas to `.pptx` using the `pptx` skill.

## Project layout

```
claude.md                    mission, success criteria, tech decisions
ARCHITECTURE.md              system diagram, data flow, deployment model
src/
  config.py                  which deck is primary + merge weights
  models.py                  shared token data shapes
  extract_tokens.py          per-deck theme/color/font extraction
  analyze_tokens.py          weighted merge into final tokens.json
decks/source/                drop input .pptx decks here (gitignored)
design-system/
  tokens.json                canonical design tokens (output)
  style-guide.md              human-readable style guide (output)
  reference-canvas.dc.html    Claude Design reference artboard (output)
assets/generated/            generated icons/textures/chart styling
output/                      review decks (e.g. token mockups) for visual sign-off
tests/
  test_extract_tokens.py     smoke test
```

## Tests

```bash
pytest
```
