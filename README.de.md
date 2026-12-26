# MAAT Quantum Validator · Version 1.1.0

Christof Krieg · unabhängiger Forscher, Deutschland · 26. Dezember 2026

[English](README.md) · [Deutscher Schnellstart](docs/START_DE.md) · [Beispielbericht](docs/Example_Report.pdf) · [Wissenschaftliche Prüfung](docs/AUDIT.md)

**Wie viel verrät die Einteilchenmatrix über einen Zustand von vier Fermionen?** MQV prüft notwendige mathematische Bedingungen für vier bis zehn Orbitale. Du kannst einen vollständigen Zustandsvektor, reduzierte Dichtematrizen oder einzelne Messwerte samt Fehlerintervallen eingeben. Ein bestandener Test allein belegt keine physikalische Realisierbarkeit.

![Dashboard mit dem Extremalzustand im Fünf-Paare-Modell](docs/Dashboard.png)

## Neu in Version 1.1

* **[Pfaffian-Profil](docs/PFAFFIAN.md)** untersucht auch rechteckige reelle und komplexe Matrizen. Wähle **Nullniveau** mit Ziel 100 %. Beim Beispiel mit vier Zeilen und sechs Spalten liegen Null und Maximum mindestens 30° auseinander. Du kannst eigene Matrizen eingeben, den Zielwert ändern und das Ergebnis als JSON speichern.
* **Zwei Phasendrehungen** unter **Paarstruktur** zeigt einen überraschenden Effekt. Jede der beiden Drehungen für sich senkt den Wert $972p_2$ von 76,79 auf 76,25. Zusammen erhöhen sie ihn auf 82,62. Die Einteilchenmatrix bleibt gleich.
* Das Dashboard prüft bei exakt $p_1=7/54$ die strikte globale Schranke. Wähle nacheinander **Skalarer Kandidat** und **Ausgeschlossene Grenze**. Der erste Wert liegt im offenen Forschungsbereich. Der zweite liegt genau auf der ausgeschlossenen Grenze.

## Auf dem Mac starten

Lade das Repository herunter und öffne **Start_MAAT_Quantum.command** im Projektordner. Die erste Einrichtung braucht Python ab 3.11 und für fehlende Pakete Internet. Danach läuft die Auswertung lokal. Der Browser öffnet [MQV auf deinem Gerät](http://127.0.0.1:8764/). Eine Anleitung für Terminal und Linux steht in der [englischen Projektübersicht](README.md#run-locally).

## Ein Experiment zum Nachrechnen

1. Öffne **Paarstruktur** und klicke auf **Vergleichen**. Die beiden voreingestellten Zustände unterscheiden sich nur im Vorzeichen einer Amplitude.
2. Die gesamte Einteilchenmatrix bleibt gleich. Bei gleicher Einteilchenreinheit 7/54 sinkt die Zweiteilchenreinheit von 89/972 auf 65/972.
3. Wähle im Dashboard **Skalarer Kandidat**. Der Messwert 90/972 übersteigt den bekannten Paarwert. Ohne Nachweis der Paarstruktur lässt sich daraus keine Verletzung des Paarsatzes ableiten.

## Was ist bewiesen?

| Aussage bei Einteilchenreinheit 7/54 | Geltungsbereich |
|---|---|
| Maximum 84/972 | Reine Zustände in acht oder neun Orbitalen, in Lean bewiesen |
| Maximum 89/972 | Fünf-Paare-Modell, einschließlich komplexer Amplituden, in Lean bewiesen |
| Strikt unter 90,69808/972 | Alle normierten reinen Zustände in zehn Orbitalen, auch komplex und ohne Paarannahme, in Lean bewiesen |
| Maximum 89/972 im gesamten Zehn-Orbital-Raum | Offene Vermutung |

Der Status des Satzes und das Ergebnis der konkreten Eingabe stehen in getrennten Spalten. Die Anwendung wertet Daten in Python aus. Die [Lean-Abfragen](lean/Check.lean) beziehen sich auf das eigenständige [MAAT-SO10-Lean-Projekt](https://github.com/Chris4081/MAAT-SO10-Lean/tree/f3c681c0a8154805ce28642311699495379a6666). Die [13 ergänzten Satztypen](lean/updates.log) stammen aus einem jüngeren Stand desselben Projekts. Für die normale Benutzung brauchst du keine Lean-Installation.

## Selbst prüfen

- [Alle Bedingungen](docs/BOUNDS.md) und [maschinenlesbarer Katalog](mqv/bounds/registry.json)
- [Eingabeformate](docs/GUIDE.md), [Beispiele](examples/) und [fünf Forschungsarbeiten](frontend/papers/)
- [Prüfanleitung](docs/REPRODUCE.md), [Tests](tests/) und [Benchmark](docs/benchmark.json)
- [Lizenz und Quellen](NOTICE.md)
