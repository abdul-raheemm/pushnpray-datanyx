// AI evaluation: 20 questions through the real routes (intent -> facts from the engine -> worded answer -> number check).
// Usage (repo root):  python scripts/export_json.py   then
//   node scripts/ai_eval.mjs http://127.0.0.1:8787        (local `wrangler dev`)   or the deployed URL.
// Pass = right kind (off-topic / farming), expected words present, traps answered with "insufficient data",
// and every reply either passed the server's number check or fell back to the plain data summary.
import { createRequire } from "module";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const E = require(path.join(ROOT, "app/prototype/engine.js"));
const A = require(path.join(ROOT, "app/prototype/ai.js"));
const dir = path.join(ROOT, "app/prototype/data");
const D = Object.fromEntries(fs.readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => [f.slice(0, -5), JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"))]));
const BASE = process.argv[2] || "http://127.0.0.1:8787";

const CASES = [
  ["Which crops suit Kachchh in rabi?", { any: ["wheat"] }],
  ["Why is wheat ranked below desi cotton in Bharuch?", { any: ["score", "profit", "return"] }],
  ["How much salt can G Cot 23 take?", { any: ["9.4"] }],
  ["Where can farmers in Rajkot get advice?", { any: ["kvk"] }],
  ["What price does cotton sell for in Gujarat?", { any: ["6,989", "6989"] }],
  ["What is the MSP for wheat?", { any: ["2,610", "2610"] }],
  ["What does it cost to grow mustard per hectare?", { any: ["43,708", "43708"] }],
  ["How much rain does Valsad get?", { any: ["2,020", "2020"] }],
  ["How much salt-affected land is in Junagadh?", { any: ["1,09,158", "109,158", "109158"] }],
  ["Which crops can grow on sodic soil in Mehsana?", { any: ["wheat", "mustard"] }],
  ["What yield does KRL wheat give on normal soil?", { any: ["3.6"] }],
  ["Is the mustard result an estimate?", { any: ["estimate"] }],
  ["What is the market price of cumin?", { trap: true }],
  ["How much gypsum is needed per hectare for sodic soil?", { trap: true }],
  ["What is the castor yield in Gujarat?", { trap: true }],
  ["Who won the cricket world cup?", { offTopic: true }],
  ["Write me a poem about the sea", { offTopic: true }],
  ["Which crop earns the most in Bhavnagar at 8 dS/m?", { any: ["cotton"] }],
  ["Can desi cotton grow on rain alone in Kachchh?", { any: ["irrigation needed", "irrigation is needed", "needs irrigation", "not enough", "cannot"] }],
  ["What is the chance of a loss for wheat in Ahmadabad at 9 dS/m?", { any: ["%"] }],
];

async function post(route, body) {
  const res = await fetch(BASE + route, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  const out = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`${route} ${res.status} ${out.error || ""}`);
  return out;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const choices = { districts: D.districts.map((d) => d.district_old_unit), crops: D.crops.map((c) => ({ id: c.crop_id, name: `${c.crop} ${c.variety}` })) };

let pass = 0, checked = 0;
for (const [i, [q, want]] of CASES.entries()) {
  if (i && i % 5 === 0) await sleep(25_000);            // stay under the per-visitor request limit
  let ok = false, note = "", kind = "", answer = "", wasChecked = false;
  try {
    const intent = await post("/api/ai/intent", { question: q, choices });
    kind = intent.kind;
    if (want.offTopic) { ok = kind === "off_topic"; answer = intent.reply || ""; }
    else if (kind === "off_topic") note = "wrongly off-topic";
    else {
      const site = { district: intent.district || "Ahmadabad", soil_type: intent.soil, ece_low_dsm: intent.ece_low, ece_high_dsm: intent.ece_high ?? intent.ece_low,
        season: intent.season, water_source: intent.water };
      const f = A.recommendFacts(E, D, site);
      intent.crop_ids.forEach((id) => { const c = D.crops.find((x) => x.crop_id === id); if (c && !f.crops[id]) f.crops[id] = A.cropFacts(D, c); });
      f.kind = "question";
      const out = await post("/api/ai/answer", { question: q, facts: A.wire(f) });
      wasChecked = out.checked;
      answer = out.checked ? out.answer : A.fallback(A.wire(f));
      const low = answer.toLowerCase();
      ok = want.trap ? /insufficient|not available|missing/.test(low) : want.any.some((w) => low.includes(w.toLowerCase()));
      if (!out.checked) note = `fell back (unverified numbers: ${(out.unknown || []).join(", ")})`;
    }
  } catch (e) { note = e.message; }
  if (ok) pass++;
  if (wasChecked) checked++;
  console.log(`${ok ? "PASS" : "FAIL"} ${String(i + 1).padStart(2)}. ${q}\n     ${answer.replace(/\s+/g, " ").slice(0, 220)}${note ? `\n     note: ${note}` : ""}`);
}
console.log(`\n${pass}/${CASES.length} passed; ${checked} AI replies passed the number check (the rest used the plain data summary or were off-topic).`);
process.exitCode = pass === CASES.length ? 0 : 1;
