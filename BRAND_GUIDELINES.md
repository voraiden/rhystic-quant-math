# Rhystic brand guidelines

The visual authority for Rhystic Math and future Rhystic projects.

## Emblem
- Source: `assets/brand/rhystic-emblem.png` (official white orbital emblem, 1254×1254, transparent).
- Scale proportionally. Never redraw, recolor, rotate, crop, outline or add effects, and never substitute another mark.
- Dark backgrounds only, since the emblem is white.
- Keep clear space of at least one eighth of its width. Minimum size 48 px.

## Color

| Name | Hex | Use |
|---|---|---|
| Midnight | `#080B12` | Page and graphic background |
| Graphite | `#181B20` | Panels |
| Deep Blue | `#15294A` | Borders, orbital lines, emphasis fills |
| Orbital Blue | `#638DDF` | Accents, links in graphics, arrows |
| Silver | `#C4CCD8` | Secondary text |
| Platinum | `#F1F4F9` | Headings and primary text |

No other colors. No teal or green.

## Typography
- **Inter** for headings and prose.
- **JetBrains Mono** for code and technical labels.
- **Wordmark:** RHYSTIC in Inter Light, tracking 0.34 em; MATH in JetBrains Mono, tracking 0.7 em, between two Orbital Blue rules.

## Orbital geometry
Thin concentric ellipses, rotated −18°, in Deep Blue. One per composition, behind content.

## Voice
Precise and calm. State assumptions and limits. No profit claims, hype, cryptocurrency imagery or invented credentials.

## Templates
| Asset | File |
|---|---|
| README hero | `assets/brand/hero.svg` |
| Social preview | `assets/brand/social-preview.png` (1280×640) |
| Wordmark | `assets/brand/wordmark.svg` |
| Division headers | `assets/brand/divisions/` |
| Diagrams | `assets/brand/diagrams/` |
| Publication cover | `assets/brand/templates/publication-cover.svg` |
| Plot style | `brand/rhystic.mplstyle`, demonstrated by `scripts/plot_template.py` |

Regenerate graphics with `python scripts/generate_brand.py FONT_DIR`. Plots use Inter and JetBrains Mono when installed and fall back to DejaVu otherwise. Inspect every rendered graphic before committing it.
