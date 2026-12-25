# Netzbildung: wer verbindet sich mit wem? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-netzbildung-demo.streamlit.app/)**

Stück 5, das letzte der Reihe **Spiele auf Netzen** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“, **Zusammenfluss** der Stücke [netzwerkspiel-demo](https://github.com/sebastian-hanisch/netzwerkspiel-demo) (Stück 3), [oeffentliche-gueter-netz-demo](https://github.com/sebastian-hanisch/oeffentliche-gueter-netz-demo) (Stück 4) und [zahlungsketten-demo](https://github.com/sebastian-hanisch/zahlungsketten-demo) (Stück 6). Anders als die Fall-Demos zeigt sie **ein** Verfahren an einem wachsenden Beispiel: das **Verbindungsmodell** von Jackson und Wolinsky mit **paarweiser Stabilität**. Vehikel: Betriebe (Spediteure, Subunternehmer) entscheiden, mit wem sie sich vernetzen; eine Verbindung kostet beide, der Nutzen eines anderen Betriebs klingt mit dem Abstand ab. Es gibt keine Daten echter Betriebe.

## Warum dieses Problem

Bisher waren die Netze gegeben. Hier entstehen sie, und jede Verbindung braucht die Zustimmung **beider**. Ein Netz ist dann **paarweise stabil**: Niemand kappt eine Verbindung gern, und kein Paar würde sich gern verbinden. Die Frage ist, ob von selbst das gemeinsam beste (**effiziente**) Netz entsteht. Die Antwort ist oft nein, und manchmal entsteht das Netz gar nicht.

## Befunde und Korrekturen gegenüber dem Plan

- **Der Plan nannte „in 33 % der Zellen ist das beste stabile Netz nicht effizient“ für n = 6 mit 116 Zellen aus einer ersten Vormessung.** Mit dem Raster dieser Demo (4 Werte von δ, 79 Kosten, 316 Zellen je n) sind es 23 / 30 / 35 % für n = 4 / 5 / 6 (Anteile der Rasterzellen, 74 / 94 / 110 von 316), die Lücke wächst also von n = 4 bis n = 6 (Tabelle 1).
- **Das Netz entsteht gar nicht:** Im größeren Teil dieser Lücke ist das beste stabile Netz das **leere** (bei n = 6 in 96 der 110 Lückenzellen; bezogen auf die Zellen mit positivem Optimum sind es 96 von 230). Der „Preis der Stabilität“ ist dort unbegrenzt und wird deshalb nur für die Zellen berichtet, in denen das beste stabile Netz positive Wohlfahrt hat.
- **Handformeln von Jackson und Wolinsky** (nach Jacksons Übersicht von 2003) stimmen mit der Aufzählung überein, mit zwei Ausnahmen genau auf der Schwelle, wo zwei Netze gleich gut sind (Tabelle 2).
- **Der Gegenbefund zu Stück 3 und der Befund zu Stück 6** (Tabellen 5 und 6) stehen im Plan als Brücken; sie sind hier gemessen.

## Modell

Betrieb $i$ erhält von jedem erreichbaren Betrieb $j$ den Nutzen $\delta^{d(i,j)}$ ($d$ = kürzester Weg, $0 < \delta < 1$) und zahlt $c$ je eigener Verbindung: $u_i = \sum_{j \ne i} \delta^{d(i,j)} - c \cdot \text{Grad}_i$. Wohlfahrt $= \sum_i u_i$. **Paarweise stabil:** kein Beteiligter gewinnt durch Kappen einer seiner Verbindungen, und für keine fehlende Verbindung gewinnt einer strikt und der andere mindestens schwach. **Effizient:** größte Wohlfahrt. Alle beschrifteten Netze mit $n \le 6$ Betrieben (bis 32 768) werden aufgezählt, die Stabilität gebündelt über alle Netze geprüft, bei n = 6 über die 156 Isomorphieklassen. Formeln im 📐-Expander der App.

## Methodik

Die Ergebnisansicht zeigt ein wählbares Netz (Standardgestalten, effizientes, bestes stabiles, durch Zufallsdynamik erreichtes) mit Nutzen je Betrieb und Prüfer; vier Experimente:

1. **Landschaft:** Raster über Kosten und Abklingen; Gestalt des effizienten und des besten stabilen Netzes, Lücke, leeres Netz.
2. **Wie entsteht das Netz?** Zufallsdynamik ab dem leeren Netz (400 Läufe je Zelle), Zyklen im Graphen der verbessernden Wechsel.
3. **Brücke Ausfallrisiko (Stück 6):** dieselben Gestalten als Zahlungsnetz, ein Schock auf eine Firma.
4. **Brücke Netzwerkspiel (Stück 3):** Stabilität und Effizienz mit dem Nutzen $x_i^2/2 - c\,\text{Grad}_i$.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen sind in `tests/test_claims.py` nachgerechnet; die Tabellen werden dort Zeile für Zeile gegen diese Datei geprüft (`tools/readme_rows.py` erzeugt sie). Die Aufzählung ist vollständig (keine Stichprobe), nur die Zufallsdynamik hat feste Seeds. Die Prozentwerte sind Anteile der Rasterzellen, keine Wahrscheinlichkeiten, und hängen am gewählten Raster. Raster: δ ∈ {0,3; 0,5; 0,7; 0,9}, c = 0,02 bis 1,58 in Schritten von 0,02 (316 Zellen je n).

**Tabelle 1: Lücke.** Zellen mit einem paarweise stabilen Netz; Zellen, in denen das beste stabile Netz nicht effizient ist; Zellen mit positivem Optimum und davon die, in denen das beste stabile Netz das leere ist; Preis der Stabilität (effizient / bestes stabiles, nur wo dieses positiv ist): Zahl der Zellen, Median, Maximum.

| n | Zellen | mit stabilem Netz | Lücke | Optimum > 0 | davon bestes stabiles Netz leer | Preis der Stabilität |
|---|---|---|---|---|---|---|
| 4 | 316 | 316 | 74 (23 %) | 194 | 74 (38 %) | – |
| 5 | 316 | 316 | 94 (30 %) | 214 | 89 (42 %) | 5 / 1,31 / 1,52 |
| 6 | 316 | 316 | 110 (35 %) | 230 | 96 (42 %) | 14 / 1,48 / 2,30 |

In jeder Zelle gibt es mindestens ein paarweise stabiles Netz. Bei n = 4 ist das beste stabile Netz in jeder Lückenzelle das leere.

**Tabelle 2: Handformeln.** Effizient ist das vollständige Netz für $c < \delta - \delta^2$, ein Stern für $\delta - \delta^2 < c < \delta + (n-2)\delta^2/2$, darüber das leere Netz. Der Stern ist stabil für $\delta - \delta^2 \le c \le \delta$; für $c < \delta - \delta^2$ ist das vollständige Netz das einzige stabile.

| n | effizient = Formel | Stern stabil im Bereich | vollständig einziges stabiles |
|---|---|---|---|
| 4 | 316 von 316 (Gleichstand auf der Schwelle: 0) | 84 von 84 | 36 von 36 |
| 5 | 316 von 316 (Gleichstand auf der Schwelle: 0) | 84 von 84 | 36 von 36 |
| 6 | 316 von 316 (Gleichstand auf der Schwelle: 2) | 84 von 84 | 36 von 36 |

Die zwei Gleichstände bei n = 6 liegen genau auf der Schwelle $c = \delta + (n-2)\delta^2/2$ (δ = 0,3, c = 0,48 und δ = 0,5, c = 1,0), wo Stern und leeres Netz gleich gut sind. Das leere Netz ist stabil genau dann, wenn $c \ge \delta$; das vollständige genau dann, wenn $c \le \delta - \delta^2$ (in jeder Zelle des Rasters geprüft).

**Tabelle 3: Beispielzellen** (n = 6). Gestalt und Wohlfahrt des effizienten und des besten stabilen Netzes; Zahl der stabilen Netzformen (Isomorphieklassen).

| δ | c | effizient | Wohlfahrt | bestes stabiles | Wohlfahrt | stabile Netzformen |
|---|---|---|---|---|---|---|
| 0,5 | 0,20 | vollständig | 9,00 | vollständig | 9,00 | 1 |
| 0,5 | 0,30 | Stern | 7,00 | Stern | 7,00 | 4 |
| 0,5 | 0,55 | Stern | 4,50 | Kreis | 3,15 | 3 |
| 0,5 | 0,62 | Stern | 3,80 | Kreis | 2,31 | 2 |
| 0,5 | 0,80 | Stern | 2,00 | leer | 0,00 | 1 |
| 0,7 | 0,40 | Stern | 12,80 | Stern | 12,80 | 5 |
| 0,9 | 0,95 | Stern | 15,70 | leer | 0,00 | 1 |

**Verbessernde Pfade.** Der Graph der verbessernden Wechsel (hinzufügen: einer strikt, der andere schwach besser; kappen: ein Beteiligter strikt besser) hat in **0 von 948 Zellen** (n = 4, 5, 6 mal 316) einen Zyklus. Zyklen sind möglich: Jackson und Watts (2002) zeigen an einem Tauschbeispiel, dass es kein paarweise stabiles Netz geben kann (nach Jacksons Übersicht von 2003); in diesem Modell und bei diesen n fanden sich keine.

**Tabelle 4: Zufallsdynamik** (n = 6, 400 Läufe je Zelle, ab dem leeren Netz, zufälliger verbessernder Wechsel bis zu einem stabilen Netz). Anteil der Läufe, die im effizienten Netz enden; Wohlfahrt im Median relativ zum Optimum; häufigste erreichte Gestalt.

| δ | c | effizient erreicht | Wohlfahrt / Optimum | häufigste Gestalt |
|---|---|---|---|---|
| 0,5 | 0,30 | 0,8 % | 96 % | sonstige zusammenhängend (397 von 400) |
| 0,5 | 0,45 | 0,8 % | 84 % | sonstige zusammenhängend (372 von 400) |
| 0,5 | 0,55 | 0,0 % | 0 % | leer (400 von 400) |
| 0,7 | 0,40 | 0,8 % | 92 % | sonstige zusammenhängend (372 von 400) |
| 0,7 | 0,70 | 0,0 % | 0 % | leer (400 von 400) |
| 0,9 | 0,50 | 0,8 % | 95 % | sonstige zusammenhängend (286 von 400) |
| 0,9 | 0,95 | 0,0 % | 0 % | leer (400 von 400) |

Die Dynamik trifft den effizienten Stern in höchstens 1 % der Läufe (die 0,8 % sind 3 von 400 Läufen und in allen vier Zellen gleich: Der exakte Anteil dieser Zufallsdynamik ist in jeder der vier Zellen 0,63 %, und der Seed ist derselbe), erreicht aber im Median 84 bis 96 % des Optimums (Zellen mit c < δ). Bei c ≥ δ endet **jeder** Lauf im leeren Netz: Keine einzelne Verbindung lohnt sich, obwohl der Stern gemeinsam gut wäre.

**Tabelle 5: Brücke Ausfallrisiko (Stück 6)** (n = 6, Puffer b = 0,1). Dieselben Gestalten als Zahlungsnetz (jeder Betrieb schuldet seinen Nachbarn gleich viel), eine Firma verliert s ihrer externen Mittel; mittlerer Ausfallanteil über alle Positionen des Schocks.

| Gestalt | s = 0,3 | 0,6 | 1,0 | 2,0 |
|---|---|---|---|---|
| Stern | 13,9 % | 13,9 % | 13,9 % | 13,9 % |
| Pfad | 11,1 % | 16,7 % | 50,0 % | 50,0 % |
| Kreis | 16,7 % | 83,3 % | 100,0 % | 100,0 % |
| vollständig | 16,7 % | 16,7 % | 100,0 % | 100,0 % |

Das beste stabile Netz der Zelle δ = 0,5, c = 0,55 (der Kreis) ist bei s ≥ 0,6 deutlich anfälliger als das effiziente (der Stern, dort das robusteste); beim größten Schock ist das vollständige Netz ebenso anfällig wie der Kreis, und bei s = 0,3 ist der Pfad robuster als der Stern. Das hängt an der Annahme aus Stück 6, dass Firmen mit wenigen Forderungen mehr externe Mittel haben (die Blätter des Sterns halten viel).

**Tabelle 6: Brücke Netzwerkspiel (Stück 3).** Nutzen $x_i^2/2 - c\,\text{Grad}_i$ mit $x = (I - \delta_g A)^{-1}\mathbf 1$; Kosten c = 0,1 bis 11,9 in Schritten von 0,1. Zellen und Zellen, in denen das beste stabile Netz nicht effizient ist.

| n | δ im Spiel | Zellen | Lücke |
|---|---|---|---|
| 5 | 0,10 | 119 | 0 |
| 5 | 0,15 | 119 | 0 |
| 6 | 0,10 | 119 | 0 |
| 6 | 0,15 | 119 | 0 |

Mit Komplementen gibt es **in keiner der 476 Zellen** eine Lücke. In 452 dieser Zellen ist das leere Netz stabil und effizient (je nach n und δ ab Kosten zwischen 0,3 und 1,5; in zwei dieser Zellen ist das vollständige Netz gleich gut), das Ergebnis ist dort trivial; in den übrigen 24 Zellen sind nur Netze mit Verbindungen effizient, und auch dort ist das beste stabile Netz effizient. Das ist ein **Gegenbefund** zum Verbindungsmodell mit Abklingen; er gilt nur für diese Nutzenform, diese δ und n = 5, 6.

## Ehrliche Grenzen

- **n höchstens 6.** Für n = 7 hat die Aufzählung über zwei Millionen beschriftete Netze; die vektorisierte Fassung ist dafür zu groß. Die Lücke wuchs von n = 4 bis n = 6 (drei Werte, ein festes Kostenraster); für größere n ist das nicht belegt, die Quoten gelten also nicht für größere Netze.
- **Beidseitige Zustimmung, gleiche Betriebe, Kosten je Verbindung fest.** Einseitiges Kaufen (Bala und Goyal 2000; Fabrikant u. a. 2003) ist ein anderes Spiel und nicht gerechnet; Kostenteilung und Verhandlung fehlen.
- **Zufallsdynamik nur in sieben Zellen mit je 400 Läufen,** ohne Fehler im Verhalten (Jackson und Watts 2002 untersuchen solche Fehler; nach Jacksons Übersicht wählt die Dynamik dann unter den stabilen Netzen aus); „keine Zyklen“ gilt für dieses Modell und n ≤ 6.
- **Die Aussage zu Stück 6** (Kreis anfällig, Stern robust) hängt an der Modellannahme der externen Mittel und an einem einzelnen Schock; sie ist kein Satz über Netze. **Die Aussage zu Stück 3** gilt für die gerechneten δ und n.
- **Quellen:** Gelesen ist Jacksons Übersicht *A Survey of Models of Network Formation* (November 2003, web.stanford.edu/~jacksonm/netsurv.pdf); Jackson und Wolinsky 1996, Jackson und Watts 2002 sowie Bala und Goyal 2000 sind nach ihr zitiert, das Spiel von Fabrikant u. a. 2003 nach Friedrich u. a. (arXiv:2207.03798). Die Originalarbeiten sind nicht gelesen.

## Verifikation

- **Kern:** Nutzen gegen Handrechnung (Stern auf drei Betrieben, Dreieck, Weg auf vier Betrieben), Stabilität des Sterns auf drei Betrieben an drei Kostenwerten von Hand, leeres Netz stabil genau bei c ≥ δ, Gestaltzahlen (1, 1, 6, 60, 360 beschriftete Netze für leer, vollständig, Stern, Kreis, Pfad bei n = 6), Isomorphieklassen (2, 4, 11, 34, 156).
- **Orakel (anderer Rechenweg):** `networkx` (Isomorphieklassen gegen den Graphenatlas, Klassenmitglieder isomorph, Vertreter paarweise nicht isomorph, kürzeste Wege und Nutzen); die Schleifenfassung für ein einzelnes Netz (Breitensuche, Kante für Kante) gegen die vektorisierte Fassung über alle 1 024 Netze mit 5 Betrieben und über Stichproben bei n = 6; Klassenfassung gegen Gesamtfassung; die Handformeln gegen das ganze Raster; Aufzählung der verbessernden Pfade auf Zyklen; Nutzen des Netzwerkspiels gegen eine Einzellösung je Netz; die Verrechnung gegen die Quelle in `zahlungsketten-demo`.
- **Eigenschaftstests:** Umbenennen der Betriebe, Nutzen fällt in c und steigt in δ, leeres Netz und einzelne Verbindung, Wohlfahrt gleich Summe der Nutzen und geschlossene Form für das vollständige Netz, effizient mindestens so gut wie jedes stabile Netz, Zellstatistik gegen Gesamtrechnung, isolierter Betrieb, Dynamik endet im leeren Netz genau bei c ≥ δ.
- **Randfälle:** n = 2, alle Reglergrenzen mit allen acht Netzwahlen, Gleichstand bei der Wahl des effizienten Netzes, Zellen am Rand, Worst-Case bei n = 6.
- **Verdikte** als reine Funktionen an handgesetzten Werten; **Presets, Layout, AppTest-Rauchtest** (jeder Button, jeder Regler an Minimum und Maximum), **Footer**, **Laufzeit-Importe**.
- **Behauptungen:** `tests/test_claims.py` rechnet jede Zahl dieser Datei nach.
- **Umfang:** 95 Tests, rund 520 Sekunden (AppTest, vollständige Aufzählung aller Netze, Orakel mit networkx); `tools/readme_rows.py` ist kein Test, sondern erzeugt die Tabellen, die `test_claims.py` prüft.
- **Nicht gelaufen:** Mutationstests (seit 2026-10-28 nicht mehr Teil des Ablaufs); die Aussagenprüfung durch unabhängige Prüfer steht noch aus.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: Ergebnis, Kernfrage, vier Experimente, Grenzen, Formeln |
| `nbd_algorithm.py` | Kern: Nutzen, paarweise Stabilität (vektorisiert und als Prüfer), verbessernde Pfade, Handformeln |
| `nbd_constants.py` | Regler-Grenzen, Raster, Presets |
| `nbd_evaluation.py` | Analyse, Landschaft, Dynamik, Brücken, Verdikte (reine Funktionen) |
| `nbd_layout.py` | Fester Kopf (Stylesheet) |
| `nbd_payments.py` | Verrechnung von Zahlungsketten, aus `zahlungsketten-demo` übernommen und gekürzt |
| `nbd_presets.py` | Permalink (Begrenzen), Presets, Zufalls-Seed-Button, Auswahlregler |
| `nbd_scenario.py` | Alle beschrifteten Netze bis 6 Betriebe, Abstandsprofile, Gestalten, Isomorphieklassen, Layout |
| `nbd_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tools/readme_rows.py` | erzeugt die README-Tabellen über dieselben Funktionen wie die App |
| `requirements-dev.txt` | Laufzeit plus pytest und networkx (nur für Gegenproben) |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Mini-Netze, Orakel, Eigenschaften, Randfälle, Claims, Presets, Layout, AppTest, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **n = 7 und größer** (Atlas-Fassung oder Stichproben), **einseitiges Kaufen** (Nash-Netze nach Bala und Goyal; Netzerzeugungsspiel nach Fabrikant u. a.), **heterogene Betriebe**, **Kostenteilung und Verhandlung**.
- **Zufallsdynamik mit Fehlern** (stochastische Stabilität nach Jackson und Watts).
- **Öffentliche Güter (Stück 4) als Nutzen:** nur Verweis; **PDF-Export** der Ergebnisse.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die CI läuft mit Python 3.12; für die Streamlit Community Cloud ist die Python-Version im Dashboard einzustellen (3.12 empfohlen).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Spiele auf Netzen: vom Netzspiel zur Netzbildung](https://sebastianhanisch.net/konzepte-spiele-auf-netzen.html).
