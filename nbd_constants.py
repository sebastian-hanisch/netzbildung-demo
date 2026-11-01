"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

# Regler. Komplexität am Maximum: Alle 2^15 = 32 768 beschrifteten Graphen mit 6 Betrieben werden einmal vorberechnet (Abstandsmatrizen gebündelt, ein Sekundenbruchteil);
# je (delta, c)-Zelle kostet die Stabilitätsprüfung aller Graphen einige Millisekunden. n = 7 (2^21 Graphen) ist für die vektorisierte Fassung zu groß und bewusst ausgeschlossen.
N_MIN, N_MAX, DEFAULT_N = 4, 6, 6
DELTA_MIN, DELTA_MAX, DEFAULT_DELTA, DELTA_STEP = 0.2, 0.95, 0.5, 0.05
COST_MIN, COST_MAX, DEFAULT_COST, COST_STEP = 0.05, 1.5, 0.55, 0.05
SEED_MAX, DEFAULT_SEED = 999999, 35
EPS = 1e-12

# Welches Netz die Ansicht zeigt
PICKS = ("leer", "stern", "kreis", "pfad", "vollstaendig", "effizient", "stabil", "dynamik")
PICK_LABEL = {
    "leer": "leeres Netz",
    "stern": "Stern",
    "kreis": "Kreis",
    "pfad": "Pfad",
    "vollstaendig": "vollständiges Netz",
    "effizient": "effizientes Netz (größte Wohlfahrt)",
    "stabil": "bestes paarweise stabiles Netz",
    "dynamik": "durch Zufallsdynamik erreicht",
}
DEFAULT_PICK = "stabil"

# Gestalten (Schlüssel der Vorberechnung)
SHAPES = ("leer", "vollständig", "Stern", "Kreis", "Pfad", "sonstige zusammenhängend", "sonstige getrennt")

# Landschaft und Statistik: feste Raster, nie ein einzelner Punkt (DEMO-PLAYBOOK §4)
LANDSCAPE_DELTAS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
LANDSCAPE_COSTS = tuple(round(0.02 * i, 2) for i in range(1, 80))       # 0,02 bis 1,58
README_DELTAS = (0.3, 0.5, 0.7, 0.9)                                    # Teilmenge für die Tabellen der README

# Zufallsdynamik
DYN_RUNS = 400
DYN_MAX_STEPS = 2000

# Brücke Ausfallrisiko (Stück 6)
PAY_BUFFER = 0.1
PAY_SHOCKS = (0.3, 0.6, 1.0, 2.0)

# Brücke Netzwerkspiel (Stück 3): Nutzen x_i^2 / 2 - c Grad_i mit x = (I - delta A)^-1 1
GAME_DELTA = 0.15
GAME_COSTS = tuple(round(0.1 * i, 1) for i in range(1, 120))            # 0,1 bis 11,9

COLOR_NODE = "#2F6B65"
COLOR_BAD = "#c0392b"
COLOR_EDGE = "rgba(150,150,150,0.7)"
COLOR_LINE = "#4c78a8"
COLOR_LINE2 = "#e08a2c"

PRESETS = {
    "Standardfall (Voreinstellung)": {"n": DEFAULT_N, "delta": DEFAULT_DELTA, "c": DEFAULT_COST, "pick": "stabil", "seed": DEFAULT_SEED},
    "Der Stern ist effizient, aber nicht stabil": {"n": DEFAULT_N, "delta": DEFAULT_DELTA, "c": 0.55, "pick": "effizient", "seed": DEFAULT_SEED},
    "Das Netz entsteht nicht": {"n": DEFAULT_N, "delta": DEFAULT_DELTA, "c": 0.8, "pick": "stabil", "seed": DEFAULT_SEED},
    "Zufallsdynamik": {"n": DEFAULT_N, "delta": 0.7, "c": 0.4, "pick": "dynamik", "seed": DEFAULT_SEED},
    "Niedrige Kosten: vollständig": {"n": DEFAULT_N, "delta": DEFAULT_DELTA, "c": 0.2, "pick": "stabil", "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    "Standardfall (Voreinstellung)": "Sechs Betriebe, δ = 0,5, c = 0,55: Das beste stabile Netz ist ein Kreis, das effiziente ein Stern.",
    "Der Stern ist effizient, aber nicht stabil": "Dieselbe Zelle, aber der Stern wird angezeigt: Die Blätter würden sich untereinander verbinden oder die Verbindung kappen, der Prüfer sagt, wer.",
    "Das Netz entsteht nicht": "Bei c = 0,8 > δ lohnt sich keine einzelne Verbindung: Das beste stabile Netz ist das leere, obwohl der Stern gemeinsam gut wäre.",
    "Zufallsdynamik": "Betriebe verbinden und trennen sich in zufälliger Reihenfolge, wenn es sich lohnt: Das erreichte Netz ist stabil, meist aber kein Stern.",
    "Niedrige Kosten: vollständig": "Bei c unter δ − δ² verbindet sich jedes Paar: Das vollständige Netz ist effizient und das einzige stabile.",
}
