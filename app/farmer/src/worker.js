/* Cropwise farmer voice Worker.
 * Serves the farmer page (./public, built by scripts/build_dashboard.py) and two API routes:
 *   POST /api/voice       audio (multipart "file", Gujarati speech) -> Sarvam speech-to-text -> Workers AI -> slots
 *   POST /api/understand  {"text": "..."} typed English or Gujarati -> Workers AI -> slots
 * The Sarvam key lives only in the Worker secret SARVAM_API_KEY (wrangler secret put). It never reaches the page.
 * The AI only fills a fixed form; it never writes advice. Advice text comes from reviewed templates in the page.
 */
import { intent, wordFacts, readChoices, MAX_FACTS, MAX_QUESTION } from "./ai_server.js";

const SARVAM_STT = "https://api.sarvam.ai/speech-to-text";
const MODEL = "@cf/meta/llama-3.3-70b-instruct-fp8-fast";
const MAX_AUDIO_BYTES = 1_500_000;   // about 30 s of browser Opus; Sarvam's synchronous limit is 30 s
const MAX_TEXT = 600;
const LANGS = ["gu-IN", "hi-IN", "en-IN"];   // farmer page languages

// Old (CSSRI 2017) district units the engine knows. The AI must pick one of these or null.
export const DISTRICTS = ["Kachchh", "Banaskantha", "Ahmadabad", "Mehsana", "Surendranagar", "Junagadh", "Bhavnagar",
  "Jamnagar", "Bharuch", "Rajkot", "Amreli", "Kheda", "Surat", "Valsad", "Vadodara"];
const SIGNS = ["white_crust", "salty", "hard_soil", "cracks", "waterlogging", "crop_burn", "unknown"];
const INTENTS = ["recommend", "check_crop", "profit", "seed", "other"];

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
    land_unit: { type: ["string", "null"], enum: ["vigha", "acre", "hectare", null] },
    ece: { type: ["number", "null"] },
    intent: { type: "string", enum: INTENTS },
  },
  required: ["district", "soil_signs", "water", "water_salty", "season", "crop_now", "crop_asked", "land_size", "land_unit", "ece", "intent"],
};

const SYSTEM = `You fill a form from what a farmer in Gujarat said (translated to English, sometimes with Gujarati words).
Only record what the farmer actually said. If something was not said, use null (or [] for soil_signs). Never guess.
district: one of ${DISTRICTS.join(", ")}. Map spellings (Ahmedabad -> Ahmadabad, Kutch -> Kachchh, Bhuj -> Kachchh, Mahesana -> Mehsana).
If the farmer corrects themselves ("not X, it is Y"), use Y.
soil_signs: white_crust (white salt layer), salty (says soil/land is salty), hard_soil, cracks, waterlogging (water stands after rain),
crop_burn (crop dries/burns at edges), unknown (farmer says they do not know the soil).
water: well, canal or rain. water_salty: true only if they say the irrigation water is salty/khara.
season: kharif (monsoon), rabi (winter), zaid (summer). crop_now: crop they grow now or grew last. crop_asked: crop they ask about.
land_size and land_unit (vigha, acre, hectare). ece: soil test EC number only if they quote a soil test.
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
    district: pick(r.district, DISTRICTS),
    soil_signs: Array.isArray(r.soil_signs) ? [...new Set(r.soil_signs.filter((s) => SIGNS.includes(s)))] : [],
    water: pick(r.water, ["well", "canal", "rain"]),
    water_salty: typeof r.water_salty === "boolean" ? r.water_salty : null,
    season: pick(r.season, ["kharif", "rabi", "zaid"]),
    crop_now: str(r.crop_now), crop_asked: str(r.crop_asked),
    land_size: num(r.land_size), land_unit: pick(r.land_unit, ["vigha", "acre", "hectare"]),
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
  return (await res.json()).transcript || "";
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
    if (url.pathname === "/api/health") return json({ ok: true, ai: Boolean(env.AI), voice: Boolean(env.SARVAM_API_KEY) });
    if (request.method !== "POST") return fail(405, "Use POST.");
    // Public site: cap requests per visitor (key = connecting IP, used only for counting, never stored by us).
    if (env.AI_LIMITER) {
      const { success } = await env.AI_LIMITER.limit({ key: request.headers.get("cf-connecting-ip") || "anon" });
      if (!success) return fail(429, "Too many requests. Wait a minute and try again.");
    }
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
        return json({ text, slots: await understand(env, text) });
      }
      if (url.pathname === "/api/voice") {
        if (!env.SARVAM_API_KEY) return fail(503, "Voice is not set up yet (missing SARVAM_API_KEY). Use the buttons.");
        const form = await request.formData().catch(() => null);
        const file = form && form.get("file");
        if (!file || typeof file === "string") return fail(400, "Send the recording as multipart field \"file\".");
        if (file.size > MAX_AUDIO_BYTES) return fail(413, "Recording too long. Keep it under 25 seconds.");
        if (file.size < 1000) return fail(400, "Recording is empty. Hold the button and speak.");
        // English for the AI, plus the farmer's own words (in the language they chose) to show what was heard.
        const lang = LANGS.includes(form.get("lang")) ? form.get("lang") : "gu-IN";
        const [english, heard] = lang === "en-IN"
          ? await sarvam(env, file, "transcribe", lang).then((t) => [t, t])
          : await Promise.all([sarvam(env, file, "translate"), sarvam(env, file, "transcribe", lang)]);
        if (!english.trim()) return json({ heard, heard_en: "", slots: clean({}) });
        return json({ heard, heard_en: english, slots: await understand(env, english) });
      }
      return fail(404, "Unknown API route.");
    } catch (err) {
      return fail(err.status || 500, err.status ? err.message : "Something went wrong. Use the buttons below.");
    }
  },
};
