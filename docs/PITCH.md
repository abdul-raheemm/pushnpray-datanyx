# Cropwise: pitch notes for the judges

Last updated: 29 Nov 2026. Speaker notes, not slides. Every number below has its source in brackets; anything that is
our own arithmetic or a target says so. Don't say a number on stage that is not on this page.

## Live links
| What | Link |
| ---- | ---- |
| Farmer page (phone, voice: Gujarati / Hindi / English) | https://cropwise-farmer.sydraheem01.workers.dev/ |
| Classic dashboard (department / researcher) | https://cropwise-farmer.sydraheem01.workers.dev/dashboard/ |
| 3D World (salt-land survey) | https://cropwise-farmer.sydraheem01.workers.dev/world/ |

AI features (Ask Cropwise, district brief, why-this-rank) work on these Worker links, not on the claude.ai preview links.

---

## 1. One line
**Cropwise turns salt-affected farmland into a crop decision a farmer can hear in Gujarati, with the money range, the risk
and the food value, and the same engine gives departments and nutrition programmes a district-level view.**

## 2. The problem (30 seconds)
- India has **6.73 million ha** of salt-affected land; **Gujarat has 2.22 Mha, about one third of it**, the most of any state
  [ICAR-CSSRI Technical Manual 2017/07, Tables 1-2]. 76% of Gujarat's is saline, 24% sodic [same].
- Salinity costs India an estimated **US$3 billion a year** in lost output [Kumar et al. 2022, Land Degradation & Development,
  doi:10.1002/ldr.4320], and salt-affected land could reach **~16 Mha by 2050** [same paper's projection].
- The fix exists but does not reach farmers: tolerant varieties already beat local ones on salty land
  (next section), yet many farmers only notice soil salinity after serious crop damage
  [paraphrase of ICAR-NIAP & ICAR-CSSRI Policy Brief 56, 2024].
- Why it does not reach them: advice is in lab units (ECe, dS/m), in English, as single-number promises, with no
  link to price, risk or food.

## 3. Where the money is lost, and how we win it back
The loss on salty land is mostly **wrong crop / wrong variety for the salt level**. Published Gujarat trials:

| Crop | Tolerant variety on saline soil | Local varieties | Yield gap |
| ---- | ------------------------------- | --------------- | --------- |
| Desi cotton | G Cot 23: 1.6–1.9 t/ha at ECe ~7.6 dS/m | Gheti, Dhummad: 1.3–1.41 t/ha | +0.19 to +0.6 t/ha |
| Wheat | KRL 210 / KRL 19: 3.60–3.95 t/ha at EC 5.9–7.2 | under 2.5 t/ha | at least +1.1 t/ha |

[Rao et al. 2016, Indian J. Soil Conservation 44(3) 308-313]

**What that gap is worth per hectare** (our arithmetic: yield gap × Gujarat median mandi price, CEDA/Agmarknet to Oct 2025):
- Cotton: about **₹13,000 to ₹42,000 more per ha per season** (0.19–0.6 t × ₹69,889/t).
- Wheat: **at least ₹28,000 more per ha** (1.1 t × ₹25,712/t).

Salt-tolerant mustard shows the national scale: an estimated **₹4,549 crore** economic surplus 2005–2022 from CS-series
varieties [Policy Brief 56, 2024; cumulative model estimate, not annual farmer profit].

**How Cropwise covers each loss:**
| Loss | Cropwise feature |
| ---- | ---------------- |
| Wrong crop for the salt level | Engine gates crops by saline vs sodic, salinity range, season and water, then ranks them |
| Farmer cannot read lab advice | Voice in Gujarati / Hindi / English; plain answer cards; salt level guessed from soil signs, flagged as approximate |
| Single-number promises that fail | Profit as a range: bad / typical / good year (P10/P50/P90) plus chance of a loss, from 5,000 simulated seasons |
| Selling blind | Mandi price per quintal, range, gap to MSP, cost to grow |
| Hard to find seed | Seed / KVK finder by area, tap-to-call, Google Maps |
| Food value ignored | Nutrition per hectare + Community hall board for nutrition programmes |
| Reclaim or switch? | Drainage works: CSSRI cost, simulated gain, payback in seasons |

## 4. Market: TAM, SAM, SOM
Sized in **hectares of salt-affected land** (sourced) and the **loss** on it; ₹ values are labelled where they are our arithmetic.

| | Scope | Land | Loss / value at stake |
| - | ----- | ---- | --------------------- |
| **TAM** | All salt-affected land in India | **6.73 Mha** [CSSRI 2017] | **~US$3 bn a year** lost output [Kumar et al. 2022]; land rising toward ~16 Mha by 2050 |
| **SAM** | Gujarat, the state our data and voice cover | **2.22 Mha** = 33% of India [CSSRI 2017] | If losses scale with area (our assumption): **~US$1 bn a year** |
| **SOM** | Year-1 pilot: Bhal and coastal saline districts where the tolerant varieties were trialled (Ahmadabad, Bhavnagar, Bharuch) | **3.02 lakh ha of saline land** = 14% of Gujarat's [CSSRI 2017] | Target, not data: reach 1% (~3,000 ha) through KVKs and community halls → **₹4–13 crore a year** of extra farm revenue at the cotton gap above (our arithmetic) |

Say it as: *"India loses about three billion dollars a year to salt. A third of the land is in Gujarat, where we start.
Our first-year target is three districts where the tolerant seed is already proven, and even 1% of that land is crores
of extra income a season."*

## 5. The product and the system flow
**One engine, three surfaces**, all live:
```
Sourced data (data/*.csv: CSSRI areas, FAO / trial tolerance, CEDA prices, MSP, costs, IFCT nutrition, NASA rain, KVKs)
      │  checked by scripts/check_data.py: every number has a source, a date and a grade A–E
      ▼
Cropwise engine (Python cropwise/ ⇄ engine.js, parity-tested)
  gate (saline ≠ sodic, salinity, season, water) → yield curve → 5,000 Monte Carlo seasons → rank (profit, risk, nutrition, evidence)
      │
      ├── Farmer page (phone): speak or tap → Sarvam speech → AI fills a fixed form → read-back → top 3 crops,
      │     bad/typical year money, loss chance, seed / KVK near you, crop photos
      ├── Classic dashboard (department, researcher): map of districts, recommender with charts that explain themselves,
      │     prices, data quality, back-test, Community hall nutrition board, report
      └── 3D World: the district as a living diorama; plots grow to their simulated yield; soil lab, mandi, weather,
            drainage, research station, community hall
      ▲
Cloudflare Worker: serves the pages + /api/voice (Sarvam) + AI (Workers AI) with a number check: any number the AI
writes that is not in the facts is rejected
```
**Product type:** a decision-support product for three buyers of one engine: farmers (free, phone), agriculture
departments and KVKs (dashboard), livelihood and nutrition programmes (community hall board). Runs on Cloudflare's free tier today.

## 6. Demo script (about 6 minutes)
1. **Problem + market** (1 min): sections 2–4 above.
2. **Farmer page on a phone** (1.5 min): tap the mic, say in Gujarati *"મારું ખેતર ભાવનગરમાં છે અને જમીન ખારી છે"*
   (my farm is in Bhavnagar and the land is salty) → it fills district and soil → Show advice → crop cards with
   bad/typical year money → Seed location → switch to Hindi.
3. **Classic dashboard** (1.5 min): Bhavnagar → Find crops → desi cotton: price row, "How much harvest survives the salt?",
   profit histogram, "What moves the profit most?". Switch soil to sodic: the list changes (the gate). Community hall tab.
4. **3D World** (1 min): Kachchh → Junagadh: the land changes for data reasons; hover a plot; open the Mandi and the Community hall.
5. **Ask Cropwise** (30 s): "Can desi cotton grow on rain alone in Kachchh?" → "No: 489 mm of rain vs 700–1,300 mm needed".
6. **Close** (30 s): trust numbers below, then roadmap.

## 7. Why trust it (proof points)
- **Every number sourced** with a date and an evidence grade (A–E); gaps show "insufficient data", never a guess.
- **Back-test:** 4 of 4 published Gujarat trials overlap the model's prediction; 1 of 1 independent trial overlaps.
- **AI eval on the live site: 20/20**, every AI number checked against the facts; off-topic questions refused.
- **175 automated tests**, including Python ⇄ browser engine parity.
- **Voice works with real phones** (fixed and confirmed on the lead's phone, 29 Nov).
- Saline and sodic are never mixed: different evidence, different crops.

## 8. Future announcements (roadmap)
1. **District mandi prices** (today: Gujarat state average) and live Agmarknet feeds.
2. **More crops scored**: castor, cumin, bajra, dill prices; halophytes (Salicornia, Suaeda) as income crops.
3. **Sodic reclamation**: gypsum requirement and price, so "reclaim or switch" works on sodic land too.
4. **Native-speaker review** of Gujarati and Hindi text, and field tests with real farmers (including Kutchi speakers).
5. **More states**: Uttar Pradesh (1.37 Mha) and West Bengal coastal rice next [CSSRI state areas].
6. **Real community hall schedules** per area, published through the board.
7. **SMS / WhatsApp voice** for phones without a browser; offline mode for low-signal fields.
8. **Soil-test card upload**: read the ECe from a lab report photo instead of guessing.

## 9. Limitations (say them before the judges do)
- Only **4 crops are scored** (2 desi cotton varieties, KRL wheat, mustard as a labelled estimate); 10 lack sourced data.
- **No summer (zaid) crop** has enough data yet; the pages say so.
- Prices are **Gujarat-wide**, not per mandi; costs are older surveys adjusted to today (grade C).
- District data uses the **old 15-district boundaries** (CSSRI 2017); new districts are mapped only when they have one parent.
- **No field-level salinity map**: without a soil test, salinity is assumed from soil signs and flagged as approximate.
- **Gypsum data missing**, so sodic reclamation is not costed.
- Gujarati and Hindi text are **drafts** until a native reader signs off; voice is not tested with Kutchi or noisy fields.
- NASA rainfall is a coarse grid, indicative only.
- The ₹230 million vs ₹230 billion loss figure from the mustard policy brief is **unverified**: do not quote it.

## 10. Likely judge questions
- **"Is this ML?"** No, on purpose: published tolerance data is sparse and trial-based; a trained model would overfit.
  Rules plus Monte Carlo are explainable and each step is sourced.
- **"How do you make money?"** Free for farmers. The dashboard and community hall board are for agriculture departments,
  KVKs, FPOs and nutrition / CSR programmes, which already fund extension work. Running cost today: Cloudflare free tier + Sarvam per use.
- **"What if the AI makes up a number?"** The server rejects any reply with a number not in the facts; then the page
  shows a plain summary built from the facts instead.
- **"Why should a farmer trust a range?"** Because a single number is the reason past advice failed; the bad-year figure
  and the loss chance are what a farmer actually plans around.
