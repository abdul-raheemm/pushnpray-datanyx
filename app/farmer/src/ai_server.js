/* Cropwise AI routes (server side). The page sends FACTS computed by its own engine; the AI only words them.
 * Every number in a reply must already appear in FACTS (checkNumbers); otherwise the reply is retried once with a
 * stricter instruction, and if it still fails the page shows its own plain summary. English only (DECISIONS #27).
 */
export const MODEL = "@cf/meta/llama-3.3-70b-instruct-fp8-fast";
export const MAX_FACTS = 24_000;          // characters of FACTS JSON accepted from the page
export const MAX_QUESTION = 300;

// ---------- number check ----------
export function numbersIn(text) {
  return (String(text).match(/\d[\d,]*(?:\.\d+)?/g) || []).map((s) => s.replace(/,/g, "")).filter((s) => s && s !== ".");
}
export function allowedNumbers(facts) {
  const set = new Set();
  const add = (n) => {
    if (!Number.isFinite(n)) return;
    const a = Math.abs(n);
    [a, Math.round(a), Math.round(a * 10) / 10, Math.round(a * 100) / 100].forEach((v) => set.add(String(v)));
  };
  const walk = (v) => {
    if (typeof v === "number") add(v);
    else if (typeof v === "string") numbersIn(v).forEach((s) => add(Number(s)));
    else if (v && typeof v === "object") Object.entries(v).forEach(([k, x]) => { numbersIn(k).forEach((s) => add(Number(s))); walk(x); });
  };
  walk(facts);
  for (let i = 0; i <= 12; i++) set.add(String(i));     // counts and list positions ("3 crops", "1.")
  return set;
}
export function checkNumbers(text, allowed) {
  const unknown = numbersIn(text).filter((s) => !allowed.has(String(Math.abs(Number(s)))));
  return { ok: unknown.length === 0, unknown: [...new Set(unknown)] };
}

// ---------- prompts ----------
const RULES = `FACTS.ranked lists the crops that suit the conditions in FACTS.inputs (district, soil, salinity, season, water), best first; FACTS.left_out lists crops that do not, with reasons. Use them to answer "which crop" questions.
For rain-fed or water questions use rain_fed_check as given; do not compare rainfall numbers yourself.
Use ONLY the FACTS JSON. Copy every number exactly as it appears in FACTS (same digits); never calculate, round, convert or estimate a new number.
If FACTS do not contain what is asked, say "insufficient data" and name what is missing. Mark estimates (estimate: true) as estimates.
Money is in rupees: write "Rs 82,586 per ha" style. After a claim, cite its source in square brackets with one id per bracket, e.g. [ceda_agmarknet] [cssri_manual_2017], using ids from FACTS.sources or the source_ids fields. Never write the words source_id.
Plain, short English for researchers and officials. No markdown headings.`;
const PROMPTS = {
  answer: `You are Cropwise, an assistant for salt-affected farmland in Gujarat, India. Answer the QUESTION in 2-6 sentences or a short list. ${RULES}`,
  explain: `Explain in 2-4 sentences why FACTS.focus crop has its rank: use its score parts (profit, risk, nutrition, evidence), the crop above or below it, and its biggest risk driver. ${RULES}`,
  brief: `Write a district brief for government officials from FACTS. Return JSON with string fields summary, best_options, risks, reclaim_or_switch, data_gaps (each 1-4 sentences). ${RULES}`,
};
export const BRIEF_SCHEMA = {
  type: "object",
  properties: { summary: { type: "string" }, best_options: { type: "string" }, risks: { type: "string" }, reclaim_or_switch: { type: "string" }, data_gaps: { type: "string" } },
  required: ["summary", "best_options", "risks", "reclaim_or_switch", "data_gaps"],
};
const INTENT_SCHEMA = (choices) => ({
  type: "object",
  properties: {
    kind: { type: "string", enum: ["farming", "off_topic"] },
    district: { type: ["string", "null"], enum: [...choices.districts, null] },
    soil: { type: ["string", "null"], enum: ["saline", "sodic", "unknown", null] },
    ece_low: { type: ["number", "null"] }, ece_high: { type: ["number", "null"] },
    season: { type: ["string", "null"], enum: ["kharif", "rabi", "zaid", null] },
    water: { type: ["string", "null"], enum: ["well", "canal", "rain", null] },
    crop_ids: { type: "array", items: { type: "string", enum: choices.crops.map((c) => c.id) } },
  },
  required: ["kind", "district", "soil", "ece_low", "ece_high", "season", "water", "crop_ids"],
});
const INTENT_PROMPT = (choices) => `Read a question about farming on salt-affected land in Gujarat and fill the form. Only record what the question states; use null when not stated.
kind: "farming" for anything about crops, soil, salinity, water, prices, seed, districts or this tool in Gujarat; otherwise "off_topic".
district must be one of: ${choices.districts.join(", ")} (map Ahmedabad->Ahmadabad, Kutch/Bhuj->Kachchh, Mahesana->Mehsana, Anand->Kheda, Porbandar->Junagadh, Morbi->Rajkot).
crop_ids: ids of crops the question names, from: ${choices.crops.map((c) => `${c.id} (${c.name})`).join("; ")}. Generic "cotton" means all cotton ids; "wheat" -> wheat ids; "mustard" -> mustard ids.
ece_low/ece_high: soil salinity in dS/m only if a number is given.`;

export const OFF_TOPIC = "I can only help with crops and salt-affected farmland in Gujarat, using Cropwise data.";

// ---------- validation of what the page sends ----------
export function readChoices(c) {
  const ok = c && Array.isArray(c.districts) && Array.isArray(c.crops) && c.districts.length <= 60 && c.crops.length <= 80
    && c.districts.every((d) => typeof d === "string" && d.length < 40)
    && c.crops.every((x) => x && typeof x.id === "string" && x.id.length < 40 && typeof x.name === "string" && x.name.length < 80);
  return ok ? { districts: c.districts, crops: c.crops.map((x) => ({ id: x.id, name: x.name })) } : null;
}
export function cleanIntent(raw, choices) {
  const r = raw && typeof raw === "object" ? raw : {};
  const pick = (v, ok) => (ok.includes(v) ? v : null);
  const num = (v) => (typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 60 ? v : null);
  let lo = num(r.ece_low), hi = num(r.ece_high);
  if (lo != null && hi != null && hi < lo) [lo, hi] = [hi, lo];
  return {
    kind: r.kind === "off_topic" ? "off_topic" : "farming",
    district: pick(r.district, choices.districts), soil: pick(r.soil, ["saline", "sodic", "unknown"]),
    ece_low: lo, ece_high: hi, season: pick(r.season, ["kharif", "rabi", "zaid"]), water: pick(r.water, ["well", "canal", "rain"]),
    crop_ids: Array.isArray(r.crop_ids) ? [...new Set(r.crop_ids.filter((id) => choices.crops.some((c) => c.id === id)))] : [],
  };
}

// ---------- model calls ----------
async function run(env, system, user, schema) {
  const out = await env.AI.run(MODEL, {
    messages: [{ role: "system", content: system }, { role: "user", content: user }],
    ...(schema ? { response_format: { type: "json_schema", json_schema: schema } } : {}),
    max_tokens: schema ? 700 : 450, temperature: 0.1,
  });
  const body = out.response;
  return schema ? (typeof body === "string" ? JSON.parse(body) : body) : String(body || "").trim();
}

export async function intent(env, question, choices) {
  // If the model cannot fill the form, continue with an empty one: the answer step then works from the page's own context.
  const raw = await run(env, INTENT_PROMPT(choices), question, INTENT_SCHEMA(choices)).catch(() => ({ kind: "farming" }));
  const i = cleanIntent(raw, choices);
  return i.kind === "off_topic" ? { ...i, reply: OFF_TOPIC } : i;
}

// kind: "answer" | "explain" | "brief". Returns {checked, answer?|sections?, unknown?}
export async function wordFacts(env, kind, facts, question) {
  const allowed = allowedNumbers(facts);
  const user = `${question ? `QUESTION: ${question}\n` : ""}FACTS: ${JSON.stringify(facts)}`;
  let last = null;
  for (const strict of [false, true]) {
    const system = PROMPTS[kind] + (strict ? `\nYour previous reply used numbers that are not in FACTS (${last.join(", ")}). Use only numbers that appear in FACTS.` : "");
    if (kind === "brief") {
      const raw = await run(env, system, user, BRIEF_SCHEMA);
      const sections = Object.fromEntries(Object.keys(BRIEF_SCHEMA.properties).map((k) => [k, typeof raw?.[k] === "string" ? raw[k].trim() : ""]));
      const res = checkNumbers(Object.values(sections).join("\n"), allowed);
      if (res.ok) return { checked: true, sections };
      last = res.unknown;
    } else {
      const text = await run(env, system, user);
      const res = checkNumbers(text, allowed);
      if (res.ok && text) return { checked: true, answer: text };
      last = res.unknown;
    }
  }
  return { checked: false, unknown: last };
}
