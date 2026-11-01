"""Orakel-Tests des Kerns gegen unabhängige Rechenwege (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK §2).

Orakel: (1) networkx (Isomorphieklassen gegen den Graphenatlas, kürzeste Wege), (2) die Schleifenfassung für einen Graphen (Breitensuche, Kante für Kante) gegen die vektorisierte Fassung
über alle Graphen, (3) die Handformeln von Jackson und Wolinsky gegen das ganze Raster, (4) Aufzählung der verbessernden Pfade auf Zyklen, (5) Handwerte der Brücken. Alle < 10 s."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

import nbd_algorithm as A
import nbd_constants as C
import nbd_evaluation as ev
import nbd_payments as P
import nbd_scenario as S

GRID_DELTAS = (0.3, 0.5, 0.7, 0.9)
GRID_COSTS = C.LANDSCAPE_COSTS


def test_isomorphism_classes_equal_the_graph_atlas():
    nx = pytest.importorskip("networkx")
    from networkx.generators.atlas import graph_atlas_g
    atlas = [g for g in graph_atlas_g() if 2 <= g.number_of_nodes() <= 6]
    for n in (2, 3, 4, 5, 6):
        assert len(S.classes(n)[1]) == sum(1 for g in atlas if g.number_of_nodes() == n), n
    rng = np.random.default_rng(1)
    adj, _, _ = S.graphs(5)
    cls, reps = S.classes(5)
    for _ in range(60):
        g = int(rng.integers(len(adj)))
        assert nx.is_isomorphic(nx.from_numpy_array(adj[g]), nx.from_numpy_array(adj[reps[cls[g]]]))
    for a in range(len(reps)):
        for b in range(a + 1, len(reps)):
            ga, gb = nx.from_numpy_array(adj[reps[a]]), nx.from_numpy_array(adj[reps[b]])
            if sorted(d for _, d in ga.degree) == sorted(d for _, d in gb.degree):
                assert not nx.is_isomorphic(ga, gb), (a, b)


def test_distances_and_utilities_equal_networkx_shortest_paths():
    nx = pytest.importorskip("networkx")
    rng = np.random.default_rng(2)
    adj, _, _ = S.graphs(6)
    u = A.utilities_connections(6, 0.6, 0.25)
    for _ in range(60):
        g = int(rng.integers(len(adj)))
        graph = nx.from_numpy_array(adj[g])
        expected = []
        for i in range(6):
            lengths = nx.single_source_shortest_path_length(graph, i)
            expected.append(sum(0.6 ** d for j, d in lengths.items() if j != i) - 0.25 * graph.degree(i))
        assert u[g] == pytest.approx(expected, abs=1e-12), g
        assert A.utilities_single(adj[g], 0.6, 0.25) == pytest.approx(expected, abs=1e-12)


def test_stability_by_loop_checker_equals_the_vectorized_version_for_all_graphs_of_five_firms():
    adj, _, _ = S.graphs(5)
    for d, c in ((0.3, 0.1), (0.5, 0.3), (0.5, 0.45), (0.5, 0.55), (0.7, 0.4), (0.9, 0.95)):
        st = A.stable_mask(5, A.utilities_connections(5, d, c))
        for g in range(len(adj)):
            assert bool(st[g]) == (len(A.violations(adj[g], d, c)) == 0), (d, c, g)


def test_stability_by_loop_checker_equals_the_vectorized_version_on_samples_of_six_firms():
    rng = np.random.default_rng(3)
    adj, _, _ = S.graphs(6)
    for d, c in ((0.5, 0.2), (0.5, 0.55), (0.7, 0.7), (0.9, 0.5)):
        st = A.stable_mask(6, A.utilities_connections(6, d, c))
        stable_ids = np.flatnonzero(st)
        sample = list(rng.choice(len(adj), size=120, replace=False)) + list(stable_ids[:60])
        for g in sample:
            assert bool(st[g]) == (len(A.violations(adj[g], d, c)) == 0), (d, c, int(g))


def test_stability_is_the_same_for_all_graphs_of_a_class_and_the_class_version_agrees():
    for n in (4, 5, 6):
        cls, reps = S.classes(n)
        for d, c in ((0.5, 0.3), (0.7, 0.55), (0.9, 0.5)):
            u = A.utilities_connections(n, d, c)
            st = A.stable_mask(n, u)
            sc = A.stable_classes(n, u)
            assert np.array_equal(sc, st[reps]) and np.array_equal(np.unique(cls[st]), np.flatnonzero(sc)), (n, d, c)
            for k in range(len(reps)):
                assert (st[cls == k] == st[reps[k]]).all(), (n, d, c, k)


@pytest.mark.parametrize("n", [4, 5, 6])
def test_jackson_wolinsky_hand_formulas_against_the_whole_grid(n):
    exceptions = 0
    for d in GRID_DELTAS:
        for c in GRID_COSTS:
            u = A.utilities_connections(n, d, c)
            W = A.welfare(u)
            st = A.stable_mask(n, u)
            codes = S.shape_codes(n)
            eff = {C.SHAPES[int(k)] for k in codes[np.flatnonzero(W >= W.max() - 1e-9)]}
            formula = A.efficient_shape_formula(n, d, c)
            expected = {"vollständig": {"vollständig"}, "Stern": {"Stern"}, "leer": {"leer"}, "vollständig oder Stern": {"vollständig", "Stern"}, "Stern oder leer": {"Stern", "leer"}}[formula]
            assert eff == expected, (n, d, c, eff, formula)
            exceptions += formula in ("vollständig oder Stern", "Stern oder leer")
            shapes = {C.SHAPES[int(k)] for k in codes[np.flatnonzero(st)]}
            low, mid, _ = A.thresholds(n, d)
            if low - 1e-9 <= c <= mid + 1e-9:
                assert "Stern" in shapes, (n, d, c)
            if c < low - 1e-9:
                assert shapes == {"vollständig"}, (n, d, c)
            assert bool(st[0]) == (c >= d - 1e-12), (n, d, c)                      # das leere Netz ist stabil genau dann, wenn c >= delta
            assert bool(st[(1 << len(S.pairs(n))) - 1]) == (c <= low + 1e-9), (n, d, c)     # das vollständige Netz genau dann, wenn c <= delta - delta^2
    assert exceptions <= 2


def test_every_cell_of_the_grid_has_a_pairwise_stable_network():
    for n in (4, 5, 6):
        for d in GRID_DELTAS:
            for c in GRID_COSTS[::3]:
                assert A.stable_mask(n, A.utilities_connections(n, d, c)).any(), (n, d, c)


def test_improving_paths_have_no_cycle_for_four_and_five_firms_and_on_samples_of_six():
    for n, costs in ((4, GRID_COSTS), (5, GRID_COSTS), (6, GRID_COSTS[::8])):
        for d in GRID_DELTAS:
            for c in costs:
                assert not A.has_cycle(A.improving_moves(n, A.utilities_connections(n, d, c))), (n, d, c)


def test_dynamics_end_in_stable_networks_for_several_cells():
    for d, c in ((0.5, 0.3), (0.5, 0.45), (0.7, 0.4), (0.9, 0.5), (0.5, 0.55)):
        res = ev.dynamics(5, d, c, runs=60, seed=3)                       # die Funktion prüft intern, dass jedes Ende stabil ist
        assert res["stuck"] == 0 and res["done"] == 60 and not res["cycle"]


def test_game_utilities_equal_a_per_graph_solve():
    rng = np.random.default_rng(4)
    adj, _, deg = S.graphs(6)
    u = A.utilities_game(6, 0.15, 0.7)
    for _ in range(40):
        g = int(rng.integers(len(adj)))
        x = np.linalg.solve(np.eye(6) - 0.15 * adj[g], np.ones(6))
        assert u[g] == pytest.approx(0.5 * x ** 2 - 0.7 * deg[g], abs=1e-10)


def test_payment_module_equals_the_copy_source_when_present():
    other = Path(__file__).resolve().parent.parent.parent / "zahlungsketten-demo" / "zkt_algorithm.py"
    if not other.exists():
        pytest.skip("zahlungsketten-demo nicht vorhanden")
    src = other.read_text(encoding="utf-8").replace("import zkt_constants as C", "import types\nC = types.SimpleNamespace(FIX_TOL=1e-13, MAX_ITER=200000, FAIL_TOL=1e-9)")
    ns: dict = {}
    exec(compile(src, "zkt_copy", "exec"), ns)
    rng = np.random.default_rng(5)
    adj, _, _ = S.graphs(6)
    for _ in range(25):
        g = int(rng.integers(len(adj)))
        w = P.payment_network(adj[g])
        e = ns["apply_shock"](ns["external_assets"](w, 0.1), [int(rng.integers(6))], 1.0)
        p_copy, L_copy, _ = ns["clear"](w, e)
        p, L = P.clear(w, e)
        assert p == pytest.approx(p_copy, abs=1e-12) and L == pytest.approx(L_copy)


def test_fragility_hand_values_for_the_complete_network_and_the_star():
    """Vollständig, n = 6, b = 0,1, ein Schock: Schwelle s* = b n / k = 0,6; darunter fällt nur die geschockte Firma aus (1/6), darüber alle. Stern: die Blätter halten viel externe Mittel."""
    adj, _, _ = S.graphs(6)
    complete = adj[S.representative(6, "vollständig")]
    assert P.failure_share(complete, 0.3, 0.1) == pytest.approx(1 / 6) and P.failure_share(complete, 1.0, 0.1) == pytest.approx(1.0)
    star = adj[S.representative(6, "Stern")]
    assert P.failure_share(star, 2.0, 0.1) < 0.2
    cycle = adj[S.representative(6, "Kreis")]
    assert P.failure_share(cycle, 2.0, 0.1) == pytest.approx(1.0)
