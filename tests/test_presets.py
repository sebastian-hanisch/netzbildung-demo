"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen; Permalink und Auswahlregler."""

import nbd_constants as C
import nbd_evaluation as ev
import nbd_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds():
    for preset in C.PRESETS.values():
        assert C.N_MIN <= preset["n"] <= C.N_MAX and C.DELTA_MIN <= preset["delta"] <= C.DELTA_MAX
        assert C.COST_MIN <= preset["c"] <= C.COST_MAX and preset["pick"] in C.PICKS and 0 <= preset["seed"] <= C.SEED_MAX


def test_default_preset_equals_the_default_settings():
    assert ev.Settings(**{k: v for k, v in C.PRESETS["Standardfall (Voreinstellung)"].items()}) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_clamp_value_limits_numbers_and_rejects_unknown_choices():
    assert P.clamp_value(P.SETTING_SPECS["n_slider"], 99) == C.N_MAX and P.clamp_value(P.SETTING_SPECS["n_slider"], 1) == C.N_MIN
    assert P.clamp_value(P.SETTING_SPECS["delta_slider"], 5.0) == C.DELTA_MAX and P.clamp_value(P.SETTING_SPECS["c_slider"], 0.3333) == 0.33
    assert P.clamp_value(P.SETTING_SPECS["pick_radio"], "stern") == "stern" and P.clamp_value(P.SETTING_SPECS["pick_radio"], "unsinn") is None


def test_every_pick_has_a_label_and_every_shape_a_representative():
    assert set(C.PICK_LABEL) == set(C.PICKS)
    assert len(C.SHAPES) == 7


def test_the_grids_contain_the_values_named_in_the_readme():
    assert set(C.README_DELTAS) <= set(C.LANDSCAPE_DELTAS)
    assert len(C.LANDSCAPE_COSTS) == 79 and C.LANDSCAPE_COSTS[0] == 0.02 and C.LANDSCAPE_COSTS[-1] == 1.58
    assert len(C.GAME_COSTS) == 119 and C.GAME_COSTS[-1] == 11.9
