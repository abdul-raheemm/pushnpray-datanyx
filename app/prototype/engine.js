/* Cropwise browser engine: a light copy of the Python package `cropwise/` for instant slider updates.
 * Reads the bundle written by scripts/export_json.py (crops.json, sensitive.json, meta.json).
 * Must stay in step with Python: tests/test_parity.py checks both give the same results.
 * Works in the browser (window.CropwiseEngine) and in Node (require).
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CropwiseEngine = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const SOILS = ["saline", "sodic", "unknown"];
  const WATERS = [null, "well", "canal", "rain"];
  const SEASONS = [null, "kharif", "rabi", "zaid"];
  const NUTRIENTS = [  // [nutrition.csv column, result field, divisor] - see cropwise/nutrition.py
    ["energy_kcal_100g", "kcal_ha", 1], ["protein_g_100g", "protein_kg_ha", 1000],
    ["iron_mg_100g", "iron_g_ha", 1000], ["zinc_mg_100g", "zinc_g_ha", 1000],
  ];
  const NUTRITION_FIELDS = NUTRIENTS.map((n) => n[1]);
  const UNITS_100G_PER_TONNE = 10000;

  function validateSite(site) {
    const s = Object.assign({ ph: null, esp_pct: null, water_source: null, season: null, approximate: false }, site);
    if (!SOILS.includes(s.soil_type)) throw new Error(`soil_type must be one of ${SOILS.join(", ")} (got ${s.soil_type}).`);
    if (!(s.ece_low_dsm >= 0 && s.ece_low_dsm <= s.ece_high_dsm)) throw new Error("Need 0 <= ece_low_dsm <= ece_high_dsm.");
    if (s.ph !== null && !(s.ph >= 0 && s.ph <= 14)) throw new Error("pH must be 0-14.");
    if (s.esp_pct !== null && !(s.esp_pct >= 0 && s.esp_pct <= 100)) throw new Error("ESP must be 0-100 %.");
    if (!WATERS.includes(s.water_source)) throw new Error("water_source must be well, canal, rain or null.");
    if (!SEASONS.includes(s.season)) throw new Error("season must be kharif, rabi, zaid or null.");
    return s;
  }

  // Random numbers in [0, 1). Seeded so the page gives the same answer every time.
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function relativeYield(ece, threshold, slope) {
    return Math.min(1, Math.max(0, 1 - Math.max(0, ece - threshold) * slope / 100));
  }

  // Same as cropwise.distributions.sample: table point i sits at probability (i + 0.5) / n.
  function sampleTable(table, u) {
    const n = table.length, x = u * n - 0.5;
    if (x <= 0) return table[0];
    if (x >= n - 1) return table[n - 1];
    const i = Math.floor(x);
    return table[i] + (table[i + 1] - table[i]) * (x - i);
  }

  // Same as numpy.percentile (linear method) on an ascending array.
  function percentile(sorted, p) {
    const h = (sorted.length - 1) * p / 100, lo = Math.floor(h), hi = Math.min(lo + 1, sorted.length - 1);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (h - lo);
  }

  function simulate(crop, eceLow, eceHigh, meta, opts) {
    const o = Object.assign({ n: meta.draws, seed: meta.seed, fixedU: {}, yieldFactor: 1 }, opts);
    const rand = mulberry32(o.seed), t = crop.tables, idx = Object.fromEntries(meta.inputs.map((k, i) => [k, i]));
    const fixed = meta.inputs.map((k) => (k in o.fixedU ? o.fixedU[k] : null));
    const net = new Float64Array(o.n), harvest = new Float64Array(o.n);
    let losses = 0;
    for (let i = 0; i < o.n; i++) {
      const u = fixed.map((f) => (f === null ? rand() : f));
      const ece = eceLow + (eceHigh - eceLow) * u[idx.salinity];
      harvest[i] = sampleTable(t.yield, u[idx.yield]) *
        relativeYield(ece, crop.ece_threshold_dsm, crop.ece_slope_pct_per_dsm) * o.yieldFactor;
      net[i] = harvest[i] * sampleTable(t.price, u[idx.price]) - sampleTable(t.cost, u[idx.cost]);
      if (net[i] < 0) losses++;
    }
    const sorted = Float64Array.from(net).sort(), sortedHarvest = Float64Array.from(harvest).sort();
    return {
      p10_rs_ha: percentile(sorted, 10), p50_rs_ha: percentile(sorted, 50), p90_rs_ha: percentile(sorted, 90),
      prob_loss: losses / o.n, yield_p50_t_ha: percentile(sortedHarvest, 50), draws: net,
    };
  }

  // Same rules, order and wording as cropwise/gate.py.
  function dropReason(site, crop, meta) {
    const soil = crop.soil_type;
    if ((site.soil_type === "sodic" && soil === "saline") || (site.soil_type === "saline" && soil === "sodic"))
      return ["wrong_soil_type", `Evidence is for ${soil} soil only; this site is ${site.soil_type}.`];
    const missing = meta.scoring_fields.filter((f) => crop[f] === null);
    if (crop.evidence_grade === "D" || missing.length)
      return ["insufficient_data", `Insufficient data (${crop.evidence_grade === "D" ? "grade D" : "missing " + missing.join(", ")}).`];
    if (crop.ece_max_dsm !== null && site.ece_low_dsm > crop.ece_max_dsm)
      return ["above_tolerance", `Salinity ${site.ece_low_dsm} dS/m is above this crop's limit of ${crop.ece_max_dsm} dS/m.`];
    if (site.ph !== null && crop.ph_max !== null && site.ph > crop.ph_max)
      return ["above_tolerance", `pH ${site.ph} is above this crop's limit of ${crop.ph_max}.`];
    if (site.esp_pct !== null && crop.esp_max !== null && site.esp_pct > crop.esp_max)
      return ["above_tolerance", `ESP ${site.esp_pct}% is above this crop's limit of ${crop.esp_max}%.`];
    const s = crop.seasons;
    if (site.season && s.length && !s.includes(site.season) && !s.includes("perennial"))
      return ["season", `Grown in ${s.join(", ")}, not ${site.season}.`];
    if (site.water_source === "rain" && crop.water_need === "high")
      return ["water", "Needs more water than rain alone gives."];
    return null;
  }

  function caveats(site, crop) {
    const c = [];
    if (crop.ece_max_dsm !== null && site.ece_high_dsm > crop.ece_max_dsm)
      c.push(`Part of your salinity range is above this crop's limit (${crop.ece_max_dsm} dS/m).`);
    if (site.soil_type === "unknown") c.push(`Soil type not known: tolerance values are for ${crop.soil_type} soil.`);
    if (site.water_source === "well") c.push("Saline well water can add salt every season.");
    if (site.approximate) c.push("Salinity was estimated from field signs, not a soil test.");
    return c;
  }

  function gate(site, crops, meta) {
    const kept = [], dropped = [];
    for (const crop of crops) {
      const r = dropReason(site, crop, meta);
      if (r) dropped.push({ crop_id: crop.crop_id, reason: r[0], detail: r[1] });
      else kept.push([crop, caveats(site, crop)]);
    }
    return { kept, dropped };
  }

  function perHectare(crop, yieldT) {
    if (crop.is_food !== "yes") return { non_food: true };
    const out = { non_food: false };
    const portions = crop.edible_fraction === null ? null : yieldT * UNITS_100G_PER_TONNE * crop.edible_fraction;
    for (const [col, field, div] of NUTRIENTS) out[field] = portions === null || crop[col] === null ? null : crop[col] * portions / div;
    return out;
  }

  // Same as cropwise/ranking.py.
  function scale(values, higherIsBetter = true) {
    const known = values.filter((v) => v !== null && v !== undefined);
    if (!known.length) return values.map(() => 0);
    const lo = Math.min(...known), hi = Math.max(...known);
    if (lo === hi) return values.map((v) => (v === null || v === undefined ? 0 : 1));
    return values.map((v) => (v === null || v === undefined ? 0 : (higherIsBetter ? v - lo : hi - v) / (hi - lo)));
  }

  function rank(results, weights, meta) {
    if (!results.length) return [];
    const keys = Object.keys(weights).sort(), criteria = [...meta.criteria].sort();
    if (keys.join() !== criteria.join()) throw new Error(`Weights must have exactly ${meta.criteria.join(", ")}.`);
    const total = Object.values(weights).reduce((a, b) => a + b, 0);
    if (Object.values(weights).some((w) => w < 0) || total <= 0) throw new Error("Weights must be >= 0 and not all zero.");
    const nutrCols = NUTRITION_FIELDS.map((f) => scale(results.map((r) => (r.nutrition.non_food ? null : r.nutrition[f]))));
    const scaled = {
      profit: scale(results.map((r) => r.sim.p50_rs_ha)),
      risk: scale(results.map((r) => r.sim.prob_loss), false),
      nutrition: results.map((_, i) => nutrCols.reduce((a, col) => a + col[i], 0) / nutrCols.length),
      evidence: results.map((r) => meta.grade_score[r.evidence_grade]),
    };
    return results.map((r, i) => {
      const parts = Object.fromEntries(meta.criteria.map((k) => [k, 100 * (weights[k] / total) * scaled[k][i]]));
      return Object.assign({}, r, { score: Object.values(parts).reduce((a, b) => a + b, 0), score_parts: parts });
    }).sort((a, b) => (a.evidence_grade === "E") - (b.evidence_grade === "E") || b.score - a.score || b.sim.p50_rs_ha - a.sim.p50_rs_ha || (a.crop_id < b.crop_id ? -1 : 1));  // estimates last
  }

  function sensitive(site, faoRows, meta) {
    if (site.soil_type === "sodic") return [];
    return faoRows.filter((r) => r.ece_threshold_dsm !== null && r.ece_slope_pct_per_dsm !== null)
      .map((r) => ({
        crop: r.crop, threshold_dsm: r.ece_threshold_dsm, slope_pct_per_dsm: r.ece_slope_pct_per_dsm, source_id: r.source_id,
        rel_yield_low: relativeYield(site.ece_high_dsm, r.ece_threshold_dsm, r.ece_slope_pct_per_dsm),
        rel_yield_high: relativeYield(site.ece_low_dsm, r.ece_threshold_dsm, r.ece_slope_pct_per_dsm),
      }))
      .filter((w) => w.rel_yield_low < meta.warn_below)
      .sort((a, b) => a.rel_yield_low - b.rel_yield_low || (a.crop < b.crop ? -1 : 1));
  }

  // One-at-a-time swings for the tornado chart (cropwise/sensitivity.py).
  function tornado(crop, site, meta, opts) {
    const s = validateSite(site);
    return meta.inputs.map((name) => {
      const lo = simulate(crop, s.ece_low_dsm, s.ece_high_dsm, meta, Object.assign({}, opts, { fixedU: { [name]: 0.1 } }));
      const hi = simulate(crop, s.ece_low_dsm, s.ece_high_dsm, meta, Object.assign({}, opts, { fixedU: { [name]: 0.9 } }));
      return { input: name, p50_at_low: lo.p50_rs_ha, p50_at_high: hi.p50_rs_ha, loss_at_low: lo.prob_loss,
        loss_at_high: hi.prob_loss, size: Math.abs(hi.p50_rs_ha - lo.p50_rs_ha) };
    }).sort((a, b) => b.size - a.size || (a.input < b.input ? -1 : 1));
  }

  // data = { crops, sensitive, meta } from the JSON bundle.
  function recommend(site, data, weights, opts) {
    const s = validateSite(site), meta = data.meta;
    const { kept, dropped } = gate(s, data.crops, meta);
    const results = kept.map(([crop, cav]) => {
      const sim = simulate(crop, s.ece_low_dsm, s.ece_high_dsm, meta, opts);
      return {
        crop_id: crop.crop_id, crop: crop.crop, variety: crop.variety, commodity: crop.commodity,
        evidence_grade: crop.evidence_grade, sim,
        rel_yield_low: relativeYield(s.ece_high_dsm, crop.ece_threshold_dsm, crop.ece_slope_pct_per_dsm),
        rel_yield_high: relativeYield(s.ece_low_dsm, crop.ece_threshold_dsm, crop.ece_slope_pct_per_dsm),
        nutrition: perHectare(crop, sim.yield_p50_t_ha), caveats: cav,
        source_ids: [...new Set(meta.source_fields.map((f) => crop[f]).filter(Boolean))],
      };
    });
    return { site: s, ranked: rank(results, weights || meta.presets.balanced, meta), dropped,
      warnings: sensitive(s, data.sensitive, meta), limitations: meta.limitations };
  }

  return { mulberry32, relativeYield, sampleTable, percentile, simulate, gate, perHectare, rank, sensitive, tornado, recommend, validateSite };
});
