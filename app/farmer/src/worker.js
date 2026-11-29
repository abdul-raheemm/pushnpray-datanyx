/* Cropwise farmer voice Worker.
 * Serves the farmer page (./public, built by scripts/build_dashboard.py) and two API routes:
 *   POST /api/voice       audio (multipart "file", Gujarati speech) -> Sarvam speech-to-text -> Workers AI -> slots
 *   POST /api/understand  {"text": "..."} typed English or Gujarati -> Workers AI -> slots
 * The Sarvam key lives only in the Worker secret SARVAM_API_KEY (wrangler secret put). It never reaches the page.
 * The AI only fills a fixed form; it never writes advice. Advice text comes from reviewed templates in the page.
 */
import { intent, wordFacts, readChoices, MAX_FACTS, MAX_QUESTION } from "./ai_server.js";

const SARVAM_STT = "https://api.sarvam.ai/speech-to-text";
const SARVAM_TRANSLATE = "https://api.sarvam.ai/translate";
const INDIC = /[\u0900-\u0DFF]/;   // Devanagari ... Sinhala blocks: typed text in an Indian script gets translated first
const MODEL = "@cf/meta/llama-3.3-70b-instruct-fp8-fast";
const MAX_AUDIO_BYTES = 1_500_000;   // about 30 s of browser Opus; Sarvam's synchronous limit is 30 s
const MAX_TEXT = 600;
const LANGS = ["gu-IN", "hi-IN", "en-IN"];   // farmer page languages

// Old (CSSRI 2017) district units the engine knows. The AI must pick one of these or null.
export const DISTRICTS = ["Kachchh", "Banaskantha", "Ahmadabad", "Mehsana", "Surendranagar", "Junagadh", "Bhavnagar",
  "Jamnagar", "Bharuch", "Rajkot", "Amreli", "Kheda", "Surat", "Valsad", "Vadodara"];
const SIGNS = ["white_crust", "salty", "hard_soil", "cracks", "waterlogging", "crop_burn", "unknown"];
const INTENTS = ["recommend", "check_crop", "profit", "seed", "other"];
const LANDS = ["vigha", "bigha", "guntha", "acre", "hectare"];   // captured as said; no conversion is done (factors vary, CONTEXT §land units)

// New districts -> the old (CSSRI 2017) unit they were carved from, so "Navsari" or "Porbandar" still finds salt data.
// Only districts with ONE parent inside our 15 units. Two-parent districts (Patan, Gandhinagar, Botad, Morbi, Mahisagar)
// and those carved from units with no salt data (Aravalli, Dahod) stay unset: the farmer taps the district.
// Source: Wikipedia "List of districts of Gujarat", History section (source_id wikipedia_gujarat_district_hqs), read 2026-11-29.
export const NEW_DISTRICTS = {
  "vav-tharad": "Banaskantha", "vav tharad": "Banaskantha", anand: "Kheda", "chhota udaipur": "Vadodara", "chhotaudepur": "Vadodara",
  narmada: "Bharuch", navsari: "Valsad", tapi: "Surat", "devbhoomi dwarka": "Jamnagar", "devbhumi dwarka": "Jamnagar", dwarka: "Jamnagar",
  "gir somnath": "Junagadh", porbandar: "Junagadh",
};
// Spellings of the old units themselves.
const OLD_SPELLINGS = { kutch: "Kachchh", kutchh: "Kachchh", bhuj: "Kachchh", ahmedabad: "Ahmadabad", mahesana: "Mehsana", banaskanta: "Banaskantha" };
export function mapPlace(name) {
  if (typeof name !== "string") return null;
  const k = name.trim().toLowerCase().replace(/\s+district$/, "").replace(/\s+/g, " ");
  return DISTRICTS.find((d) => d.toLowerCase() === k) || OLD_SPELLINGS[k] || NEW_DISTRICTS[k] || null;
}

export const SCHEMA = {
  type: "object",
  properties: {
    district: { type: ["string", "null"], enum: [...DISTRICTS, null] },
    soil_signs: { type: "array", items: { type: "string", enum: SIGNS } },
    water: { type: ["string", "null"], enum: ["well", "canal", "rain", null] },
    water_salty: { type: ["boolean", "null"] },
    season: { type: ["string", "null"], enum: ["kharif", "rabi", "zaid", null] },
    crop_now: { type: ["string", "null"] },
    crop_asked: { type: ["string", "null"] },
    land_size: { type: ["number", "null"] },
    land_unit: { type: ["string", "null"], enum: [...LANDS, null] },
    place_said: { type: ["string", "null"] },
    ece: { type: ["number", "null"] },
    intent: { type: "string", enum: INTENTS },
  },
  required: ["district", "soil_signs", "water", "water_salty", "season", "crop_now", "crop_asked", "land_size", "land_unit", "ece", "intent", "place_said"],
};

const SYSTEM = `You fill a form from what a farmer in Gujarat said (translated to English, sometimes with Gujarati words).
Only record what the farmer actually said. If something was not said, use null (or [] for soil_signs). Never guess.
district: one of ${DISTRICTS.join(", ")}, only if the farmer names one of these. Map spellings (Ahmedabad -> Ahmadabad, Kutch -> Kachchh, Bhuj -> Kachchh, Mahesana -> Mehsana).
place_said: the district or town name exactly as the farmer said it (in English letters), whether or not it is in that list; null if none. If it is not in the list, set district null; never pick a nearby district.
If the farmer corrects themselves ("not X, it is Y"), use Y.
soil_signs: white_crust (white salt layer), salty (says soil/land is salty), hard_soil, cracks, waterlogging (water stands after rain),
crop_burn (crop dries/burns at edges), unknown (farmer says they do not know the soil).
water: well, canal or rain. water_salty: true only if they say the irrigation water is salty/khara.
season: kharif (monsoon), rabi (winter), zaid (summer). crop_now: crop they grow now or grew last. crop_asked: crop they ask about.
land_size and land_unit (vigha, bigha, guntha, acre, hectare). ece: soil test EC number only if they quote a soil test.
intent: recommend (which crop / what to grow), check_crop (will crop X grow), profit (how much will I earn), seed (where to get seed), other.`;

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
const fail = (status, error) => json({ error }, status);

// Keep only values the schema allows; the model is asked for JSON but nothing is trusted unchecked.
export function clean(raw) {
  const r = raw && typeof raw === "object" ? raw : {};
  const pick = (v, ok) => (ok.includes(v) ? v : null);
  const num = (v) => (typeof v === "number" && Number.isFinite(v) && v >= 0 && v < 10000 ? v : null);
  const str = (v) => (typeof v === "string" && v.trim() && v.length < 60 ? v.trim() : null);
  return {
    district: pick(r.district, DISTRICTS) || mapPlace(r.place_said),
    place_said: str(r.place_said),
    soil_signs: Array.isArray(r.soil_signs) ? [...new Set(r.soil_signs.filter((s) => SIGNS.includes(s)))] : [],
    water: pick(r.water, ["well", "canal", "rain"]),
    water_salty: typeof r.water_salty === "boolean" ? r.water_salty : null,
    season: pick(r.season, ["kharif", "rabi", "zaid"]),
    crop_now: str(r.crop_now), crop_asked: str(r.crop_asked),
    land_size: num(r.land_size), land_unit: pick(r.land_unit, LANDS),
    ece: num(r.ece) !== null && r.ece <= 60 ? r.ece : null,
    intent: pick(r.intent, INTENTS) || "other",
  };
}

async function understand(env, text) {
  const out = await env.AI.run(MODEL, {
    messages: [{ role: "system", content: SYSTEM }, { role: "user", content: text }],
    response_format: { type: "json_schema", json_schema: SCHEMA },
    max_tokens: 300, temperature: 0,
  });
  const body = typeof out.response === "string" ? JSON.parse(out.response) : out.response;
  return clean(body);
}

// Browsers label recordings "audio/webm;codecs=opus" (Android/desktop) or "audio/mp4" (iPhone); Sarvam rejects any type
// with parameters ("Invalid file type"). Send the bare type, or one taken from the file name, else a generic binary type.
const AUDIO_TYPES = ["audio/webm", "video/webm", "audio/ogg", "audio/opus", "audio/mp4", "audio/x-m4a", "audio/aac", "audio/mpeg", "audio/wav", "audio/x-wav", "audio/flac", "audio/amr"];
const BY_EXT = { webm: "audio/webm", ogg: "audio/ogg", m4a: "audio/mp4", mp4: "audio/mp4", aac: "audio/aac", mp3: "audio/mpeg", wav: "audio/wav", flac: "audio/flac" };
export function audioType(type, name) {
  const bare = String(type || "").split(";")[0].trim().toLowerCase().replace(/^video\/mp4$/, "audio/mp4");
  return AUDIO_TYPES.includes(bare) ? bare : BY_EXT[String(name || "").split(".").pop().toLowerCase()] || "application/octet-stream";
}

async function sarvam(env, file, mode, lang) {
  const form = new FormData();
  form.append("file", file, file.name || "speech.webm");
  form.append("model", "saaras:v4");
  form.append("mode", mode);
  if (mode === "transcribe") form.append("language_code", lang);
  const res = await fetch(SARVAM_STT, { method: "POST", headers: { "api-subscription-key": env.SARVAM_API_KEY }, body: form });
  if (!res.ok) {
    const why = res.status === 402 ? "Speech service credits are used up." : res.status === 429 ? "Too many requests; wait a few seconds."
      : res.status === 400 ? "The recording could not be read. Try again, closer to the phone." : "Speech service is not responding.";
    throw Object.assign(new Error(why), { status: res.status === 400 ? 400 : 502 });
  }
  const out = await res.json();
  return { transcript: out.transcript || "", language_code: out.language_code || null };
}

// Typed text in an Indian script -> English for the form-filler (mayura:v1 detects the source language itself).
async function toEnglish(env, text) {
  if (!INDIC.test(text) || !env.SARVAM_API_KEY) return text;
  const res = await fetch(SARVAM_TRANSLATE, { method: "POST", headers: { "api-subscription-key": env.SARVAM_API_KEY, "content-type": "application/json" },
    body: JSON.stringify({ input: text, source_language_code: "auto", target_language_code: "en-IN", model: "mayura:v1", mode: "formal" }) });
  if (!res.ok) return text;   // the form-filler still gets the original words
  return (await res.json()).translated_text || text;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
    if (url.pathname === "/api/health") return json({ ok: true, ai: Boolean(env.AI), voice: Boolean(env.SARVAM_API_KEY) });
    if (request.method !== "POST") return fail(405, "Use POST.");
    // Public site: 12 requests a minute per phone (random id the page keeps) and 60 per connection, so a hall or
    // college Wi-Fi sharing one IP still works. Both keys are used only for counting, never stored by us.
    const ip = request.headers.get("cf-connecting-ip") || "anon", dev = request.headers.get("x-cw-device") || "";
    const busy = async (lim, key) => lim && !(await lim.limit({ key })).success;
    if (await busy(env.IP_LIMITER, ip) || await busy(env.AI_LIMITER, /^[A-Za-z0-9-]{8,64}$/.test(dev) ? `d:${dev}` : `ip:${ip}`))
      return fail(429, "Too many requests. Wait a minute and try again.");
    try {
      if (url.pathname.startsWith("/api/ai/")) {
        const body = await request.json().catch(() => null);
        if (!body || typeof body !== "object") return fail(400, "Send JSON.");
        if (url.pathname === "/api/ai/intent") {
          const choices = readChoices(body.choices);
          if (typeof body.question !== "string" || !body.question.trim() || !choices) return fail(400, "Send question and choices.");
          if (body.question.length > MAX_QUESTION) return fail(413, `Keep the question under ${MAX_QUESTION} characters.`);
          return json(await intent(env, body.question, choices));
        }
        const kind = { "/api/ai/answer": "answer", "/api/ai/explain": "explain", "/api/ai/brief": "brief" }[url.pathname];
        if (!kind) return fail(404, "Unknown AI route.");
        const factsText = JSON.stringify(body.facts || null);
        if (!body.facts || typeof body.facts !== "object" || factsText.length > MAX_FACTS) return fail(400, "Send facts (an object, not too large).");
        if (kind === "answer" && (typeof body.question !== "string" || !body.question.trim() || body.question.length > MAX_QUESTION)) return fail(400, "Send a short question.");
        return json(await wordFacts(env, kind, body.facts, kind === "answer" ? body.question : null));
      }
      if (url.pathname === "/api/understand") {
        const { text } = await request.json().catch(() => ({}));
        if (typeof text !== "string" || !text.trim()) return fail(400, "Send {\"text\": \"...\"}.");
        if (text.length > MAX_TEXT) return fail(413, `Keep it under ${MAX_TEXT} characters.`);
        const english = await toEnglish(env, text);
        return json({ text, text_en: english === text ? "" : english, slots: await understand(env, english) });
      }
      if (url.pathname === "/api/voice") {
        if (!env.SARVAM_API_KEY) return fail(503, "Voice is not set up yet (missing SARVAM_API_KEY). Use the buttons.");
        const form = await request.formData().catch(() => null);
        const raw = form && form.get("file");
        if (!raw || typeof raw === "string") return fail(400, "Send the recording as multipart field \"file\".");
        const file = new File([await raw.arrayBuffer()], raw.name || "speech.webm", { type: audioType(raw.type, raw.name) });
        if (file.size > MAX_AUDIO_BYTES) return fail(413, "Recording too long. Keep it under 25 seconds.");
        if (file.size < 1000) return fail(400, "Recording is empty. Hold the button and speak.");
        // The spoken language is detected, whatever language the page is in (Sarvam: 22 Indian languages + English):
        // "translate" gives English for the form-filler; "transcribe" with "unknown" gives the farmer's own words.
        const hint = LANGS.includes(form.get("lang")) ? form.get("lang") : null;
        const [tr, own] = await Promise.all([sarvam(env, file, "translate"), sarvam(env, file, "transcribe", "unknown")]);
        const spoken = own.language_code || hint;
        const english = (spoken === "en-IN" ? own.transcript || tr.transcript : tr.transcript || "").trim();
        if (!english) return json({ heard: own.transcript, heard_en: "", spoken, slots: clean({}) });
        return json({ heard: own.transcript, heard_en: english, spoken, slots: await understand(env, english) });
      }
      return fail(404, "Unknown API route.");
    } catch (err) {
      return fail(err.status || 500, err.status ? err.message : "Something went wrong. Use the buttons below.");
    }
  },
};
