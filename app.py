"""Netzbildung: wer verbindet sich mit wem? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 5 der Reihe „Spiele auf Netzen“, Zusammenfluss aus den Stücken 3, 4 und 6: Betriebe entscheiden, mit wem sie sich verbinden (Verbindungsmodell von Jackson und
Wolinsky, beidseitige Zustimmung). Die Demo vergleicht das gemeinsam beste Netz mit den paarweise stabilen Netzen, zeigt, wie ein Netz entsteht, und prüft die Netze
auf Ausfallrisiko (Stück 6) und mit dem Nutzen des Netzwerkspiels (Stück 3).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import nbd_constants as C
from nbd_evaluation import (
    Settings,
    analyse,
    dynamics,
    fragility_table,
    game_gap,
    landscape,
    landscape_summary,
    verdict_dynamics,
    verdict_fragility,
    verdict_game,
    verdict_gap,
    verdict_landscape,
    verdict_network,
)
from nbd_layout import dunkles_design, kopf_css
from nbd_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from nbd_visualization import build_dynamics, build_fragility, build_landscape, build_network

st.set_page_config(page_title="Netzbildung – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return analyse(settings)


@st.cache_data(show_spinner="Rechne alle Netze für jede Kosten- und Abklingstufe …")
def _landscape(n):
    return landscape(n)


@st.cache_data(show_spinner=False)
def _dynamics(n, delta, c, seed):
    return dynamics(n, delta, c, seed=seed)


@st.cache_data(show_spinner=False)
def _fragility(n):
    return fragility_table(n)


@st.cache_data(show_spinner="Rechne die Zellen mit dem Nutzen des Netzwerkspiels …")
def _game(n):
    return game_gap(n)


def _de(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in nbd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔗 Netzbildung: wer verbindet sich mit wem?")
st.markdown(
    """
Betriebe entscheiden, mit wem sie sich **verbinden**. Eine Verbindung kostet beide, und der Nutzen aus einem anderen Betrieb **klingt mit dem Abstand ab**. Eine Verbindung entsteht nur, wenn **beide zustimmen**.
Ein Netz heißt **paarweise stabil**, wenn niemand eine Verbindung gern kappt und sich kein Paar gern verbinden würde; **effizient**, wenn die Summe aller Nutzen am größten ist. Die Demo fragt: **Entsteht von selbst
das gemeinsam beste Netz?** Oft nicht: Bei n = 6 gibt es in 35 % der Rasterzellen eine Lücke, und manchmal entsteht das Netz gar nicht. Zusammenfluss der Reihe **Spiele auf Netzen**: Dieselben Netze werden auf Ausfallrisiko geprüft (Stück 6), und mit dem
Nutzen des Netzwerkspiels (Stück 3) gibt es in den gerechneten Zellen keine Lücke. Die Betriebe sind synthetisch, es gibt keine Daten echter Firmen.

Weiter unten: vier Abschnitte **🔬 Experiment**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wer-verbindet-sich-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Betriebe entscheiden, mit wem sie sich verbinden. Jede Verbindung kostet beide Seiten. Sie entsteht nur, wenn beide zustimmen, und jede Seite kann sie allein beenden. Auch die Kontakte der Kontakte nützen, aber weniger, je weiter sie entfernt sind.

**Paarweise stabil** heißt ein Netz, in dem niemand eine Verbindung beenden und kein Paar eine neue eingehen will. **Effizient** heißt das Netz mit dem größten gemeinsamen Nutzen. Die Demo zeigt, wann beides auseinanderfällt: Ein Stern kann am besten sein, doch sein Zentrum trägt hohe Kosten und kündigt. Dann bleibt oft nur das leere Netz stabil. Alle Betriebe sind erfunden, es gibt keine Daten echter Firmen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/wer-verbindet-sich-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert die Netzbildung", expanded=True):
    st.markdown(
        """
1. **Der Nutzen.** Betrieb $i$ erhält von jedem erreichbaren Betrieb $j$ den Nutzen $\\delta^{d(i,j)}$ ($d$ = Zahl der Verbindungen auf dem kürzesten Weg, $0 < \\delta < 1$) und zahlt $c$ je eigener Verbindung: $u_i = \\sum_{j \\ne i} \\delta^{d(i,j)} - c \\cdot \\text{Grad}_i$.
2. **Stabil.** Ein Netz ist **paarweise stabil**, wenn kein Betrieb durch Kappen einer seiner Verbindungen gewinnt und kein Paar, das nicht verbunden ist, durch eine Verbindung so gewinnt, dass einer strikt und der andere mindestens schwach besser steht.
3. **Effizient.** Das Netz mit der größten Summe der Nutzen. Bei kleinen Kosten ist es das vollständige Netz, bei mittleren ein **Stern**, bei großen das leere Netz (Handformeln von Jackson und Wolinsky, hier gemessen).
4. **Die Lücke.** Der Stern ist stabil nur für $\\delta - \\delta^2 \\le c \\le \\delta$; unterhalb würden sich zwei Blätter verbinden, oberhalb kappt das Zentrum eine Verbindung. Ist der Stern effizient, aber (wegen $c > \\delta$) nicht stabil, so ist das beste stabile Netz schlechter, manchmal das leere.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Netz**")
    n = st.slider("Betriebe n", *bounds("n_slider"), key="n_slider", help="Wie viele Betriebe es gibt (4 bis 6: Alle möglichen Netze werden durchgerechnet).")
    pick = st.radio("Angezeigtes Netz", C.PICKS, key="pick_radio", format_func=lambda k: C.PICK_LABEL[k], help="Welches Netz oben gezeigt und geprüft wird.")
    seed = st.number_input("Zufalls-Seed der Dynamik", *bounds("seed_input"), key="seed_input", step=1, help="Bestimmt die Reihenfolge der Verbindungsänderungen bei „durch Zufallsdynamik erreicht“.")
    st.markdown("**Nutzen**")
    delta = st.slider("Abklingen δ", *bounds("delta_slider"), key="delta_slider", step=C.DELTA_STEP, help="Wie viel vom Nutzen eines Betriebs bei jeder zusätzlichen Verbindung auf dem Weg bleibt.")
    c = st.slider("Kosten c je Verbindung", *bounds("c_slider"), key="c_slider", step=C.COST_STEP, help="Was jeder der beiden Betriebe für seine Verbindung zahlt.")
    st.button("🎲 Neue Zufallsdynamik", width="stretch", on_click=randomize_seed)

sync_query_params({"n_slider": int(n), "delta_slider": round(float(delta), 2), "c_slider": round(float(c), 2), "pick_radio": pick, "seed_input": int(seed)})

settings = Settings(int(n), round(float(delta), 2), round(float(c), 2), pick, int(seed))
a = _analysis(settings)
price = None if (a.w_best_stable is None or a.w_best_stable <= 1e-9) else a.w_eff / a.w_best_stable

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Wohlfahrt des angezeigten Netzes", _de(a.w), delta=a.shape, delta_color="off")
m2.metric("Effizientes Netz", _de(a.w_eff), delta=" oder ".join(a.eff_shapes), delta_color="off")
m3.metric("Bestes stabiles Netz", _de(a.w_best_stable) if a.w_best_stable is not None else "–", delta=" oder ".join(a.best_stable_shapes) if a.best_stable_shapes else "keines", delta_color="off")
m4.metric("Preis der Stabilität", _de(price) if price is not None else ("–" if a.w_best_stable is None else "unbegrenzt"), delta=f"{a.n_stable_classes} stabile Netzformen", delta_color="off")
st.plotly_chart(build_network(a.adj, a.u, a.violations), width="stretch", key="main_chart")
st.caption("Farbe und Größe: Nutzen des Betriebs (dunkler und größer = mehr Nutzen; die Zahl steht im Tooltip). Rot gestrichelt: Verbindung, die jemand gern kappt; orange gepunktet: Paar, das sich gern verbinden würde. Die Anordnung auf dem Kreis folgt nur der Nummerierung.")
if a.stable != a.stable_vectorized:
    st.error("Prüfer und vektorisierte Fassung widersprechen sich bei der Stabilität.")
if a.path is not None:
    st.caption(f"Zufallsdynamik: {len(a.path) - 1} Änderungen ab dem leeren Netz" + (" bis zu einem stabilen Netz." if a.path_ended_stable else ", ohne Ende erreicht."))
kind_n, text_n = verdict_network(a.stable, a.w, a.w_eff, a.violations)
getattr(st, kind_n)(text_n)

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Entsteht von selbst das gemeinsam beste Netz?")
kind_g, text_g = verdict_gap(a.w_eff, a.w_best_stable, a.eff_shapes, a.best_stable_shapes, settings.delta, settings.c)
getattr(st, kind_g)(text_g)

st.markdown("---")

# --- Experiment 1: Landschaft --------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Landschaft – wo gibt es eine Lücke?")
st.caption(f"Alle Netze mit n = {settings.n} Betrieben für jede Zelle aus Kosten c (0,02 bis 1,58) und Abklingen δ (0,3 bis 0,9). Weiße Linien: die Schwellen von Jackson und Wolinsky; Stern: die gewählte Zelle.")
cells = _landscape(settings.n)
st.plotly_chart(build_landscape(cells, C.LANDSCAPE_DELTAS, C.LANDSCAPE_COSTS, settings.n, (settings.c, settings.delta)), width="stretch", key="landscape_chart")
summary = landscape_summary(cells)
kind_l, text_l = verdict_landscape(summary, settings.n)
getattr(st, kind_l)(text_l)

st.markdown("---")

# --- Experiment 2: Dynamik ----------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Wie entsteht das Netz?")
st.caption(f"Ab dem leeren Netz ändert in jedem Schritt zufällig eine Verbindung ihren Zustand, wenn das nach der Regel der paarweisen Stabilität lohnt, bis ein stabiles Netz erreicht ist ({C.DYN_RUNS} Läufe bei der gewählten Zelle).")
res_dyn = _dynamics(settings.n, settings.delta, settings.c, settings.seed)
st.plotly_chart(build_dynamics(res_dyn), width="stretch", key="dynamics_chart")
kind_d, text_d = verdict_dynamics(res_dyn, a.w_eff)
getattr(st, kind_d)(text_d)

st.markdown("---")

# --- Experiment 3: Brücke Ausfallrisiko -----------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Brücke Ausfallrisiko – welches Netz ist robust?")
st.caption(f"Dieselben Gestalten als Zahlungsnetz (Stück 6): Jeder Betrieb schuldet seinen Nachbarn gleich viel, Puffer b = {_de(C.PAY_BUFFER, 1)}; eine Firma verliert s ihrer externen Mittel, gemittelt über alle Positionen.")
rows_f = _fragility(settings.n)
st.plotly_chart(build_fragility(rows_f), width="stretch", key="fragility_chart")
kind_f, text_f = verdict_fragility(rows_f, a.best_stable_shapes, a.eff_shapes)
getattr(st, kind_f)(text_f)

st.markdown("---")

# --- Experiment 4: Brücke Netzwerkspiel ------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Brücke Netzwerkspiel – verschwindet die Lücke bei Komplementen?")
st.caption("Nutzen aus Stück 3: $u_i = x_i^2/2 - c\\cdot\\text{Grad}_i$ mit der Gleichgewichtsaktion $x = (I - \\delta A)^{-1}\\mathbf 1$ ($\\delta = 0{,}15$), Kosten von 0,1 bis 11,9 (dauert einige Sekunden).")
if st.button("Zellen mit dem Nutzen des Netzwerkspiels rechnen", key="game_btn"):
    st.session_state["game_n"] = settings.n
if st.session_state.get("game_n") == settings.n:
    res_game = _game(settings.n)
    kind_gm, text_gm = verdict_game(res_game, settings.n)
    getattr(st, kind_gm)(text_gm)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Beidseitige Zustimmung** | Zahlt nur einer die Verbindung (einseitiges Kaufen, Bala und Goyal 2000; Fabrikant u. a. 2003), ist es ein anderes Spiel mit anderen Gleichgewichten. | – |
| **Alle Betriebe gleich** | Verschieden große Betriebe sind nicht gerechnet; die Handformeln und alle Zahlen hier gelten für gleiche. | – |
| **Nutzen klingt mit dem Abstand ab, Kosten je Verbindung fest** | Andere Nutzenformen ändern die Schwellen und die Lücke; mit dem Nutzen des Netzwerkspiels verschwindet sie hier (Experiment 4). | Stück 3 (Netzwerkspiel) |
| **n höchstens 6** | Größere Netze werden nicht aufgezählt (n = 7 hat über zwei Millionen beschriftete Netze); die Lücke wuchs von n = 4 bis n = 6 (Tabellen der README), für größere n ist das nicht belegt. | – |
| **Keine Kostenteilung, keine Verhandlung** | Mit Ausgleichszahlungen zwischen zwei Partnern ließe sich ein bestehender Stern halten, solange er effizient ist. Das leere Netz bliebe bei $c > \\delta$ trotzdem stabil: Eine erste Verbindung bringt beiden zusammen $2(\\delta - c) < 0$. Nicht Teil der Demo. | Verhandeln-Linie |
| **Zufallsdynamik ohne Fehler** | Mit Fehlern (Jackson und Watts 2002) wählt die Dynamik unter den stabilen Netzen und Zyklen; das ist nicht gerechnet. | – |
| **Ausfallrisiko aus Stück 6** | Die Robustheit des Sterns hängt an der Annahme, dass Firmen mit wenigen Forderungen mehr externe Mittel haben. | Stück 6 (Zahlungsketten) |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wer-verbindet-sich-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind $n$ Betriebe, ein Abklingfaktor $\delta$ und Kosten $c$ je Verbindung. Gesucht sind die paarweise stabilen Netze und das Netz mit der größten Wohlfahrt.

| Symbol | Bedeutung |
|---|---|
| $g$, $ij$ | Netz als Menge von Verbindungen; Verbindung zwischen den Betrieben $i$ und $j$ |
| $d_g(i,j)$ | Zahl der Verbindungen auf dem kürzesten Weg von $i$ nach $j$ im Netz $g$ |
| $\delta$ | Anteil des Nutzens, der bei jedem Schritt auf dem Weg bleibt (zwischen 0 und 1) |
| $c$ | Kosten, die jeder der beiden Betriebe für seine Verbindung zahlt |
| $\deg_g(i)$ | Zahl der Verbindungen von Betrieb $i$ |
| $u_i(g)$, $W(g)$ | Nutzen von Betrieb $i$; Wohlfahrt, also die Summe aller Nutzen |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/wer-verbindet-sich-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Nutzen.** Ein Netz $g$ ist eine Menge ungeordneter Paare. $u_i(g) = \sum_{j \ne i} \delta^{d_g(i,j)} - c\,\deg_g(i)$ mit $d_g(i,j)$ = Länge des kürzesten Wegs (nicht erreichbar: Summand 0). Wohlfahrt $W(g) = \sum_i u_i(g)$.

**Paarweise Stabilität.** $g$ ist paarweise stabil, wenn (a) für jede Verbindung $ij \in g$ gilt $u_i(g) \ge u_i(g - ij)$ und $u_j(g) \ge u_j(g - ij)$ und (b) für jede fehlende Verbindung $ij \notin g$ aus
$u_i(g + ij) > u_i(g)$ folgt $u_j(g + ij) < u_j(g)$ (und umgekehrt). **Verbessernder Pfad:** eine Folge von Netzen, in der jeder Schritt eine Verbindung kappt, die jemand gern kappt, oder eine hinzufügt, die einer strikt und der andere mindestens schwach gern hat.

**Handformeln** (Jackson und Wolinsky 1996, hier durch Aufzählung geprüft). Effizient ist das vollständige Netz für $c < \delta - \delta^2$, ein Stern für $\delta - \delta^2 < c < \delta + (n-2)\delta^2/2$, darüber das leere Netz; genau auf der Schwelle
$c = \delta + (n-2)\delta^2/2$ sind Stern und leeres Netz gleich gut. Der Stern ist stabil für $\delta - \delta^2 \le c \le \delta$; das vollständige Netz ist für $c < \delta - \delta^2$ das einzige stabile; das leere Netz ist stabil genau dann, wenn $c \ge \delta$.

**Preis der Stabilität** $= W(\text{effizient}) / W(\text{bestes stabiles Netz})$ (nur definiert, wenn das beste stabile Netz positive Wohlfahrt hat).

**Zusammenfluss.** *Stück 3:* Nutzen $u_i = x_i^2/2 - c\,\deg_i$ mit $x = (I - \delta_g A)^{-1}\mathbf 1$. *Stück 6:* Das Netz als Zahlungsnetz $W_{ij} = a_{ij}/\deg_i$, Verrechnung nach Eisenberg und Noe, ein Schock $s$ auf eine Firma.

**Literatur.** Gelesen ist Jacksons Übersicht *A Survey of Models of Network Formation: Stability and Efficiency* (Fassung vom November 2003, frei unter web.stanford.edu/~jacksonm/netsurv.pdf): paarweise Stabilität,
Schwellen des Verbindungsmodells, verbessernde Pfade und Dynamik mit Fehlern. Die Originalarbeiten sind hier nach dieser Übersicht zitiert: Jackson, Wolinsky: *A Strategic Model of Social and Economic Networks.* Journal of Economic Theory 71, 1996, S. 44–74.
Jackson, Watts: *The Evolution of Social and Economic Networks.* Journal of Economic Theory 106(2), 2002, S. 265–295.
Bala, Goyal: *A Non-Cooperative Model of Network Formation.* Econometrica 68, 2000 (gerichtete Variante mit einseitigen Verbindungen, nur Einordnung).
Das Netzerzeugungsspiel von Fabrikant u. a. (2003) ist nach der Beschreibung bei Friedrich u. a. (arXiv:2207.03798) eingeordnet: Jeder kauft seine Verbindungen allein.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Spiele auf Netzen: vom Netzspiel zur Netzbildung](https://sebastianhanisch.net/konzepte-spiele-auf-netzen.html)."
)
