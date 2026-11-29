# Design System

Status: applied (29 Nov 2026). Classic dashboard: light-green glass, Space Grotesk + Inter. Cropwise World: soil-survey look (salt-white, Vertisol brown, ochre, sodic lilac, sea grey-teal; Archivo + IBM Plex Mono). Farmer page: paper on salt-white, Anek Gujarati / Anek Devanagari, big buttons. All three share the accent green `#2E7D32`. Log changes in DECISIONS.md.

## 1. Direction
- Style: calm, data-first, field-report feel. Minimal.
- Principles: **honesty over polish** (show ranges and gaps), **one idea per panel**, **farmer page = big and simple**.

## 2. Colors (CSS tokens in each page template)
| Token | Hex | Use |
| ----- | --- | --- |
| primary | `#2E7D32` | green crop: buttons, highlights |
| saline | `#E0B040` | saline layers / bars |
| sodic | `#7B5EA7` | sodic layers / bars |
| background | `#FFFFFF` | |
| surface | `#F5F5F0` | cards |
| text | `#1F2421` | |
| muted | `#6B6F6A` | captions, sources |
| warning | `#C77700` | grade C/D, sensitive-crop warnings |
| error | `#B3261E` | errors |

Map choropleth: use a single sequential scale (light to dark) per layer. Don't use a rainbow scale.

## 3. Evidence grade badges
| Grade | Label | Color |
| ----- | ----- | ----- |
| A | Strong: multi-year trial, same zone | `#2E7D32` |
| B | Moderate: trial or official record, similar zone | `#6A9F3A` |
| C | Weak: review / secondary / news | `#C77700` |
| D | Insufficient data | `#9E9E9E`, with text "insufficient data" |

Always pair the color with text. Never rely on color alone.

## 4. Uncertainty display
- Net return: show **P50 as the main figure with a P10–P90 bar**, never P50 alone.
- Probability of loss as a percentage plus words: under 10% "unlikely", 10–40% "possible", over 40% "likely". (These cut-offs are our own wording choice; state that in the tooltip.)
- Areas: show a range when sources disagree, for example "2.1–2.23 Mha (4 sources)".

## 5. Typography
Classic: Space Grotesk (headings) + Inter. World: Archivo (condensed labels) + IBM Plex Mono (readings). Farmer page: Anek Gujarati / Anek Devanagari, body 18px+, buttons 56px+ tall, fallbacks "Noto Sans Gujarati" / "Noto Sans Devanagari".

## 6. Components
- KPI tile: value, unit, source link in muted text.
- Crop row: name · variety · return bar · loss % · nutrition · grade badge · source.
- Caveat box: warning color, plain sentences.
- Farmer page: one big mic button, menu buttons in a 2-column grid, read-back card with Yes / Change.

## 7. Charts (Plotly)
- Stacked bar: saline + sodic by district, sorted descending.
- Yield curve: line with the user's ECe range shaded.
- Return histogram with P10/P50/P90 lines.
- Every chart caption names its source.

## 8. Responsive
The dashboard is desktop first. The farmer page must work on a phone (most farmers use mobile).

## 9. Accessibility
Contrast AA, text labels on every badge, keyboard-usable controls, `aria`/alt text on the mic button.
