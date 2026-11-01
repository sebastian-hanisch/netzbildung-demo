"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12)."""

import numpy as np
import pytest

import nbd_algorithm as A
import nbd_constants as C
import nbd_evaluation as ev
import nbd_scenario as S


def test_exactly_two_firms():
    """n = 2: nur die Verbindung gegen keine. Mit c < delta ist die Verbindung stabil und effizient, mit c > delta das leere Netz."""
    u = A.utilities_connections(2, 0.5, 0.3)
    assert u.tolist() == [[0.0, 0.0], [0.2, 0.2]] and A.stable_mask(2, u).tolist() == [False, True]
    u = A.utilities_connections(2, 0.5, 0.7)
    assert A.stable_mask(2, u).tolist() == [True, False]


def test_all_picks_work_at_the_smallest_and_largest_n_and_the_extreme_cells():
    for n in (C.N_MIN, C.N_MAX):
        for d, c in ((C.DELTA_MIN, C.COST_MIN), (C.DELTA_MAX, C.COST_MAX), (C.DELTA_MIN, C.COST_MAX), (C.DELTA_MAX, C.COST_MIN)):
            for pick in C.PICKS:
                a = ev.analyse(ev.Settings(n, d, c, pick, 3))
                assert a.stable == a.stable_vectorized and np.isfinite(a.u).all(), (n, d, c, pick)


def test_unknown_pick_and_unknown_shape_raise():
    with pytest.raises(ValueError):
        ev.analyse(ev.Settings(pick="unsinn"))
    with pytest.raises(ValueError):
        S.representative(6, "unsinn")


def test_ties_in_the_efficient_choice_follow_the_documented_rule():
    """Genau auf der Schwelle c = delta + (n-2) delta^2 / 2 sind Stern und leeres Netz gleich gut; angezeigt wird der Graph mit der kleinsten Nummer, also das leere Netz."""
    u = A.utilities_connections(6, 0.5, 1.0)
    W = A.welfare(u)
    tie = np.flatnonzero(W >= W.max() - 1e-9)
    assert 0 in tie and len(tie) > 1                                  # leeres Netz und alle Sterne
    settings = ev.Settings(6, 0.5, 1.0, "effizient", 3)
    assert ev.pick_graph(settings, W, A.stable_mask(6, u), u)[0] == 0


def test_no_stable_network_message_does_not_occur_on_the_slider_ranges():
    for n in (4, 5, 6):
        for d in (C.DELTA_MIN, 0.5, C.DELTA_MAX):
            for c in (C.COST_MIN, 0.55, C.COST_MAX):
                assert A.stable_mask(n, A.utilities_connections(n, d, c)).any(), (n, d, c)


def test_game_gap_function_handles_a_tiny_cost_list():
    res = ev.game_gap(4, costs=(0.5, 5.0))
    assert res["cells"] == 2 and res["gaps"] == 0 and res["first"][0] == 0.5 and res["last"][0] == 5.0


def test_dynamics_with_a_single_run_and_in_a_cell_where_the_optimum_is_empty():
    res = ev.dynamics(4, 0.5, 1.2, runs=1, seed=0)
    assert res["done"] == 1 and set(res["shapes"]) == {"leer"} and res["efficient"] == 100.0
    assert res["rel_median"] == 1.0


def test_worst_case_at_the_slider_maximum_finishes():
    """n = 6: die ganze Landschaft, Dynamik und Brücken laufen durch (kein Zeit-Assert)."""
    cells = ev.landscape(6, deltas=(0.9,), costs=(0.02, 0.5, 1.58))
    assert len(cells) == 3 and all(x["n_stable"] >= 1 for x in cells)
    assert ev.dynamics(6, 0.9, 0.5, runs=20, seed=1)["done"] == 20
    assert len(ev.fragility_table(6)) == 4


def test_standard_shapes_are_shown_as_their_regular_representative():
    """Der Kreis und der Stern erscheinen mit den Betrieben in der Reihenfolge 0, 1, ... (regelmäßig auf dem Kreis-Layout), nicht als verdrehte Nummerierung."""
    assert ev.analyse(ev.Settings(6, 0.5, 0.55, "stabil", 3)).g == S.representative(6, "Kreis")
    assert ev.analyse(ev.Settings(6, 0.5, 0.55, "effizient", 3)).g == S.representative(6, "Stern")
    sonstige = ev.analyse(ev.Settings(6, 0.5, 0.3, "stabil", 3))
    assert sonstige.shape == "Stern" and sonstige.g == S.representative(6, "Stern")
