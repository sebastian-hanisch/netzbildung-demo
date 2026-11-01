"""Kern gegen Handrechnung und Randfälle (DEMO-PLAYBOOK §1b und §12)."""

import numpy as np
import pytest

import nbd_algorithm as A
import nbd_constants as C
import nbd_scenario as S
from conftest import adjacency


def test_utilities_of_the_three_firm_star_and_triangle_by_hand(star3, triangle):
    d, c = 0.5, 0.3
    assert A.utilities_single(star3, d, c) == pytest.approx([d + d * d - c, 2 * d - 2 * c, d + d * d - c])
    assert A.utilities_single(triangle, d, c) == pytest.approx([2 * d - 2 * c] * 3)


def test_vectorized_utilities_equal_the_hand_values_for_the_labeled_graphs():
    d, c = 0.5, 0.3
    u = A.utilities_connections(3, d, c)
    g_star = S.graph_number(3, [(0, 1), (1, 2)])
    g_tri = S.graph_number(3, [(0, 1), (1, 2), (0, 2)])
    assert u[g_star] == pytest.approx([d + d * d - c, 2 * d - 2 * c, d + d * d - c])
    assert u[g_tri] == pytest.approx([2 * d - 2 * c] * 3) and u[0].tolist() == [0.0, 0.0, 0.0]


def test_stability_of_the_three_firm_star_by_hand():
    """n = 3, delta = 0,5: Die Enden gewinnen durch eine Verbindung 2 delta - 2 c gegen delta + delta^2 - c, also genau für c < delta - delta^2 = 0,25. Die Mitte kappt, wenn 2 delta - 2 c < delta - c, also für c > delta."""
    star = adjacency(3, [(0, 1), (1, 2)])
    assert A.violations(star, 0.5, 0.2) == [("verbindet", 0, 2)]
    assert A.violations(star, 0.5, 0.3) == [] and A.violations(star, 0.5, 0.45) == []                 # delta - delta^2 <= c <= delta: Stern stabil
    assert A.violations(star, 0.5, 0.6) == [("kappt", 0, 1), ("kappt", 1, 2)]


def test_empty_network_is_stable_exactly_when_c_is_at_least_delta():
    empty = np.zeros((4, 4))
    assert A.violations(empty, 0.5, 0.5) == [] and A.violations(empty, 0.5, 0.7) == []
    assert A.violations(empty, 0.5, 0.49) != []


def test_the_vectorized_and_the_loop_versions_agree_on_a_hand_cell():
    u = A.utilities_connections(4, 0.5, 0.55)
    st = A.stable_mask(4, u)
    adj, _, _ = S.graphs(4)
    for g in range(len(st)):
        assert bool(st[g]) == (len(A.violations(adj[g], 0.5, 0.55)) == 0), g


def test_thresholds_and_formula_values():
    low, mid, high = A.thresholds(6, 0.5)
    assert (low, mid, high) == pytest.approx((0.25, 0.5, 1.0))
    assert A.efficient_shape_formula(6, 0.5, 0.2) == "vollständig" and A.efficient_shape_formula(6, 0.5, 0.55) == "Stern" and A.efficient_shape_formula(6, 0.5, 1.2) == "leer"
    assert A.efficient_shape_formula(6, 0.5, 0.25) == "vollständig oder Stern" and A.efficient_shape_formula(6, 0.5, 1.0) == "Stern oder leer"


def test_shape_codes_count_the_labeled_graphs():
    counts = np.bincount(S.shape_codes(6), minlength=7)
    assert counts[:5].tolist() == [1, 1, 6, 60, 360]                         # leer, vollständig, Stern (6 Mitten), Kreis (5!/2), Pfad (6!/2)
    assert counts.sum() == 32768
    assert S.shape_name(4, S.representative(4, "Kreis")) == "Kreis" and S.shape_name(5, S.representative(5, "Pfad")) == "Pfad"
    assert S.shape_name(3, S.representative(3, "Stern")) == "Stern"        # der Weg auf drei Betrieben zählt als Stern


def test_isomorphism_class_counts():
    assert [len(S.classes(n)[1]) for n in (2, 3, 4, 5, 6)] == [2, 4, 11, 34, 156]


def test_welfare_is_the_sum_of_utilities():
    u = A.utilities_connections(4, 0.6, 0.2)
    assert A.welfare(u).tolist() == pytest.approx(u.sum(axis=1).tolist())


def test_random_improving_path_ends_in_a_stable_network_and_is_reproducible():
    u = A.utilities_connections(5, 0.7, 0.4)
    st = A.stable_mask(5, u)
    succ = A.improving_moves(5, u)
    for seed in range(15):
        path, ended = A.random_improving_path(succ, 0, np.random.default_rng(seed))
        assert ended and st[path[-1]]
    p1, _ = A.random_improving_path(succ, 0, np.random.default_rng(3))
    p2, _ = A.random_improving_path(succ, 0, np.random.default_rng(3))
    assert p1 == p2


def test_has_cycle_detects_a_hand_made_cycle():
    succ = np.array([[1], [2], [0], [-1]])          # 0 -> 1 -> 2 -> 0 und eine Senke
    assert A.has_cycle(succ)
    assert not A.has_cycle(np.array([[1], [2], [-1]]))


def test_graph_number_and_pairs_round_trip():
    n = 4
    g = S.graph_number(n, [(2, 0), (1, 3)])
    assert S.pairs(n)[0] == (0, 1) and g == (1 << S.pairs(n).index((0, 2))) | (1 << S.pairs(n).index((1, 3)))
    assert S.graphs(n)[0][g][0, 2] == 1.0 and S.graphs(n)[0][g][1, 3] == 1.0 and S.graphs(n)[0][g].sum() == 4.0


def test_graphs_rejects_sizes_outside_two_to_six():
    with pytest.raises(ValueError):
        S.graphs(7)
    with pytest.raises(ValueError):
        S.graphs(1)
    assert C.N_MAX == 6
