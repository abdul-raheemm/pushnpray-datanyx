"""All unit conversions live here (AGENTS.md rule: convert in one place only)."""

UNITS_100G_PER_TONNE = 10_000  # 1 t = 1,000,000 g = 10,000 portions of 100 g


def _non_negative(value, name):
    if value < 0:
        raise ValueError(f"{name} cannot be negative (got {value}).")
    return value


def q_ha_to_t_ha(q_ha):
    """Quintals per hectare -> tonnes per hectare (1 t = 10 q)."""
    return _non_negative(q_ha, "q/ha") / 10


def rs_q_to_rs_t(rs_q):
    """Rupees per quintal -> rupees per tonne."""
    return _non_negative(rs_q, "Rs/q") * 10


def lakh_ha_to_ha(lakh_ha):
    """Lakh hectares -> hectares (1 lakh = 100,000)."""
    return _non_negative(lakh_ha, "lakh ha") * 100_000


def t_to_100g_units(tonnes):
    """Tonnes -> number of 100 g portions, for per-100 g nutrient values."""
    return _non_negative(tonnes, "tonnes") * UNITS_100G_PER_TONNE
