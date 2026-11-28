# API Contracts

Status: proposal. Role A owns the engine contract; once someone builds on it, change it only via DECISIONS.md.

## 1. Engine (Python, `cropwise`)

### Input
```python
@dataclass
class SiteInput:
    district: str                 # old 15-district name, as in data CSV
    soil_type: str                # "saline" | "sodic" | "unknown"
    ece_low_dsm: float | None
    ece_high_dsm: float | None
    ph: float | None = None
    esp_pct: float | None = None
    water_source: str | None = None   # "well" | "canal" | "rain"
    season: str | None = None         # "kharif" | "rabi" | "zaid"
    area_ha: float | None = None
    approximate: bool = False         # True when derived from farmer observations
```

### Entry point
```python
def recommend(site: SiteInput, n_draws: int = 5000, seed: int = 0) -> Recommendation
```

### Output
```python
@dataclass
class CropResult:
    crop_id: str
    crop: str
    variety: str
    p10_rs_ha: float
    p50_rs_ha: float
    p90_rs_ha: float
    prob_loss: float              # 0–1
    relative_yield_low: float     # at ece_high
    relative_yield_high: float    # at ece_low
    nutrition_kcal_ha: float | None
    protein_kg_ha: float | None
    evidence_grade: str           # A/B/C/D
    caveats: list[str]
    source_url: str

@dataclass
class Dropped:
    crop_id: str
    reason: str                   # "above_tolerance" | "wrong_soil_type" | "water" | "season" | "insufficient_data"

@dataclass
class Recommendation:
    site: SiteInput
    ranked: list[CropResult]      # sorted by p50 desc
    dropped: list[Dropped]
    limitations: list[str]
```

### Helpers (public)
```python
relative_yield(ece, threshold, slope_pct_per_dsm) -> float      # 0–1
simulate_net_return(crop_row, ece_low, ece_high, n, seed) -> dict  # p10,p50,p90,prob_loss
load_crops() -> pd.DataFrame
load_districts() -> pd.DataFrame

# voice (cropwise.voice)
extract_slots(english_text: str) -> dict          # missing slots = None
observations_to_site(slots: dict) -> SiteInput    # sets approximate=True
```

## 2. External services
All clients live in `app/services/`, read keys from env, and fall back to a cache.

| Service | Use | Status |
| ------- | --- | ------ |
| NASA POWER `https://power.larc.nasa.gov/api/temporal/daily/point` | Climate per district (T2M, PRECTOTCORR...) | Pattern **verified**. Whether a key is needed is unclear: check the docs |
| Agmarknet via `https://api.data.gov.in/resource/{RESOURCE_ID}` | Mandi prices | **UNVERIFIED** resource ID. Fallback: Ashoka CEDA download → CSV cache |
| Sarvam | Gujarati STT (translate mode), TTS | Check current free credits and rates before relying on it |
| Bhashini | Free STT/translation/TTS backup | Needs registration: apply early |
| ISRIC SoilGrids | Texture, pH, OC | **UNVERIFIED** REST URL; no salinity data |

Full details and code samples: `research/gujarat/GUJARAT_DATA_BRIEF.md` §6.

## 3. Error rules
- Engine: raise `ValueError` for invalid input (for example `ece_low > ece_high`). Never return made-up numbers.
- Services: on failure, return the cached data plus `{"stale": True, "cached_at": date}`. The UI shows a banner.
