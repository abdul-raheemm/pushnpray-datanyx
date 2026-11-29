# Security and Environment

## 1. Auth
There are no user accounts. The site is public and read-only; `/api/*` is limited to 12 requests per minute per device and 60 per minute per connection (Workers Rate Limiting; device = a random id the page keeps in localStorage and sends as `x-cw-device`, connection = IP; used only for counting, nothing stored by us). A forged device id still hits the per-connection cap.

## 2. Secrets
- Keys live in `.env` locally (gitignored) and as Cloudflare Worker secrets when deployed.
- `.env.example` lists the names only. Add new names there and here.
- Farmer voice Worker (app/farmer): the live key is a Cloudflare Worker secret, set by the key owner with `npx.cmd wrangler secret put SARVAM_API_KEY` from app/farmer. Local dev reads `app/farmer/.dev.vars` (gitignored, copied from `.env`). The key never appears in the page or the repo; a test checks the built page has no key name.
- Never put a key in code, notebooks, screenshots, the deck or chat messages. If one leaks, rotate it immediately and tell the team.
- Read keys with `os.environ.get(...)` (Python) or `env.NAME` (Worker). A missing key → the fallback (buttons / plain summary), not a crash.

| Variable | Used by | Public? |
| -------- | ------- | ------- |
| SARVAM_API_KEY | voice | private |
| (Workers AI) | AI features, voice form filling | no key: Worker binding `AI` |

## 2a. Pre-commit secret check
- **Turn it on once per clone:** `git config core.hooksPath scripts/hooks`.
- **What it blocks:**
  - `.env` files (but not `.env.example`), `secrets.toml`, `*.pem`/`*.key`/`*.p12`, `id_rsa*`, credentials/service-account JSON;
  - added lines that look like OpenAI-style, AWS, GitHub, Google or Slack keys, private key blocks, or `api_key/secret/token/password = <16+ characters>`.
- **If it blocks you:** move the value to `.env` and read it with `os.environ`. Don't use `git commit --no-verify`. If you think it's a false alarm, show the line to the team lead.
- **Limits:** it only checks your own commits, after the hook is turned on, and only known key shapes. It's a safety net, not a guarantee.

## 3. Farmer data and privacy
- Voice audio is sent to the STT provider only. Don't store audio or transcripts on our side by default.
- If test recordings are kept for evaluation: get consent, store them outside git, and record no names or phone numbers.
- Seed-source contacts: use institution contacts only, never personal numbers without consent.

## 4. Input handling
- Validate slider and form ranges in the engine (`ValueError`).
- Treat STT text and AI output as untrusted: closed-set slot extraction (`clean()`), intent cleaning (`cleanIntent()`), HTML-escaped rendering, links only to https source URLs.
- AI replies may only contain numbers present in the page-computed facts (`checkNumbers`); request sizes are capped (audio 1.5 MB, text 600 chars, facts 24,000 chars).
- Questions, audio and transcripts are not logged or stored by us; Sarvam and Workers AI process them per request.

## 5. Third-party terms
- Respect each site's terms. No scraping that breaks them (Agmarknet, CEDA, GADM licence).
- Data licences: ISRIC CC BY 4.0, Data{Meet} ODbL. Credit them in the app and the deck.

## 6. Checklist before demo
- [ ] `git log -p | grep -i key` shows no keys
- [ ] `SARVAM_API_KEY` set as a Worker secret (`npx.cmd wrangler secret list --name cropwise-farmer` shows the name)
- [ ] Pages work with voice off (buttons) and AI off (claude.ai links)
