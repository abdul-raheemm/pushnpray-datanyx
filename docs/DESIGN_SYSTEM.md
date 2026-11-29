# Design System

Status: applied (29 Nov 2026). Classic dashboard: light-green glass, Space Grotesk + Inter, accent `#2E7D32`. Cropwise World: soil-survey diorama in the team palette (§10; Archivo + IBM Plex Mono), accent `#2F6B3A`. Farmer page: paper on salt-white, Anek Gujarati / Anek Devanagari, big buttons, accent `#2E7D32`. Whether all three move to one accent is open (DECISIONS #32). Log changes in DECISIONS.md.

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
- Crop photos (DECISIONS #36): real, openly licensed photos only (never AI-generated), credited where shown or in a credits list on the same page; caption says it shows the species, not the variety. Farmer page: full-width 4:3 photo on Crop info cards, 64 px rounded thumbnails on advice cards; the drawing stays as the fallback.
- Community hall board (`hall.js`, both dashboards): dark header strip with a gold pin, a pale-gold "What to tell people" note, crop cards with 1–5 stars and four nutrient bars (per 100 g, scaled to the best crop on the board), "Grows here" mint tag vs "Not proven here" stone tag with a dashed card and grey bars. Styles use page tokens with fallbacks.

## 7. Charts (Plotly)
- Stacked bar: saline + sodic by district, sorted descending.
- Yield curve: line with the user's ECe range shaded.
- Return histogram with P10/P50/P90 lines.
- Every chart caption names its source.
- Every chart (and the World's driver bars) has a **question as its title** ("How much harvest survives the salt?", "What moves the profit most?") and a **one-line takeaway above it, computed from the live numbers**, never typed in (DECISIONS #29).
- Profit histogram: loss seasons red, profit seasons green; P10/P50/P90 lines labelled "bad year / typical / good year".
- Yield curve: dashed line at the crop's salt threshold; axes "% of normal harvest" and "saltier →".

## 7a. Plain words (explainability)
- Spell a term out where it appears: "Typical year profit (P50)" with "per hectare, per season" under it; "Bad year (P10)" with "1 season in 10 is worse"; "Chance of a loss" with "costs more than it earns".
- One short terms key per page (classic: banner; World: legend): ECe, sodic, P10/P50/P90, MSP, grades A–E, Mha / lakh ha / quintal.
- Scores say "/100, compared with the other crops listed".
- Prices: show ₹ per quintal (100 kg), the range most months fall in, MSP with the % gap ("typical price is 15% below MSP"), and cost to grow per hectare. A price built from an MSP band is labelled as an estimate.

## 8. Responsive
The dashboard is desktop first. The farmer page must work on a phone (most farmers use mobile).

## 9. Accessibility
Contrast AA, text labels on every badge, keyboard-usable controls, `aria`/alt text on the mic button. Wind, ripples and cloud motion in the World stop under `prefers-reduced-motion`.

## 10. Cropwise World palette and look (DECISIONS #31, #32)
| Token | Hex | Use |
| ----- | --- | --- |
| forest | `#1F3D2B` | brand bar only (cream text) |
| accent (crop green) | `#2F6B3A` | the one action colour: buttons, active tab, selection ring, profit figure |
| leaf | `#5FAE5A` | logo sprout, profit card line; plants use `#4C9A4E` (leaf deepened, reads right when shaded) |
| brackish / teal-deep | `#4E8481` / `#2F5E5C` | sea, ponds, water sheet, mandi roof, glass, land card line, info chips |
| wheat | `#D9B550` (text `#8A6A12`) | wheat crop, caution, loss card line, low-end driver bars |
| terracotta | `#B5543A` | only real losses: loss flags, loss > 40%, Suaeda plants |
| loam | `#4A3326` | soil profile, stake poles, bark |
| cream / stone / page | `#FAF7F0` / `#E6DFD0` / `#EDE7D9` | panels / buildings / background haze |
| tints | mint `#E9F3E4`, teal `#D6E6E3`, wheat `#F4E7BE`, terracotta `#F2D9CF` | chip backgrounds with same-hue dark text |
| sodic | `#8E86A0` | kept lilac (not in the proposal): sodic must read differently from saline |
| salt crust | `#EFEBE1` | kept near-white: the brightest thing on the block |

Summary cards carry a 3 px inset top line (teal = land, leaf = profit, gold = risk). The loss figure is green under 10%, gold 10–40%, terracotta over 40% (§4 bands).

Look, all built in code: AgX tone mapping; ambient occlusion + light tilt-shift on desktop (auto-off on slow GPUs and phones); bevelled boxes; plants offset, leaning and sized 0.85–1.15 around a mean of 1 (height still = yield); wind sway, rippled water sheet, drifting cloud shadows. Labels show a one-line name and open on hover (DECISIONS #30).
