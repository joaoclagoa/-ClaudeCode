# Architecture — Presentation Specialist

## Overview

This is a **toolkit invoked ad hoc inside Claude Code / Claude Design
sessions**, not a deployed service. There is no server, no database, no
CI/CD. Each run reads source `.pptx` files from disk, produces a design
system on disk, and commits it to the repo for reuse across future
sessions.

## System Diagram

```mermaid
flowchart LR
    subgraph Input
        A[decks/source/*.pptx<br/>mix of old decks]
        B[decks/source/primary.pptx<br/>current reference deck]
    end

    subgraph Extraction["src/extract_tokens.py"]
        C[Per-deck theme colors]
        D[Per-deck theme fonts]
        E[Run-level color/font<br/>fallback scan]
    end

    subgraph Analysis["src/analyze_tokens.py"]
        F[Frequency-weighted merge<br/>primary deck weighted higher]
    end

    subgraph Refine["Interactive session"]
        G[User: likes / dislikes]
    end

    subgraph Output["design-system/"]
        H[tokens.json]
        I[style-guide.md]
        J[reference-canvas.dc.html]
    end

    subgraph Images["assets/generated/"]
        K[Icons / pictograms]
        L[Background textures]
        M[Chart/diagram styling]
    end

    A --> C & D & E
    B --> C & D & E
    C & D & E --> F
    F --> G
    G -->|adjust weights/picks| F
    F --> H
    H --> I
    H --> J
    G --> K & L & M

    H -.->|feeds| N[Claude Design canvas<br/>new presentation]
    I -.->|feeds| N
    J -.->|feeds| N
    K & L & M -.->|feeds| N
    N -->|pptx skill export| O[Final .pptx deck]
```

## Data Flows

1. **Extraction** — `extract_tokens.py` opens each `.pptx` in
   `decks/source/` with `python-pptx`, reading:
   - Theme XML: theme color scheme, major/minor fonts
   - Fallback: per-shape/per-run font names and RGB colors, for decks
     without a clean theme
   Output: one raw token record per deck.

2. **Analysis** — `analyze_tokens.py` merges the per-deck records into a
   single palette and type scale using frequency counts, with the deck
   marked `is_primary` in `src/config.py` weighted higher than the rest.
   Output: `design-system/tokens.json` (draft).

3. **Refinement (interactive, in-session)** — the user reacts to the
   draft tokens ("keep this blue, drop that font"); the session adjusts
   `tokens.json` directly rather than re-running the whole pipeline.

4. **Image generation (interactive, in-session)** — Claude generates
   icons/textures/chart styling consistent with the finalized tokens,
   saved into `assets/generated/` as a reusable library (generated once,
   reused across future decks — not regenerated per-presentation).

5. **Style guide + reference artboard** — once tokens are finalized,
   `design-system/style-guide.md` (human-readable) and
   `design-system/reference-canvas.dc.html` (visual, Claude
   Design-native) are produced from `tokens.json`.

6. **Consumption** — a later Claude Design session uses
   `design-system/` + `assets/generated/` as its brand brief when
   building a new presentation canvas. The finished canvas is exported to
   `.pptx` using the existing `pptx` skill — this repo does not
   reimplement pptx export.

## Component Relationships

- `src/extract_tokens.py` and `src/analyze_tokens.py` are independent,
  composable steps (extraction has no knowledge of merging strategy).
- `src/models.py` defines the shared data shapes (`ColorToken`,
  `FontToken`, `DesignTokens`) both steps and the tests use.
- `src/config.py` holds the one piece of run-specific state: which deck
  in `decks/source/` is the primary/reference deck, and merge weights.
- `design-system/` is the **only** durable output consumed downstream —
  everything under `decks/source/` and intermediate extraction data is
  disposable input.

## Deployment Model

None. This is source-controlled scripts + generated artifacts, run
manually inside a Claude Code/Claude Design web session:

```
Claude web session
   └─ runs src/extract_tokens.py + src/analyze_tokens.py against decks/source/
   └─ generates images inline into assets/generated/
   └─ writes design-system/*
   └─ commits results to GitHub (this repo)

Later Claude Design session
   └─ reads design-system/ + assets/generated/ as brand input
   └─ builds new canvas
   └─ exports via `pptx` skill → final .pptx
```
