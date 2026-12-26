# Pfaffian-Profil · Pfaffian profile

[Deutsch](../README.de.md) · [English](../README.md) · [Paper V](../frontend/papers/05_Pfaffian_Profiles.pdf) · [Lean records](../lean/updates.log)

## In einer Minute ausprobieren

Wie stark kann sich eine Messgröße ändern, wenn wir die Matrix ein kleines Stück bewegen? Öffne **Pfaffian-Profil** und wähle **Nullniveau**. Die Matrix F hat vier Zeilen und sechs Spalten. Die schiefsymmetrische Matrix D paart die sechs Spalten mit den Stärken 2, 1 und ½.

* Das Maximum des Pfaffianbetrags ist hier **½**. Bei Ziel 100 % beträgt der kleinste Winkel zwischen den beiden Niveaus **30°**. Das ist der beste Wert über alle zulässigen Start- und Endmatrizen. Für deine konkrete Startmatrix kann der Weg länger sein.
* Wähle **Komplexe Phase**. Der Pfaffian ist jetzt 0,5i und sein Betrag 0,5. Die Paarung verwendet die Transponierte auch bei komplexen Zahlen.
* **Zwischenwert** zeigt das Profil. Türkis markiert die größtmögliche Steigung bei jedem Betrag, der Punkt die aktuelle Gradientenlänge. Die Tabelle gibt die Quadrate an. Bei null gilt ein eigener Satz zur lokalen Steigung.
* Für **eigene Daten** gib F und D zeilenweise oder als JSON ein. Wähle das Ziel in Prozent, klicke auf **Profil berechnen** und speichere bei Bedarf das Ergebnis mit **JSON**. Das Ändern eines Feldes entfernt die alte Auswertung.

Bei einem Zehn-Orbital-Zustand kann der Validator auch die 80 Amplituden mit genau einem besetzten Orbital aus 0 bis 3 als vier Zeilen mit je 20 Spalten übernehmen. Lade dazu im Dashboard **Zufällige Vierform** und wähle **4 × 20 · Aus aktuellem Zustand**. Im Paarmaximum ist diese Teilmatrix null. Dort gibt es nichts zu normieren. Die Rechnung prüft eine Eigenschaft der Teilmatrix. Aus ihr allein folgt keine obere Schranke für die Reinheit des Gesamtzustands.

## Reproduce the 4 × 6 example

```python
from math import degrees
from mqv.pfaffian import profile, samples

record = profile(**samples()["zero"])
print(record["maximum"], degrees(record["min_angle"]))  # 0.5, about 30
```

![The interior example on the extremal arc](Pfaffian.png)

The **Pfaffian Profile** panel has its own inputs and JSON export. The ordinary state report stays attached to the last quantum input. The Python function and `POST /api/pfaffian` accept `F`, `D`, optional `normalize` (default false) and `target` (fraction from 0 to 1, default 1). The browser displays the target as a percentage. Angles in the JSON record are radians. The response includes the submitted input and the evidence records. For example, the following two-row input has level one and asks for the least angle to level zero.

```json
{"F":[[1,0],[0,1]],"D":[[0,1],[-1,0]],"normalize":true,"target":0}
```

Use 2, 4, 6, 8 or 10 rows and 1 to 32 columns for F. D is square with one row per column of F. Entries may be real or complex, including strings such as `"1+2j"`. For nonzero D the maximum entry modulus must lie between 1e-20 and 1e20. D must be skew under ordinary transpose. F must have unit Frobenius norm within 1e-10 unless explicit normalization is selected. Evaluation uses the normalized representative and records its input norm.

## Reading the numbers

Write n = 2r for the row count. The signed value is the Pfaffian of the alternating matrix $2FDF^{\mathsf T}$. The level is its modulus p. Ordinary transpose inside this expression is essential. The numerical implementation uses simultaneous row and column swaps, keeps the sign and separately checks the determinant identity.

The singular values of D occur in pairs, with possible zeros. M is the product of the r largest pair strengths, counting each pair once. For sufficient rank define

$$
P = M/r^r,\qquad A = 2^r M/(n-1)^{(n-1)/2}.
$$

P is the maximum level. Solve $u(1-u)^{n-1}=(p/A)^2$ on $[0,1/n]$. At a positive level the greatest squared spherical gradient is $A^2(1-u)^{n-2}(1-nu)^2$. At zero the maximum local slope is A. The least projective angle between two levels is the absolute difference of their values of $\arcsin\sqrt u$. These statements concern the whole unit sphere for fixed D. The curve plots the gradient norm relative to A against the level relative to P.

For the input matrix at positive level, MQV solves $(FDF^{\mathsf T})C=FD$ and evaluates the norm squared of $p(\overline C-nF)$. The tests compare this derivative to finite differences of the determinant on the normalized sphere. `detector_coordinates` is a lower bound for fixed linear observations deciding zero versus nonzero on the **entire matrix space**. A separate unit-sphere question appears in Appendix C of Paper V.

## Limits of the numerical calculation

* Rank uses paired singular values with a cutoff of 1e-10 times the largest. `LOW_NUMERICAL_RANK` leaves the maximum unresolved. If D vanishes or there are fewer columns than rows, `ZERO_MAP` reports maximum zero.
* `ZERO_OR_NEAR` covers levels up to 1e-10 of the maximum. No gradient is returned there. `INCONCLUSIVE` can indicate a poorly conditioned solve or a failed numerical consistency check.
* The 4 × 20 option uses the **input** basis. The columns index triples of the last six orbitals in lexicographic order. The anti-diagonal sign for a zero-based triple T is $(-1)^{\sum T}$. The option appears when the sector mass exceeds 1e-16. The reported mass precedes normalization. This choice is independent of the natural basis used for the other block diagnostics.
* The algebraic results are recorded as `FullPf.full_profile`, `zero_maximum`, `low_rank` and `detector_dimension`. Python, singular values, the input basis conversion and browser graphics are numerical. No validity test for a full quantum state follows from this panel alone.
