"""Eigenschaftstests (ORACLE-PLAYBOOK §5): Aussagen, die für jedes Netz gelten müssen, unabhängig von einem Vergleichswert."""

import numpy as np
import pytest

import nbd_algorithm as A
import nbd_evaluation as ev
import nbd_scenario as S
from conftest import adjacency


def _sample(n=5, count=40, seed=1):
    rng = np.random.default_rng(seed)
    adj, _, _ = S.graphs(n)
    return [adj[int(g)] for g in rng.integers(len(adj), size=count)]


def test_relabelling_the_firms_permutes_utilities_and_keeps_stability():
    rng = np.random.default_rng(2)
    for a in _sample(6, 30):
        perm = rng.permutation(6)
        b = a[np.ix_(perm, perm)]
        assert A.utilities_single(b, 0.6, 0.3) == pytest.approx(A.utilities_single(a, 0.6, 0.3)[perm], abs=1e-12)
        assert len(A.violations(b, 0.6, 0.3)) == len(A.violations(a, 0.6, 0.3))


def test_utilities_fall_with_the_cost_and_rise_with_delta():
    for a in _sample(5, 25):
        lo, hi = A.utilities_single(a, 0.5, 0.2), A.utilities_single(a, 0.5, 0.4)
        assert (hi <= lo + 1e-12).all()
        assert (A.utilities_single(a, 0.7, 0.3) >= A.utilities_single(a, 0.5, 0.3) - 1e-12).all()


def test_the_empty_network_is_stable_exactly_when_the_cost_is_at_least_delta():
    for n in (2, 3, 4, 5, 6):
        for d, c in ((0.5, 0.3), (0.5, 0.5), (0.5, 0.7), (0.9, 0.95), (0.3, 0.2)):
            assert bool(A.stable_mask(n, A.utilities_connections(n, d, c))[0]) == (c >= d - 1e-12), (n, d, c)


def test_a_single_link_among_three_or_more_firms_is_never_stable():
    for n in (3, 4, 5, 6):
        for d, c in ((0.5, 0.3), (0.5, 0.5), (0.5, 0.7), (0.9, 0.2)):
            g = S.graph_number(n, [(0, 1)])
            assert not A.stable_mask(n, A.utilities_connections(n, d, c))[g], (n, d, c)


def test_welfare_is_the_sum_of_the_utilities_and_the_complete_network_has_the_closed_form():
    n, d, c = 6, 0.5, 0.2
    u = A.utilities_connections(n, d, c)
    complete = (1 << len(S.pairs(n))) - 1
    assert A.welfare(u)[complete] == pytest.approx(n * (n - 1) * (d - c))
    assert A.welfare(u)[0] == 0.0 and A.welfare(u).max() == pytest.approx(n * (n - 1) * (d - c))


def test_the_efficient_welfare_is_at_least_that_of_every_stable_network():
    for n in (4, 5, 6):
        for d, c in ((0.3, 0.1), (0.5, 0.55), (0.7, 0.4), (0.9, 0.95)):
            u = A.utilities_connections(n, d, c)
            W = A.welfare(u)
            st = A.stable_mask(n, u)
            assert W.max() >= W[st].max() - 1e-12 and W.max() >= 0.0


def test_the_cell_statistics_are_consistent_with_the_full_computation():
    for n in (4, 5, 6):
        for d, c in ((0.5, 0.55), (0.7, 0.4), (0.9, 0.95), (0.3, 0.2)):
            cell = ev.cell_stats(n, d, c)
            u = A.utilities_connections(n, d, c)
            W = A.welfare(u)
            st = A.stable_mask(n, u)
            assert cell["w_eff"] == pytest.approx(W.max()) and cell["w_best"] == pytest.approx(W[st].max())
            assert cell["n_stable"] == len(np.unique(S.classes(n)[0][st]))


def test_an_isolated_firm_adds_nothing_and_a_path_has_the_hand_welfare():
    d, c = 0.5, 0.2
    path = adjacency(4, [(0, 1), (1, 2), (2, 3)])
    u = A.utilities_single(path, d, c)
    assert u.sum() == pytest.approx(2 * (3 * d + 2 * d * d + d ** 3) - 2 * 3 * c)          # Paare im Abstand 1, 2, 3: 3, 2, 1; Summe der Grade 6
    padded = np.zeros((5, 5))
    padded[:4, :4] = path
    assert A.utilities_single(padded, d, c)[:4] == pytest.approx(u) and A.utilities_single(padded, d, c)[4] == 0.0


def test_dynamics_reach_the_empty_network_exactly_when_the_cost_is_at_least_delta():
    for d, c, empty in ((0.5, 0.55, True), (0.5, 0.5, True), (0.5, 0.3, False), (0.7, 0.7, True)):
        res = ev.dynamics(5, d, c, runs=30, seed=1)
        assert (set(res["shapes"]) == {"leer"}) == empty, (d, c, res["shapes"])
