"""What drives the risk: one-at-a-time swings for the tornado chart."""
from cropwise.economics import INPUTS, crop_tables, simulate
from cropwise.models import Swing

LOW, HIGH = 0.1, 0.9  # hold each input at its own P10, then P90


def tornado(crop, site, n=20_000, seed=7):
    """Swing in P50 net return and loss chance as each input moves from its P10 to its P90.

    The other inputs keep their random draws (same seed), so each swing isolates one input.
    Biggest swing first.
    """
    tables = crop_tables(crop)

    def run(name, q):
        return simulate(crop, site.ece_low_dsm, site.ece_high_dsm, n=n, seed=seed, fixed_u={name: q}, tables=tables)

    swings = []
    for name in INPUTS:
        low, high = run(name, LOW), run(name, HIGH)
        swings.append(Swing(name, low.p50_rs_ha, high.p50_rs_ha, low.prob_loss, high.prob_loss))
    return tuple(sorted(swings, key=lambda s: (-s.size, s.input)))
