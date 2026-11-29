/* Cropwise AI (browser side), shared by the classic and World dashboards.
 * The page's own engine computes every number; this module packs those numbers into a compact FACTS object,
 * sends it to the Worker (/api/ai/*), where the AI only words them and the server checks that every number in
 * the reply appears in FACTS. If the check fails, the page shows a plain summary built from FACTS instead.
 * Features: Ask Cropwise (free questions), district brief, "why this rank?" explanations. English only (DECISIONS #27).
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CropwiseAI = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  const MONSOON = ["JUN", "JUL", "AUG", "SEP"];
  const r0 = (n) => Math.round(n), r1 = (n) => Math.round(n * 10) / 10;
  const span = (lo, hi) => (lo == null ? null : hi != null && hi !== lo ? `${lo}-${hi}` : `${lo}`);
  const fmt = (n) => Math.round(n).toLocaleString("en-IN");

  // Same 60% rule as the dashboards (tests/test_ai.py checks they agree).
  const defaultSoil = (d) => (d.sodic_ha >= 0.6 * d.total_ha ? "sodic" : d.saline_ha >= 0.6 * d.total_ha ? "saline" : "unknown");
  const DEFAULT_ECE = { saline: [6, 10], sodic: [2, 4], unknown: [4, 10] };   // same assumption as the farmer page

  function sourcesFor(D, ids) {
    const all = Object.fromEntries(D.sources.map((s) => [s.source_id, s]));
    return Object.fromEntries([...new Set(ids.filter(Boolean))].filter((id) => all[id]).map((id) => [id, all[id].title]));
  }

  function districtFacts(D, name) {
    const ds = [...D.districts].sort((a, b) => b.total_ha - a.total_ha), d = ds.find((x) => x.district_old_unit === name);
    if (!d) return null;
    const state = ds.reduce((a, x) => a + x.total_ha, 0), c = d.climate;
    const mon = c ? MONSOON.reduce((a, m) => a + c.months[m].rain_mm, 0) : null;
    return {
      name: d.district_old_unit, hq: d.hq_town, region: d.region_id, coastal: d.coastal,
      salt_affected_ha: r0(d.total_ha), saline_ha: r0(d.saline_ha), sodic_ha: r0(d.sodic_ha),
      saline_pct: r0(d.saline_ha / d.total_ha * 100), sodic_pct: r0(d.sodic_ha / d.total_ha * 100),
      share_of_gujarat_pct: r1(d.total_ha / state * 100), rank_in_gujarat: ds.indexOf(d) + 1, districts_in_list: ds.length,
      rain_mm_per_year: c ? r0(c.annual.rain_mm) : null, rain_jun_sep_pct: c ? r0(mon / c.annual.rain_mm * 100) : null,
      avg_temp_c: c ? r1(c.annual.t2m_c) : null,
      kvks: (D.kvks || []).filter((k) => k.district_old_unit === d.district_old_unit).map((k) => `${k.kvk} (${k.address}${k.phone ? `; phone ${k.phone}` : ""}) [${k.source_id}]`),
      source_ids: ["cssri_manual_2017", c ? "nasa_power" : null, ...(D.kvks || []).filter((k) => k.district_old_unit === d.district_old_unit).map((k) => k.source_id)].filter(Boolean),
    };
  }

  // Kharif can use at most the whole year's rain; rabi at most the rain outside Jun-Sep (same rule as the dashboards).
  function rainCheck(c, d) {
    if (c.water_low_mm == null || !d || !d.climate) return null;
    const year = d.climate.annual.rain_mm, mon = MONSOON.reduce((a, m) => a + d.climate.months[m].rain_mm, 0);
    const rabi = (c.season || "").includes("rabi") && !(c.season || "").includes("kharif"), avail = r0(rabi ? year - mon : year);
    return { crop_water_need_mm: span(c.water_low_mm, c.water_high_mm), rain_available_in_season_mm: avail,
      rain_alone_is_enough: avail >= c.water_low_mm ? "only if it falls when the crop needs it" : "no, irrigation needed" };
  }

  function cropFacts(D, c) {
    const q = (v) => (v == null ? null : r0(v / 10));
    return {
      crop: c.crop, variety: c.variety, grade: c.evidence_grade, estimate: c.evidence_grade === "E", season: (c.seasons || []).join(", ") || null,
      salt_threshold_dsm: c.ece_threshold_dsm, yield_loss_pct_per_dsm_above: c.ece_slope_pct_per_dsm, salt_max_dsm: c.ece_max_dsm,
      normal_yield_t_ha: span(c.yield_low_t_ha, c.yield_high_t_ha),
      price_rs_per_quintal: c.price_p50_rs_t == null ? null : { low: q(c.price_p10_rs_t), typical: q(c.price_p50_rs_t), high: q(c.price_p90_rs_t) },
      msp_rs_per_quintal: q(c.msp_rs_t), cost_rs_per_ha: span(c.cost_low_rs_ha, c.cost_high_rs_ha), water_need_mm: span(c.water_low_mm, c.water_high_mm),
      practices: (D.practices || []).filter((p) => p.crop_id === c.crop_id).map((p) =>
        `${p.item.replace(/_/g, " ")}: ${span(p.value_low, p.value_high)} ${p.unit}${p.kind === "farmer_practice" ? " (one farmer's practice)" : ""} [${p.source_id}]`),
      notes: (c.notes || "").slice(0, 280),
      source_ids: [c.source_id, c.price_source_id, c.cost_source_id, c.water_source_id].filter(Boolean),
    };
  }

  // site: {district, soil_type?, ece_low_dsm?, ece_high_dsm?, season?, water_source?}
  function completeSite(D, site) {
    const d = D.districts.find((x) => x.district_old_unit === site.district);
    const soil = site.soil_type || (d ? defaultSoil(d) : "unknown");
    const assumed = site.ece_low_dsm == null;
    const [lo, hi] = assumed ? DEFAULT_ECE[soil] : [site.ece_low_dsm, site.ece_high_dsm];
    return { district: site.district, soil_type: soil, ece_low_dsm: lo, ece_high_dsm: hi, season: site.season || null,
      water_source: site.water_source || null, ph: site.ph == null ? null : site.ph, esp_pct: site.esp_pct == null ? null : site.esp_pct, approximate: assumed };
  }

  function recommendFacts(E, D, site, weights) {
    const s = completeSite(D, site), rec = E.recommend(s, D, weights || D.meta.presets.balanced, { n: 5000 });
    const ranked = rec.ranked.slice(0, 4).map((r, i) => ({
      rank: i + 1, crop_id: r.crop_id, crop: r.crop, variety: r.variety, grade: r.evidence_grade, estimate: r.evidence_grade === "E",
      typical_net_rs_per_ha: r0(r.sim.p50_rs_ha), bad_year_net_rs_per_ha: r0(r.sim.p10_rs_ha), good_year_net_rs_per_ha: r0(r.sim.p90_rs_ha),
      chance_of_loss_pct: r0(r.sim.prob_loss * 100), yield_vs_normal_pct: span(r0(r.rel_yield_low * 100), r0(r.rel_yield_high * 100)),
      score: r0(r.score), score_parts: Object.fromEntries(Object.entries(r.score_parts).map(([k, v]) => [k, r0(v)])),
      caveats: r.caveats,
      rain_fed_check: rainCheck(D.crops.find((c) => c.crop_id === r.crop_id), D.districts.find((d) => d.district_old_unit === s.district)),
    }));
    const crops = Object.fromEntries(rec.ranked.slice(0, 4).map((r) => [r.crop_id, cropFacts(D, D.crops.find((c) => c.crop_id === r.crop_id))]));
    const dist = districtFacts(D, s.district);
    const ids = [...(dist ? dist.source_ids : []), ...Object.values(crops).flatMap((c) => c.source_ids)];
    const f = {
      kind: "recommendation",
      inputs: { district: s.district, soil: s.soil_type, salinity_ece_dsm: span(s.ece_low_dsm, s.ece_high_dsm), season: s.season || "any",
        water: s.water_source || "any", salinity_is_assumed: s.approximate },
      district: dist, ranked, crops,
      left_out: rec.dropped.slice(0, 10).map((x) => ({ crop: (D.crops.find((c) => c.crop_id === x.crop_id) || {}).crop, reason: x.detail })),
      rules: "Ranking = weighted score of profit, risk, nutrition and evidence; grade E estimates always rank after A-C crops. Money is net return per hectare per season after costs.",
      sources: sourcesFor(D, ids), _rec: rec, _site: s,
    };
    addReclaim(E, D, f);
    return f;
  }

  function addReclaim(E, D, f) {
    const R = Object.fromEntries((D.reclaim || []).map((r) => [r.item, r]));
    const cost = R.subsurface_drainage_cost, tgt = R.target_ece_after_reclaim;
    if (cost && cost.value_low != null && tgt && tgt.value_low != null) {
      f.reclaim = {
        drainage_cost_rs_per_ha: span(cost.value_low, cost.value_high), salinity_after_drainage_dsm: tgt.value_low, needs_gypsum_too: f.inputs.soil !== "saline",
        gypsum_data: "not available",
        per_crop: f._rec.ranked.slice(0, 3).map((r) => {
          const after = E.simulate(D.crops.find((c) => c.crop_id === r.crop_id), Math.min(tgt.value_low, f._site.ece_low_dsm), Math.min(tgt.value_high, f._site.ece_high_dsm), D.meta, { n: 5000 }).p50_rs_ha;
          const gain = after - r.sim.p50_rs_ha;
          return { crop: r.crop, variety: r.variety, typical_now_rs_per_ha: r0(r.sim.p50_rs_ha), typical_after_drains_rs_per_ha: r0(after), gain_per_season_rs: r0(gain),
            payback_seasons: gain > 0 ? span(r1(cost.value_low / gain), r1(cost.value_high / gain)) : "no gain" };
        }),
        source_ids: [cost.source_id, tgt.source_id].filter(Boolean),
      };
      Object.assign(f.sources, sourcesFor(D, f.reclaim.source_ids));
    }
  }

  function briefFacts(E, D, site) {
    const f = recommendFacts(E, D, site);
    f.data_gaps = ["District mandi prices (prices are Gujarat state averages)", "Gypsum requirement and price (sodic reclamation)",
      ...(f.district && !f.district.kvks.length ? ["KVK contact for this district"] : [])];
    f.kind = "district_brief";
    return f;
  }

  const INPUT_LABEL = { salinity: "soil salinity", yield: "yield", price: "market price", cost: "cost of cultivation" };
  function explainFacts(E, D, site, cropId) {
    const f = recommendFacts(E, D, site), r = f._rec.ranked.find((x) => x.crop_id === cropId);
    if (!r) return null;
    const i = f._rec.ranked.indexOf(r), base = r.sim.p50_rs_ha, c = D.crops.find((x) => x.crop_id === cropId);
    f.focus = {
      crop: r.crop, variety: r.variety, rank: i + 1, of: f._rec.ranked.length, score: r0(r.score),
      score_parts: Object.fromEntries(Object.entries(r.score_parts).map(([k, v]) => [k, r0(v)])),
      above: i > 0 ? { crop: f._rec.ranked[i - 1].crop, variety: f._rec.ranked[i - 1].variety, score: r0(f._rec.ranked[i - 1].score) } : null,
      below: f._rec.ranked[i + 1] ? { crop: f._rec.ranked[i + 1].crop, variety: f._rec.ranked[i + 1].variety, score: r0(f._rec.ranked[i + 1].score) } : null,
      risk_drivers: E.tornado(c, f._site, D.meta, { n: 3000 }).map((s) => ({ input: INPUT_LABEL[s.input] || s.input,
        typical_return_change_if_bad_rs: r0(s.p50_at_low - base), typical_return_change_if_good_rs: r0(s.p50_at_high - base) })),
      estimate_rule: r.evidence_grade === "E" ? "Grade E estimate: placed after every evidence-backed crop regardless of score." : null,
    };
    f.kind = "explain_rank";
    return f;
  }

  // What the server receives: facts without the private engine objects.
  const wire = (f) => JSON.parse(JSON.stringify(f, (k, v) => (k.startsWith("_") ? undefined : v)));

  // Plain summaries used when the AI is unavailable or its reply fails the number check.
  function fallback(f) {
    if (!f) return "Insufficient data for this question.";
    if (f.kind === "explain_rank" && f.focus) {
      const x = f.focus, top = x.risk_drivers[0];
      return `${x.crop} (${x.variety}) is ranked ${x.rank} of ${x.of} with score ${x.score} (profit ${x.score_parts.profit}, risk ${x.score_parts.risk}, nutrition ${x.score_parts.nutrition}, evidence ${x.score_parts.evidence}).`
        + (x.above ? ` ${x.above.crop} (${x.above.variety}) is above it with score ${x.above.score}.` : "")
        + (top ? ` Its typical return moves most with ${top.input}: ${fmt(top.typical_return_change_if_bad_rs)} to +${fmt(top.typical_return_change_if_good_rs)} rupees per hectare.` : "")
        + (x.estimate_rule ? ` ${x.estimate_rule}` : "");
    }
    const lines = [];
    if (f.district) lines.push(`${f.district.name} has ${fmt(f.district.salt_affected_ha)} ha of salt-affected land (${f.district.saline_pct}% saline, ${f.district.sodic_pct}% sodic).`);
    if (f.ranked && f.ranked.length) lines.push("Best options: " + f.ranked.map((r) => `${r.crop} (${r.variety}), typical ${fmt(r.typical_net_rs_per_ha)} rupees per ha, ${r.chance_of_loss_pct}% chance of loss${r.estimate ? ", estimate" : ""}`).join("; ") + ".");
    else if (f.ranked) lines.push("No crop has enough evidence for these conditions.");
    if (f.reclaim) lines.push(`Subsurface drainage costs ${f.reclaim.drainage_cost_rs_per_ha} rupees per ha.`);
    if (f.inputs && f.inputs.salinity_is_assumed) lines.push(`Salinity ${f.inputs.salinity_ece_dsm} dS/m is assumed from the district's soil type; a soil test would be better.`);
    return lines.join(" ") || "Insufficient data for this question.";
  }

  /* ---------- browser UI ---------- */
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  // Random id per browser so the server counts requests per device, not per shared Wi-Fi (never stored server-side).
  let device = null;
  function deviceId() {
    if (device) return device;
    try { device = localStorage.getItem("cw-device") || crypto.randomUUID(); localStorage.setItem("cw-device", device); }
    catch (e) { device = Math.random().toString(36).slice(2) + Date.now().toString(36); }
    return device;
  }
  async function post(path, body) {
    const res = await fetch(path, { method: "POST", headers: { "content-type": "application/json", "x-cw-device": deviceId() }, body: JSON.stringify(body) });
    const out = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(out.error || `HTTP ${res.status}`);
    return out;
  }
  async function available() {
    if (!/^https?:$/.test(location.protocol)) return false;
    try { const r = await fetch("/api/health", { cache: "no-store" }); return r.ok && (await r.json()).ai === true; } catch (e) { return false; }
  }
  // Source ids like [cssri_varieties] become links when the bundle has a URL for them.
  function linkify(text, D) {
    const all = Object.fromEntries(D.sources.map((s) => [s.source_id, s]));
    return esc(text).replace(/\[([a-z0-9_]+)\]/gi, (m, id) => (all[id] && /^https:\/\//.test(all[id].url)
      ? `<a href="${esc(all[id].url)}" target="_blank" rel="noopener">[${esc(id)}]</a>` : m)).replace(/\n/g, "<br>");
  }
  function verdict(out) {
    return out.checked ? '<span class="cw-ai-ok">Numbers checked against Cropwise data</span>'
      : '<span class="cw-ai-warn">AI reply could not be checked, so this is a plain summary of the data</span>';
  }
  async function worded(route, f, extra) {
    try {
      const out = await post(route, Object.assign({ facts: wire(f) }, extra));
      if (out.checked && (out.answer || out.sections)) return out;
    } catch (e) { /* fall through to the plain summary */ }
    return { checked: false, answer: fallback(f) };
  }

  const CSS = `.cw-ai-fab{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:60;border:0;border-radius:999px;padding:12px 18px;font:600 15px system-ui,sans-serif;background:#2E7D32;color:#fff;box-shadow:0 8px 24px rgba(0,0,0,.22);cursor:pointer}
.cw-ai-panel{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:calc(max(16px,env(safe-area-inset-bottom,0px)) + 56px);z-index:61;width:min(420px,calc(100vw - 32px));max-height:min(70vh,620px);display:grid;grid-template-rows:auto 1fr auto;background:#FBFAF6;color:#1E231F;border:1px solid rgba(58,50,43,.2);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.25);font:14px/1.5 system-ui,sans-serif}
.cw-ai-panel header{display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border-bottom:1px solid rgba(58,50,43,.12)}
.cw-ai-panel header b{font-size:16px}.cw-ai-panel header button{border:0;background:none;font-size:20px;cursor:pointer;color:#1E231F;min-width:36px;min-height:36px}
.cw-ai-log{overflow:auto;padding:12px 14px;display:grid;align-content:start;gap:10px}
.cw-ai-q{justify-self:end;background:#E7F2E4;border-radius:10px 10px 2px 10px;padding:8px 10px;max-width:85%}
.cw-ai-a{background:#fff;border:1px solid rgba(58,50,43,.12);border-radius:10px 10px 10px 2px;padding:10px 12px}
.cw-ai-a a{color:#1B5E20}
.cw-ai-ok,.cw-ai-warn{display:block;margin-top:6px;font-size:12px}.cw-ai-ok{color:#2E7D32}.cw-ai-warn{color:#8A5A00}
.cw-ai-ex{display:flex;flex-wrap:wrap;gap:6px}.cw-ai-ex button{border:1px solid rgba(46,125,50,.4);background:#fff;border-radius:999px;padding:5px 10px;font:13px system-ui,sans-serif;cursor:pointer;color:#1B5E20}
.cw-ai-form{display:flex;gap:8px;padding:10px 14px;border-top:1px solid rgba(58,50,43,.12)}
.cw-ai-form input{flex:1;min-width:0;padding:9px 10px;border:1px solid rgba(58,50,43,.25);border-radius:8px;font:15px system-ui,sans-serif}
.cw-ai-form button{border:0;background:#2E7D32;color:#fff;border-radius:8px;padding:0 14px;font:600 14px system-ui,sans-serif;cursor:pointer}
.cw-ai-box{border:1px solid rgba(46,125,50,.3);background:#F4F9F1;border-radius:10px;padding:10px 12px;font-size:14px;line-height:1.5;color:#1E231F}
.cw-ai-box h4{margin:8px 0 2px;font-size:14px}.cw-ai-box h4:first-child{margin-top:0}
.cw-ai-btn{border:1px solid #2E7D32;background:#fff;color:#1B5E20;border-radius:8px;padding:6px 12px;font:600 13px system-ui,sans-serif;cursor:pointer}
.cw-ai-busy{color:#5B5F57;font-style:italic}
.cw-ai-panel.top{top:calc(max(12px,env(safe-area-inset-top,0px)) + 70px);bottom:auto}
@media (prefers-reduced-motion:no-preference){.cw-ai-panel{animation:cwAiIn .18s ease-out}@keyframes cwAiIn{from{opacity:0;transform:translateY(8px)}}}`;

  // opts: {E, D, context(): {district, soil_type?, ece_low_dsm?, ece_high_dsm?, season?, water_source?}}
  function mountAsk(opts) {
    const { E, D } = opts;
    document.head.insertAdjacentHTML("beforeend", `<style>${CSS}</style>`);
    // opts.trigger: an existing button to open the panel (then the panel opens near the top); else a floating button.
    const fab = opts.trigger || document.createElement("button");
    if (!opts.trigger) { fab.className = "cw-ai-fab"; fab.type = "button"; fab.textContent = "Ask Cropwise"; }
    fab.hidden = false; fab.setAttribute("aria-expanded", "false");
    const panel = document.createElement("section");
    panel.className = "cw-ai-panel" + (opts.trigger ? " top" : ""); panel.hidden = true; panel.setAttribute("aria-label", "Ask Cropwise");
    panel.innerHTML = `<header><b>Ask Cropwise</b><button type="button" aria-label="Close">×</button></header>
      <div class="cw-ai-log" aria-live="polite"><div class="cw-ai-a">Ask about salt-affected land in Gujarat. Answers use only Cropwise data, and every number is checked.
        <div class="cw-ai-ex" style="margin-top:8px"></div></div></div>
      <form class="cw-ai-form"><label for="cw-ai-in" style="position:absolute;left:-9999px">Question</label><input id="cw-ai-in" maxlength="300" placeholder="e.g. Which crop for Kachchh in rabi?" autocomplete="off"><button type="submit">Ask</button></form>`;
    if (!opts.trigger) document.body.append(fab);
    document.body.append(panel);
    const log = panel.querySelector(".cw-ai-log"), input = panel.querySelector("input");
    ["Which crops suit Kachchh in rabi?", "Why is wheat ranked below desi cotton?", "How much salt can G Cot 23 take?", "Where can farmers in Rajkot get advice?"]
      .forEach((q) => { const b = document.createElement("button"); b.type = "button"; b.textContent = q; b.onclick = () => ask(q); panel.querySelector(".cw-ai-ex").append(b); });
    const open = (v) => { panel.hidden = !v; fab.setAttribute("aria-expanded", v); if (v) input.focus(); };
    fab.onclick = () => open(panel.hidden);
    panel.querySelector("header button").onclick = () => open(false);
    panel.addEventListener("keydown", (e) => { if (e.key === "Escape") { open(false); fab.focus(); } });
    panel.querySelector("form").onsubmit = (e) => { e.preventDefault(); const q = input.value.trim(); if (q) { input.value = ""; ask(q); } };

    async function ask(question) {
      const qEl = document.createElement("div"); qEl.className = "cw-ai-q"; qEl.textContent = question;
      const aEl = document.createElement("div"); aEl.className = "cw-ai-a"; aEl.innerHTML = '<span class="cw-ai-busy">Checking the data…</span>';
      log.append(qEl, aEl); aEl.scrollIntoView({ block: "nearest" });
      try {
        const choices = { districts: D.districts.map((d) => d.district_old_unit), crops: D.crops.map((c) => ({ id: c.crop_id, name: `${c.crop} ${c.variety}` })) };
        const intent = await post("/api/ai/intent", { question, choices });
        if (intent.kind === "off_topic") { aEl.textContent = intent.reply; return; }
        const ctx = opts.context();
        const site = { district: intent.district || ctx.district, soil_type: intent.soil || null,
          ece_low_dsm: intent.ece_low != null ? intent.ece_low : null, ece_high_dsm: intent.ece_high != null ? intent.ece_high : intent.ece_low,
          season: intent.season || null, water_source: intent.water || null };
        if (site.ece_low_dsm == null && !intent.district && !intent.soil) Object.assign(site, { soil_type: ctx.soil_type || null, ece_low_dsm: ctx.ece_low_dsm, ece_high_dsm: ctx.ece_high_dsm,
          season: site.season || ctx.season || null, water_source: site.water_source || ctx.water_source || null });
        const f = recommendFacts(E, D, site);
        intent.crop_ids.forEach((id) => { const c = D.crops.find((x) => x.crop_id === id); if (c && !f.crops[id]) { f.crops[id] = cropFacts(D, c); Object.assign(f.sources, sourcesFor(D, f.crops[id].source_ids)); } });
        f.kind = "question";
        const out = await worded("/api/ai/answer", f, { question });
        aEl.innerHTML = linkify(out.answer, D) + verdict(out);
      } catch (e) { aEl.textContent = `Could not answer right now (${e.message}).`; }
      aEl.scrollIntoView({ block: "nearest" });
    }
  }

  // District brief into `el`. Sections come back as JSON from the Worker.
  async function brief(opts, el) {
    const f = briefFacts(opts.E, opts.D, opts.site);
    el.innerHTML = '<div class="cw-ai-box"><span class="cw-ai-busy">Writing the district brief from Cropwise data…</span></div>';
    const out = await worded("/api/ai/brief", f);
    const box = out.sections
      ? Object.entries({ summary: "Summary", best_options: "Best options", risks: "Risks", reclaim_or_switch: "Reclaim or switch", data_gaps: "Data gaps" })
        .map(([k, h]) => (out.sections[k] ? `<h4>${h}</h4><div>${linkify(out.sections[k], opts.D)}</div>` : "")).join("")
      : linkify(out.answer, opts.D);
    el.innerHTML = `<div class="cw-ai-box">${box}${verdict(out)}</div>`;
    return out;
  }

  async function explain(opts, el) {
    const f = explainFacts(opts.E, opts.D, opts.site, opts.cropId);
    if (!f) { el.innerHTML = ""; return null; }
    el.innerHTML = '<div class="cw-ai-box"><span class="cw-ai-busy">Explaining this rank…</span></div>';
    const out = await worded("/api/ai/explain", f);
    el.innerHTML = `<div class="cw-ai-box">${linkify(out.answer, opts.D)}${verdict(out)}</div>`;
    return out;
  }

  return { defaultSoil, completeSite, districtFacts, cropFacts, recommendFacts, briefFacts, explainFacts, wire, fallback,
    available, mountAsk, brief, explain, CSS };
});
