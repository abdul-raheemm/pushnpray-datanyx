import pytest

from cropwise import units


def test_conversions():
    assert units.q_ha_to_t_ha(14.6) == pytest.approx(1.46)       # CSC-057: 14.6 q/ha
    assert units.rs_q_to_rs_t(8267) == 82670                     # Rs/q x 10
    assert units.lakh_ha_to_ha(21.05) == pytest.approx(2_105_000)
    assert units.t_to_100g_units(2) == 20_000


def test_round_trip():
    assert units.q_ha_to_t_ha(units.rs_q_to_rs_t(5.0)) == pytest.approx(5.0)  # x10 then /10


@pytest.mark.parametrize("fn", [units.q_ha_to_t_ha, units.rs_q_to_rs_t, units.lakh_ha_to_ha, units.t_to_100g_units])
def test_negative_rejected(fn):
    with pytest.raises(ValueError, match="cannot be negative"):
        fn(-1)
