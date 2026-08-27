# Presentation Specialist — claude.md

## Mission

Presentation Specialist turns a batch of existing PowerPoint decks into a
codified, reusable design system — colors, fonts, layout patterns, and
supporting brand imagery — so every new presentation built in Claude Design
follows a consistent brand automatically, instead of eyeballing old decks
each time.

The end deliverable of any presentation built with this system is a
PowerPoint (`.pptx`) file.

## Success Criteria

- Feed in a mix of old `.pptx` decks (with one recent deck marked as the
  primary/reference source) and get back:
  1. `design-system/tokens.json` — unified color palette, type scale, and
     layout tokens
  2. `design-system/style-guide.md` — human-readable style guide
  3. `design-system/reference-canvas.dc.html` — a reference Claude Design
     artboard showing the palette/type/imagery in use
  4. A small library of generated brand images (icons, background
     textures, chart/diagram styling) in `assets/generated/`
- A new Claude Design canvas built from `design-system/` visually matches
  the source decks without manual re-picking of colors/fonts.
- The token-extraction step is fast — this is a performance-first tool,
  not a batch job you kick off and forget.
- **Primary measure of done:** new decks consistently reuse the same
  design tokens automatically, without redoing the analysis each time.

## Tech Decisions + Rationale

| Decision | Rationale |
|---|---|
| **Python + `python-pptx`** for deck parsing/analysis | `python-pptx` gives direct access to theme colors, fonts, and slide-master layout data inside `.pptx` XML — no format conversion needed. |
| **Plain Python for color/font aggregation** (no ML/CV needed) | Inputs are structured `.pptx` files, not screenshots — theme and run-level font/color data can be read directly, so statistical aggregation (frequency-weighted, with the primary source weighted higher) is sufficient. |
| **HTML/CSS for the reference artboard** | Matches Claude Design's `.dc.html` artboard format directly — no separate rendering pipeline needed. |
| **No server, no deployment** | Runs ad hoc inside Claude Code / Claude Design web sessions. There is no persistent service, so no Docker/CI is needed. |
| **Images generated inline by Claude**, not a third-party image API | Keeps the tool dependency-free and keeps generation interactive (you can react to and refine outputs in the same session). |
| **GitHub repo, no CI/CD** | Solo project; version control is for history/reuse across sessions, not automated pipelines. |

## Constraints & Risks

- **Performance is the priority constraint.** Deck parsing and token
  aggregation must stay fast (seconds, not minutes) for a handful of
  decks — avoid heavyweight dependencies (no CV/image-diffing pipelines).
- **Inconsistent source decks.** Old decks likely have different themes.
  Mitigation: analyze all decks together, weight the primary/reference
  deck's tokens higher, and treat the result as a *draft* the user
  refines interactively (explicit like/dislike feedback loop), not a
  final answer.
- **Decks with no explicit theme** (default template, ad hoc formatting)
  will yield sparse theme data. Mitigation: fall back to scanning
  run-level font/color usage across shapes and text runs, not just the
  theme XML.
- **Design tokens → pptx theme mapping is lossy.** Claude Design produces
  HTML/CSS artboards; the real deliverable is `.pptx`. The tokens format
  must stay simple enough (hex colors, font names, spacing scale) to
  translate cleanly into a python-pptx theme / slide master when a deck
  is finally exported, via the existing `pptx` skill.
- **No secrets/credentials required today** — everything runs locally
  within a Claude session. `.env.example` is scaffolded for future
  reuse only if an external service (e.g. a hosted image API) is added
  later.

## Next Steps

- [x] Drop 3–5 source `.pptx` decks into `decks/source/` (mark the most
      recent one as primary — see `src/config.py`) — one primary deck
      dropped so far (`Day_1_Presentation_Redesign_20260827_Light.pptx`);
      more decks can still be added for a broader merge
- [x] Implement `src/extract_tokens.py`: pull theme colors/fonts + observed
      run-level colors/fonts per deck
- [x] Implement `src/analyze_tokens.py`: merge per-deck extractions into a
      single weighted palette + type scale
- [x] Run the extraction, review `design-system/tokens.json`, and give
      explicit like/dislike feedback to refine it — refined toward an
      institutional/CINEA register per feedback (light backgrounds,
      unified type roles, sober stats treatment)
- [x] Generate the first batch of brand images (icons/textures/chart
      styling) into `assets/generated/` — 6 icons, 1 wave/ripple
      texture, 1 categorical chart color sequence
- [x] Build `design-system/reference-canvas.dc.html` from the finalized
      tokens
- [x] Write `design-system/style-guide.md` summarizing the system
- [ ] Use `design-system/` as the input brief for the next Claude Design
      session; export the finished canvas to `.pptx` via the `pptx` skill
