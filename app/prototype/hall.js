/* Cropwise community hall: a nutrition awareness board for one area and season, shared by the classic and World dashboards.
 * For rural livelihood and nutrition programmes run from government community halls. Every number comes from the bundle:
 * which crops grow comes from the engine (same gate as the recommender), food values from IFCT 2017 (data/nutrition.csv),
 * per-hectare food from the engine's simulated harvest. Wording stays plain; nothing is invented.
 * bulletin() is pure (tested in Node); render() and text() turn it into the board and a printable notice.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CropwiseHall = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // Order = what nutrition programmes worry about most first. "why" is general nutrition-education wording, not a data value.
  const NUTRIENTS = [
    { key: "iron_mg_100g", ha: "iron_g_ha", name: "Iron", unit: "mg", haUnit: "g", why: "keeps blood healthy; too little causes anaemia" },
    { key: "protein_g_100g", ha: "protein_kg_ha", name: "Protein", unit: "g", haUnit: "kg", why: "builds muscle and helps children grow" },
    { key: "zinc_mg_100g", ha: "zinc_g_ha", name: "Zinc", unit: "mg", haUnit: "g", why: "helps the body fight infections and heal" },
    { key: "energy_kcal_100g", ha: "kcal_ha", name: "Energy", unit: "kcal", haUnit: "kcal", why: "fuel for a day of work and school" },
  ];
  const SCORED = ["iron_mg_100g", "protein_g_100g", "zinc_mg_100g"];   // stars: the nutrients programmes target; energy shown, not scored
  const fmt = (n) => Math.round(n).toLocaleString("en-IN");
  const one = (n) => (n >= 100 ? fmt(n) : n >= 10 ? n.toFixed(0) : n.toFixed(1));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const SEASON = { any: "any season", kharif: "kharif (monsoon)", rabi: "rabi (winter)", zaid: "zaid (summer)" };
  const isFood = (c) => c.is_food === "yes" && c.energy_kcal_100g != null;

  // Plain reason a good food crop is not on the "grows here" list.
  function whyNot(d, c) {
    if (d.reason === "insufficient_data") return "no trial on salty land yet, so we cannot say it grows here";
    if (d.reason === "wrong_soil_type") return `trials are for ${c.soil_type} land only`;
    if (d.reason === "above_tolerance") return "too salty here for this crop";
    if (d.reason === "season") return `grown in ${(c.seasons || []).join(" / ")}, not this season`;
    if (d.reason === "water") return "needs more water than rain alone gives";
    return d.detail;
  }

  // site: engine site (district, soil_type, ece_low_dsm, ece_high_dsm, season...). Returns the board as plain data.
  function bulletin(E, D, site) {
    const rec = E.recommend(site, D, D.meta.presets.nutrition, { n: 2000 });
    const C = Object.fromEntries(D.crops.map((c) => [c.crop_id, c]));
    const food = [], income = [], notProven = [], seen = new Set();
    rec.ranked.forEach((r) => {
      const c = C[r.crop_id];
      const row = { crop_id: r.crop_id, crop: c.crop, sci: c.scientific_name, variety: c.variety, grade: c.evidence_grade, estimate: c.evidence_grade === "E",
        typical_rs_ha: r.sim.p50_rs_ha, loss_pct: Math.round(r.sim.prob_loss * 100),
        harvest_pct: [Math.round(r.rel_yield_low * 100), Math.round(r.rel_yield_high * 100)] };
      if (isFood(c)) { row.per100 = Object.fromEntries(NUTRIENTS.map((n) => [n.key, c[n.key]])); row.perHa = r.nutrition; row.part = c.food_part; food.push(row); seen.add(c.commodity); }
      else income.push(row);
    });
    rec.dropped.forEach((x) => {
      const c = C[x.crop_id];
      if (!isFood(c) || seen.has(c.commodity)) return;
      seen.add(c.commodity);
      notProven.push({ crop_id: c.crop_id, crop: c.crop, sci: c.scientific_name, variety: c.variety, grade: c.evidence_grade, part: c.food_part, why: whyNot(x, c),
        per100: Object.fromEntries(NUTRIENTS.map((n) => [n.key, c[n.key]])) });
    });
    // Stars 1-5: average share of the best value among every food crop on the board, for iron, protein and zinc.
    const all = [...food, ...notProven], best = Object.fromEntries(SCORED.map((k) => [k, Math.max(...all.map((x) => x.per100[k] || 0)) || 1]));
    all.forEach((x) => {
      x.score = SCORED.reduce((a, k) => a + (x.per100[k] || 0) / best[k], 0) / SCORED.length;
      x.stars = Math.max(1, Math.round(x.score * 5));
    });
    food.sort((a, b) => b.score - a.score);
    notProven.sort((a, b) => b.score - a.score);
    const d = D.districts.find((x) => x.district_old_unit === site.district);
    const kvk = (D.kvks || []).filter((k) => k.district_old_unit === site.district);
    return { district: site.district, season: site.season || "any", soil: site.soil_type, ece: [site.ece_low_dsm, site.ece_high_dsm],
      food, income, notProven, best, kvk, hq: d && d.hq_town,
      points: talkingPoints(site, food, income, notProven) };
  }

  // Short sentences a hall organiser can read out. Each one quotes numbers already on the board.
  function talkingPoints(site, food, income, notProven) {
    const p = [], soil = site.soil_type === "unknown" ? "salty" : site.soil_type;
    const top = food[0];
    if (top) {
      const est = food.filter((f) => f.estimate).map((f) => f.crop);
      p.push(`On ${soil} land in ${site.district}${site.season ? ` this ${site.season}` : ""}, ${food.length === 1 ? "one food crop can grow" : `${food.length} food crops can grow`}: ${food.map((f) => f.crop).join(", ")}${est.length ? ` (${est.join(", ")} is an estimate, not yet trialled here)` : ""}.`);
      p.push(`${top.crop}: every 100 g gives ${one(top.per100.iron_mg_100g)} mg iron and ${one(top.per100.protein_g_100g)} g protein.`);
      const ha = food.find((f) => f.perHa && f.perHa.protein_kg_ha != null);
      if (ha) p.push(`One hectare of ${ha.crop} on this land gives about ${fmt(ha.perHa.protein_kg_ha)} kg of protein and ${fmt(ha.perHa.iron_g_ha)} g of iron in a typical year.`);
      const other = food.slice(1).find((f) => f.per100.iron_mg_100g > 0);
      if (other && top.per100.iron_mg_100g > 1.5 * other.per100.iron_mg_100g) p.push(`${top.crop} has about ${(top.per100.iron_mg_100g / other.per100.iron_mg_100g).toFixed(1)} times the iron of ${other.crop}.`);
    } else {
      p.push(`No food crop has proof yet that it grows on this land in ${site.district}${site.season ? ` in ${site.season}` : ""}.`);
    }
    income.slice(0, 1).forEach((r) => p.push(`${r.crop} is grown for money, not food: about ₹${fmt(r.typical_rs_ha)} per hectare in a typical year. Plan food for the family alongside it.`));
    const rich = notProven[0];
    if (rich && (!top || rich.per100.iron_mg_100g > top.per100.iron_mg_100g)) p.push(`${rich.crop} is rich in iron (${one(rich.per100.iron_mg_100g)} mg per 100 g) but ${rich.why}. Ask the KVK before planting it here.`);
    return p;
  }

  const stars = (n) => `<span class="hall-stars" role="img" aria-label="${n} of 5">${"★".repeat(n)}<span>${"★".repeat(5 - n)}</span></span>`;
  function meters(x, best) {
    return NUTRIENTS.map((n) => { const v = x.per100[n.key];
      const w = v == null ? 0 : n.key === "energy_kcal_100g" ? Math.min(100, v / 600 * 100) : v / (best[n.key] || 1) * 100;   // energy bar: share of 600 kcal, display scale only
      return `<div class="hall-m" title="${n.name}: ${n.why}"><span>${n.name}</span><i><b style="width:${w.toFixed(0)}%"></b></i><em>${v == null ? "–" : `${one(v)} ${n.unit}`}</em></div>`; }).join("");
  }
  function card(x, best, kind) {
    const ha = x.perHa && x.perHa.protein_kg_ha != null
      ? `<p class="hall-ha">One hectare here: about <b>${fmt(x.perHa.protein_kg_ha)} kg protein</b>, <b>${fmt(x.perHa.iron_g_ha)} g iron</b> in a typical year.</p>`
      : kind === "food" ? `<p class="hall-ha muted">Food per hectare: not worked out yet (the share of the harvest that is eaten is not sourced).</p>` : "";
    const head = kind === "food"
      ? `<span class="hall-tag ok">Grows here</span>${x.estimate ? '<span class="hall-tag est">estimate</span>' : ""}`
      : `<span class="hall-tag no">Not proven here</span>`;
    const img = x.photo ? `<img class="hall-img" src="${x.photo.src}" alt="${esc(x.photo.caption)}" loading="lazy" title="Photo: ${esc(x.photo.author)}, ${esc(x.photo.licence)} (Wikimedia Commons)">` : "";
    return `<article class="hall-card ${kind}">${img}<header><div><b>${esc(x.crop)}</b><small>${esc(x.variety)}${x.part ? ` · eat the ${esc(x.part)}` : ""}</small></div>${stars(x.stars)}</header>
      <div class="hall-tags">${head}</div>
      <div class="hall-ms"><small class="hall-per">In every 100 g</small>${meters(x, best)}</div>
      ${ha}${kind === "notproven" ? `<p class="hall-why">${esc(x.why[0].toUpperCase() + x.why.slice(1))}.</p>` : ""}</article>`;
  }

  // b: bulletin(); opts.srcLink(id) -> html for a source link (page's own helper).
  function render(b, opts) {
    const photos = (opts && opts.photos) || {};
    [...b.food, ...b.notProven].forEach((x) => { x.photo = photos[x.sci] || null; });
    const src = (opts && opts.srcLink) || esc, soil = b.soil === "unknown" ? "mixed / not sure" : b.soil;
    const kvk = b.kvk.length ? b.kvk.map((k) => `${esc(k.kvk)} · ${esc(k.phone || "")}`).join("<br>") : "No KVK listed for this district yet: use the region's KVK.";
    return `<div class="hall">
      <div class="hall-head"><span class="hall-pin" aria-hidden="true"></span><div><small>Community hall · nutrition awareness board</small>
        <h3>${esc(b.district)} · ${esc(SEASON[b.season] || b.season)}</h3><p>${esc(soil)} soil · salt ${b.ece[0]}–${b.ece[1]} dS/m</p></div></div>
      <section class="hall-points"><h4>What to tell people</h4><ol>${b.points.map((t) => `<li>${esc(t)}</li>`).join("")}</ol></section>
      <section><h4>Food crops ranked for nutrition <small>★ = iron, protein and zinc compared with the best crop on this board</small></h4>
        ${b.food.length ? `<div class="hall-grid">${b.food.map((x) => card(x, b.best, "food")).join("")}</div>` : '<p class="muted">No food crop has proof it grows on this land in this season.</p>'}</section>
      ${b.income.length ? `<section><h4>Grown here for money, not food</h4><ul class="hall-inc">${b.income.map((r) => `<li><b>${esc(r.crop)}</b> ${esc(r.variety)} · about ₹${fmt(r.typical_rs_ha)} per hectare in a typical year</li>`).join("")}</ul></section>` : ""}
      ${b.notProven.length ? `<section><h4>Good food, but not proven on this land</h4><div class="hall-grid">${b.notProven.map((x) => card(x, b.best, "notproven")).join("")}</div></section>` : ""}
      <section class="hall-foot"><div><h4>Why these nutrients</h4><ul>${NUTRIENTS.map((n) => `<li><b>${n.name}</b>: ${n.why}</li>`).join("")}</ul></div>
        <div><h4>Programme details</h4><p>Date, place and organiser: filled in by the hall. Seeds and advice: ${kvk}</p>
        <p class="muted">Food values: IFCT 2017 (${src("ifct_2017")}), per 100 g as harvested. Which crops grow: the Cropwise engine (same check as the crop recommender).</p></div></section>
    </div>`;
  }

  // Plain-text notice for printing or pasting into a programme letter.
  function text(b) {
    const L = [`NUTRITION AWARENESS · ${b.district} · ${SEASON[b.season] || b.season}`, "Community hall programme. Date / place / organiser: ____________", "",
      "What to tell people:", ...b.points.map((t, i) => `${i + 1}. ${t}`), "", "Food crops ranked for nutrition (stars = iron, protein, zinc):"];
    b.food.forEach((x) => L.push(`  ${"*".repeat(x.stars)} ${x.crop} (${x.variety}): per 100 g ${one(x.per100.iron_mg_100g)} mg iron, ${one(x.per100.protein_g_100g)} g protein, ${one(x.per100.zinc_mg_100g)} mg zinc`));
    if (!b.food.length) L.push("  none proven on this land in this season");
    b.notProven.forEach((x) => L.push(`  Not proven here: ${x.crop}: ${x.why}`));
    b.income.forEach((r) => L.push(`  For money, not food: ${r.crop} (${r.variety})`));
    L.push("", ...NUTRIENTS.map((n) => `${n.name}: ${n.why}`), "", b.kvk.length ? `Seeds and advice: ${b.kvk.map((k) => `${k.kvk}, ${k.phone}`).join("; ")}` : "Seeds and advice: the region's KVK", "Food values: IFCT 2017 (ICMR-NIN). Crops: Cropwise engine.");
    return L.join("\n");
  }

  // Board styles: page tokens with fallbacks, so both dashboards can host it.
  const CSS = `.hall{display:grid;gap:14px;color:var(--ink,#1B1A17)}
.hall h3{margin:0;font-size:20px}.hall h4{margin:0 0 8px;font-size:14px}.hall h4 small{font-weight:400;color:var(--muted,#5E5A50);margin-left:6px}
.hall .muted{color:var(--muted,#5E5A50)}
.hall-head{display:flex;gap:12px;align-items:center;padding:12px 14px;border-radius:8px;background:var(--hall-head,#1F3D2B);color:#FAF7F0}
.hall-head small{opacity:.8;font-size:12px;letter-spacing:.04em;text-transform:uppercase}.hall-head p{margin:2px 0 0;font-size:13px;opacity:.85}
.hall-pin{width:12px;height:12px;border-radius:50%;background:#D9B550;box-shadow:0 0 0 3px rgba(217,181,80,.3);flex:none}
.hall-points{background:var(--hall-note,#F4E7BE);border-radius:8px;padding:12px 14px 6px}
.hall-points ol{margin:0;padding-left:20px;display:grid;gap:6px;font-size:14px;line-height:1.45}
.hall-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.hall-card{background:var(--hall-card,#FAF7F0);border:1px solid var(--rule,rgba(74,51,38,.12));border-radius:8px;padding:12px;display:grid;gap:8px;align-content:start}
.hall-card.notproven{background:transparent;border-style:dashed}
.hall-img{width:calc(100% + 24px);margin:-12px -12px 0;height:120px;object-fit:cover;border-radius:8px 8px 0 0;display:block}
.hall-card.notproven .hall-m i b{background:#9A958A}
.hall-card header{display:flex;justify-content:space-between;gap:8px;align-items:start}.hall-card header b{display:block;font-size:15px}.hall-card header small{color:var(--muted,#5E5A50);font-size:12px}
.hall-stars{color:#C9A22E;letter-spacing:1px;white-space:nowrap}.hall-stars span{color:rgba(74,51,38,.18)}
.hall-tags{display:flex;gap:6px;flex-wrap:wrap}.hall-tag{font-size:11.5px;padding:1px 8px;border-radius:999px}
.hall-tag.ok{background:#E9F3E4;color:#1F3D2B}.hall-tag.no{background:#E6DFD0;color:#4A3326}.hall-tag.est{background:#F4E7BE;color:#6B5210}
.hall-ms{display:grid;gap:4px}.hall-per{font-size:11.5px;color:var(--muted,#5E5A50)}
.hall-m{display:grid;grid-template-columns:62px 1fr 64px;gap:8px;align-items:center;font-size:12.5px}
.hall-m i{display:block;height:7px;border-radius:4px;background:rgba(74,51,38,.1);overflow:hidden}.hall-m i b{display:block;height:100%;background:var(--hall-bar,#2F6B3A);border-radius:4px}
.hall-m em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}
.hall-ha,.hall-why{margin:0;font-size:12.5px;line-height:1.45}
.hall-inc{margin:0;padding-left:18px;font-size:13px;line-height:1.6}
.hall-foot{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;font-size:13px;line-height:1.5;border-top:1px solid var(--rule,rgba(74,51,38,.12));padding-top:12px}
.hall-foot ul{margin:0;padding-left:18px}.hall-foot p{margin:0 0 6px}`;
  let styled = false;
  function mountStyles() { if (styled || typeof document === "undefined") return; styled = true; document.head.insertAdjacentHTML("beforeend", `<style>${CSS}</style>`); }

  return { NUTRIENTS, bulletin, render, text, mountStyles };
});
