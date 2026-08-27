# Generated Brand Assets

First batch, generated from `design-system/tokens.json` for the LIFE IP
Azores Natura institutional register (see `design-system/style-guide.md`).
All SVG, `currentColor`/`fill`-driven so they recolor cleanly against the
palette — no raster export step needed for use in HTML/Claude Design;
convert to PNG only if a specific `.pptx` embed needs it.

## icons/

Six outline icons (24×24 viewBox, 1.75 stroke, round caps/joins — one
consistent style, no emoji/dingbats) covering the recurring content types
in a conservation-project deliverable:

| File | For |
|---|---|
| `icon-species.svg` | Biodiversity / species content |
| `icon-marine.svg` | Marine / coastal monitoring |
| `icon-site.svg` | Monitoring sites / locations |
| `icon-data.svg` | Monitoring data / results |
| `icon-budget.svg` | Budget / funding figures |
| `icon-report.svg` | Deliverables / reports |

Stroke is `currentColor` — set `color` (CSS) on the wrapping element to
Dark Teal, Teal, Deep Green, or Deep Rust per `tokens.json` > `palette`.
Match the icon-in-circle motif from `output/design-system-mockup.pptx`:
accent-colored circle, white icon, ~55% of the circle's diameter.

## textures/

`wave-ripple-tile.svg` — a subtle marine wave/ripple line texture (200×200,
tiles seamlessly left-to-right) for large light-background regions such as
behind a photo caption or a section divider. **Never as a primary
background** — keep stroke-opacity ≤ 0.25, as authored. `wave-ripple-swatch.svg`
is a rendered preview (Dark Teal on white) so the pattern can be seen
without tiling it yourself.

## charts/

`categorical-sequence.svg` — the recommended color order for charts and
diagrams, drawn only from already-extracted palette hexes (no new colors).
Swatches 1–4 (Dark Teal, Deep Green, Deep Rust, Slate) are dark enough to
lead a chart on a light background; Gold and Teal are 5th/6th-category
extensions only — see the contrast note in `design-system/style-guide.md`
for why Gold and Pale Blue don't carry large text or bar fills alone.
