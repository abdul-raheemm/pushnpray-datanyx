"""Data types passed between engine modules."""
from dataclasses import dataclass, field

import numpy as np

SOIL_TYPES = {"saline", "sodic", "unknown"}
WATER_SOURCES = {None, "well", "canal", "rain"}
SITE_SEASONS = {None, "kharif", "rabi", "zaid"}


@dataclass(frozen=True)
class SiteInput:
    district: str                     # old 15-district name, as in the data CSVs
    soil_type: str                    # "saline" | "sodic" | "unknown"
    ece_low_dsm: float
    ece_high_dsm: float
    ph: float | None = None
    esp_pct: float | None = None
    water_source: str | None = None   # "well" | "canal" | "rain"
    season: str | None = None         # "kharif" | "rabi" | "zaid"
    approximate: bool = False         # True when derived from farmer observations

    def __post_init__(self):
        if self.soil_type not in SOIL_TYPES:
            raise ValueError(f"soil_type must be one of {sorted(SOIL_TYPES)} (got {self.soil_type!r}).")
        if not 0 <= self.ece_low_dsm <= self.ece_high_dsm:
            raise ValueError(f"Need 0 <= ece_low_dsm <= ece_high_dsm (got {self.ece_low_dsm}, {self.ece_high_dsm}).")
        if self.ph is not None and not 0 <= self.ph <= 14:
            raise ValueError(f"pH must be 0-14 (got {self.ph}).")
        if self.esp_pct is not None and not 0 <= self.esp_pct <= 100:
            raise ValueError(f"ESP must be 0-100 % (got {self.esp_pct}).")
        if self.water_source not in WATER_SOURCES:
            raise ValueError(f"water_source must be one of well, canal, rain or None (got {self.water_source!r}).")
        if self.season not in SITE_SEASONS:
            raise ValueError(f"season must be kharif, rabi, zaid or None (got {self.season!r}).")


@dataclass(frozen=True)
class Dropped:
    crop_id: str
    reason: str   # "wrong_soil_type" | "insufficient_data" | "above_tolerance" | "season" | "water"
    detail: str   # plain-English explanation shown to users


@dataclass(frozen=True)
class SimResult:
    p10_rs_ha: float
    p50_rs_ha: float
    p90_rs_ha: float
    prob_loss: float                  # 0-1
    yield_p50_t_ha: float
    draws: np.ndarray = field(repr=False)   # net return per simulated season (histogram)


@dataclass(frozen=True)
class Nutrition:
    non_food: bool
    kcal_ha: float | None = None
    protein_kg_ha: float | None = None
    iron_g_ha: float | None = None
    zinc_g_ha: float | None = None


@dataclass(frozen=True)
class CropResult:
    crop_id: str
    crop: str
    variety: str
    commodity: str
    evidence_grade: str
    sim: SimResult
    rel_yield_low: float              # at ece_high (worst case)
    rel_yield_high: float             # at ece_low (best case)
    nutrition: Nutrition
    caveats: tuple[str, ...]
    source_ids: tuple[str, ...]
    score: float = 0.0                # 0-100, filled by ranking.rank
    score_parts: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Swing:
    input: str                        # "salinity" | "yield" | "price" | "cost"
    p50_at_low: float                 # P50 net return with this input held at its own P10
    p50_at_high: float                # ... held at its own P90
    loss_at_low: float
    loss_at_high: float

    @property
    def size(self):
        return abs(self.p50_at_high - self.p50_at_low)


@dataclass(frozen=True)
class SensitiveWarning:
    crop: str
    threshold_dsm: float
    slope_pct_per_dsm: float
    rel_yield_low: float              # at ece_high
    rel_yield_high: float             # at ece_low
    source_id: str


@dataclass(frozen=True)
class Recommendation:
    site: SiteInput
    ranked: tuple[CropResult, ...]    # best score first
    dropped: tuple[Dropped, ...]
    warnings: tuple[SensitiveWarning, ...]
    limitations: tuple[str, ...]
