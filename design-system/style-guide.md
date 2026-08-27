# Style Guide

Generated from `tokens.json`, extracted from
`Day_1_Presentation_Redesign_20260827_Light.pptx`, then refined toward an
institutional, photography-forward, scientifically credible register for
LIFE IP AZORES NATURA — sitting comfortably next to lifeazoresnatura.eu
(light backgrounds, restrained type, EU-blue institutional feel) and
CINEA/EC deliverable templates (Calibri/Arial, light backgrounds).

**Not covered here, handled manually:** EU emblem, LIFE logo, Natura 2000
logo, and funding-attribution/compliance text.

## Color Palette

All hex values below are unchanged from the raw extraction in
`tokens.json` > `palette` — no colors were added or altered. What changed
is *how* they're assigned to roles (background vs. text vs. accent).

| Color | Hex | Extracted freq. | Role |
|---|---|---|---|
| Charcoal | `#2B3033` | 126 | Primary text on light backgrounds (previously the dominant dark background field) |
| Dark Teal | `#044154` | 51 | Accent — eyebrow labels, icon fills, stats numerals |
| Teal | `#3E8DA8` | 39 | Accent — icon fills, rules/dividers |
| Slate | `#565E63` | 21 | Secondary/muted text, stats numerals |
| Off-White | `#F2F4F5` | 15 | Muted-light background (stats slide) |
| Green | `#3F8F6B` | 15 | Accent (icons, small highlights) |
| Rust | `#C4553D` | 12 | Accent (icons, small highlights) |
| Gold | `#F2B45C` | 6 | Small accent only — see contrast note below |
| Navy | `#022C3A` | 6 | Reserve dark accent |
| Pale Blue | `#A9C4CE` | 3 | Small accent only — see contrast note below |
| Deep Green | `#2F7355` | 3 | Stats numerals, dark-on-light accents |
| Deep Rust | `#A63D28` | 3 | Stats numerals, dark-on-light accents |

**Contrast note (no hex changes made):** Gold (`#F2B45C`) and Pale Blue
(`#A9C4CE`) are light/mid-tone and were used at full size on a dark field
in the earlier draft. On the new light backgrounds they don't have enough
contrast to work as large text, so they're restricted to small
accents (icon fills, swatch chips, dots) where a filled shape — not thin
text strokes — carries the color. Large text and stats numerals draw only
from the four colors dark enough to read on white/off-white: Charcoal,
Dark Teal, Deep Green, Deep Rust, and Slate.

**Backgrounds** (`tokens.json` > `backgrounds`):

| Slide type | Background |
|---|---|
| Cover / section (title, closing) | `#FFFFFF` |
| Content (type specimen, palette) | `#FFFFFF` |
| Stats / metrics | `#F2F4F5` (muted-light) |

## Typography

Three roles, two type families (`tokens.json` > `type_roles`):

| Role | Typeface | Used for |
|---|---|---|
| Heading | **Archivo** (Bold) | Slide titles, big display statements |
| Body | **IBM Plex Sans** (Regular) | Paragraph text, descriptions |
| Labels / data | **IBM Plex Sans Medium** | Uppercase eyebrow labels, data callouts, captions |

IBM Plex Mono (105 runs in the source deck) is no longer an active role —
replaced by IBM Plex Sans Medium so labels/data run on the same family as
body text instead of a third, unrelated typeface. It stays in
`tokens.json` > `type_scale` as a historical extraction fact; it isn't
used by anything in `type_roles`.

Distinguish the labels/data role from body text via **weight + treatment**
(uppercase, letter-spacing, smaller size), not a different family — this
is what keeps the deck reading as "one voice" rather than a tech-pitch
mix of a display grotesque, a humanist sans, and a monospace.

## Cover / Section Slides

Previously: dark charcoal/near-black field, bold white display type,
colored dot bullets. Now:

- **Background:** white (`#FFFFFF`) is the default, not charcoal.
- **Text:** Charcoal (`#2B3033`) for the title, Slate (`#565E63`) for the
  support line — dark-on-light instead of white-on-dark.
- **Accent color moves from field to detail:** the icon-in-circle, the
  eyebrow label, and a short rule beneath it (not a full-width band) now
  carry Dark Teal / Teal. The palette preview dots stay as a content
  element, unchanged in kind.
- **Layout is unchanged** — icon-in-circle + eyebrow label + big title +
  support line is still the structure; only the color/contrast direction
  reversed.
- **Photography:** a clearly labeled placeholder band runs along the
  bottom edge of the cover and closing slides (hatched pattern, "PHOTO
  PLACEHOLDER" caption) for a marine/coastal Azores nature image to be
  dropped in later. It doesn't displace or resize the existing text
  block — added, not restructured.

## Stats / Metrics Slide

Previously: dark teal field, four saturated 66pt numerals, dark caption
box — a "startup metrics" register. Now (`tokens.json` > `stats_slide`):

- **Background:** Off-White (`#F2F4F5`), muted-light rather than a dark
  saturated field.
- **Numerals:** Archivo Bold, reduced from 66pt to **46pt**, using only
  the four dark/muted palette colors (Dark Teal, Deep Green, Deep Rust,
  Slate) instead of the brighter Gold/Pale Blue — reads as a sober
  reporting figure (species counts, hectares, budget lines) rather than a
  growth-metric callout.
- **Labels:** IBM Plex Sans Medium, uppercase, small — same
  labels/data role as everywhere else in the deck.
- **Caption box:** white card, same treatment as the type-specimen and
  palette cards, instead of a dark navy panel.
- **Structure is unchanged** — one number, one label, per column, plus a
  supporting caption box underneath.

## Imagery

See `assets/generated/` for the icon/texture/chart-styling library
(not yet populated). The cover-slide photography placeholder above marks
where the first real image should land once supplied.
