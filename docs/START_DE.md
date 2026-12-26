# Schnellstart auf dem Mac

Doppelklick auf **Start_MAAT_Quantum.command** im Projektordner. Die erste Einrichtung braucht Python ab 3.11 und für fehlende Pakete Internet. Danach läuft die Auswertung lokal. Der Browser öffnet [MQV](http://127.0.0.1:8764/). Das Terminalfenster hält den Dienst am Leben. Mit Ctrl-C beendest du ihn. Falls die Datei ihr Ausführungsrecht beim Entpacken verloren hat, im Projektordner `bash Start_MAAT_Quantum.command` ausführen.

## Die erste Gegenprobe

Unter **Paarstruktur** auf **Vergleichen** klicken. Beim Vergleichszustand A wurde nur das Vorzeichen der schwersten Kante umgedreht. Die gesamte Matrix γ₁ bleibt gleich. Bei γ₂ beträgt der Abstand in der Frobeniusnorm rund 0,19245. Die Zweiteilchenreinheit sinkt von 89/972 auf 65/972. Diese Messung illustriert den Informationsverlust der Projektion.

## Drei weitere Experimente

1. **Purity Explorer** mit zehn Orbitalen und reinem Zustand öffnen. Gib exakt `7/54` und `90.69808/972` ein. Die Grenze ist strikt und der Wert fällt durch. Mit `90/972` besteht diese Einzelprüfung. Ob so ein Zustand existiert, bleibt offen.
2. Unter **Paarstruktur** das Phasenbeispiel laden. Die beiden ausgewählten Drehungen helfen nur gemeinsam. Die irrationale Startamplitude ist im Browser gerundet, daher bleibt die exakte Prüfung bei `7/54` für diesen Vektor inaktiv.
3. Im [Pfaffian-Profil](PFAFFIAN.md) das Beispiel **Komplexe Phase** öffnen. Der Pfaffian ist rein imaginär. Sein Betrag erreicht trotzdem ½. Beim **Nullniveau** ist die gesondert berechnete Steigung entscheidend.

## Eigene Daten

- **Quantenzustand** bietet die vollständige Slater-Basis und zehn Paaramplituden. Bei d = 10 erwartet die erste Darstellung 210 Werte. Ein vollständiger antisymmetrischer Tensor ist ebenso möglich. Mit dem Häkchen erlaubt man das Teilen durch die Norm. Die Ausgangsnorm bleibt im Bericht.
- **Dichtematrizen** akzeptiert eine oder beide Matrizen. Die Anzeige zeigt anfangs das bisherige Ergebnis. Für die Einzelprüfung das jeweils andere Feld leeren. Die Spur vor der Umrechnung auswählen. Für geordnete Paare bei d = 10 ist γ₂ eine 100×100-Matrix, für aufsteigende Paare eine 45×45-Matrix.
- **Purity Explorer** akzeptiert Brüche wie `7/54` oder Dezimalzahlen mit Punkt. Die Fehler sind absolute Halbbreiten. Bei Messwerten oder Matrizen nur dann „Reinen Ausgangszustand voraussetzen“ wählen, wenn das tatsächlich begründet ist. Bei unbekannter Präparation das Feld leer lassen. Im Diagramm gilt die Schraffur für reine Zustände. Die freie Fläche kann weitere ausgeschlossene Punkte enthalten.
- **Schranken** und **Lean-Verifikation** zeigen die mathematischen Voraussetzungen. Die Protokolle, Formelsammlung, Originaltitel und Prüfberichte sind auf Englisch. Ein Klick auf eine Prüfzeile führt zur zugehörigen Aussage.
- **Counterexample Lab** vergleicht auf Wunsch beide Verfahren vom selben Start aus. Der Filter „Ungepaartes Spektrum“ behält Resultate mit numerisch erkennbarer Aufspaltung zurück. Ein kleiner Zielfehler ist von exakter Gleichheit zu unterscheiden. Speichere die Endvektoren vor der nächsten Suche. Der Lean-Export enthält rationale Rohdaten.
- **Export & Berichte** bietet fünf Formate. JSON enthält auch die Matrizen. PDF und CSV enthalten ebenfalls die Eingabedaten. Vor einer Weitergabe auf Vertraulichkeit prüfen.

## Ergebnisse lesen

| Anzeige | Bedeutung |
|---|---|
| PASS | Diese Bedingung wurde im angegebenen Prüfmodus erfüllt. |
| FAIL | Die Daten verletzen die Bedingung unter den gesetzten Annahmen und Toleranzen. Zuerst Spur, Basis, Reinheitsannahme und Messfehler prüfen. |
| INCONCLUSIVE | Grenzfall, Messintervall oder zu geringe numerische Trennschärfe. |
| NOT APPLICABLE | Voraussetzungen fehlen oder die Aussage gehört zu einem anderen Geltungsbereich. |
| RESEARCH | Forschungsinformation ohne ausschließende Wirkung. |

Die Zahl im Dashboard zählt Einzelprüfungen einschließlich mehrerer historischer Grenzen. Sie misst weder die Wahrscheinlichkeit eines physikalisch möglichen Zustands noch die Zahl unabhängiger Beweise. Der Abstand im Dashboard bezieht sich bei zehn Orbitalen auf die affine Gerade. Die Abstände zu den einzelnen schärferen Schranken stehen in der Tabelle. Für Gleichungen ist die Reserve der negative Betrag des Residuals. Für Messintervalle entscheidet das gesamte Intervall.

[Mathematisches Audit](AUDIT.md) · [Dateiformate](GUIDE.md) · [Reproduktion](REPRODUCE.md)
