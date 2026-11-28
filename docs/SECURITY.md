# Security and Environment

## 1. Auth
There are no user accounts in the demo. The app is public and read-only.

## 2. Secrets
- Keys live in `.env` locally (gitignored) and in the host's secrets store (Streamlit `secrets.toml` / Render env) when deployed.
- `.env.example` lists the names only. Add new names there and here.
- Never put a key in code, notebooks, screenshots, the deck or chat messages. If one leaks, rotate it immediately and tell the team.
- Read keys with `os.environ.get(...)` or `st.secrets`. A missing key → the fallback, not a crash.

| Variable | Used by | Public? |
| -------- | ------- | ------- |
| SARVAM_API_KEY | voice | private |
| BHASHINI_USER_ID / BHASHINI_API_KEY | voice backup | private |
| DATA_GOV_IN_API_KEY, AGMARKNET_RESOURCE_ID | prices | private / not secret |

## 3. Farmer data and privacy
- Voice audio is sent to the STT provider only. Don't store audio or transcripts on our side by default.
- If test recordings are kept for evaluation: get consent, store them outside git, and record no names or phone numbers.
- Seed-source contacts: use institution contacts only, never personal numbers without consent.

## 4. Input handling
- Validate slider and form ranges in the engine (`ValueError`).
- Treat STT text as untrusted: use closed-set slot extraction only, and never execute or render it as HTML.

## 5. Third-party terms
- Respect each site's terms. No scraping that breaks them (Agmarknet, CEDA, GADM licence).
- Data licences: ISRIC CC BY 4.0, Data{Meet} ODbL. Credit them in the app and the deck.

## 6. Checklist before demo
- [ ] `git log -p | grep -i key` shows no keys
- [ ] Secrets set on the host
- [ ] App works with all keys removed (fallbacks)
