# 22-arcana digit-sum benchmark · v1

**Why can two calculators agree on the center of a chart but disagree on its diagonals?** Try 22 December 1999. Both calculations give a center of 7. One adds 5 to the upper-left corner and gets **12**. The other adds 7 to that corner and gets **14**. Changing this one reference value explains every observed numeric discrepancy in the ten examples below.

[Four-way observations](data/observations.csv) · [Center counts](data/centers.csv) · [Ordered tails](data/tails.csv) · [JSON](data/distribution.json) · [Python](benchmark.py)

This is a reproducible comparison of arithmetic conventions used in symbolic numerology. Version 1 names the rule tested here. The exercise establishes neither an official standard nor predictive or clinical validity.

## Reproduce it

Use Python 3.9 or newer. No network, accounts, dependencies or external services are required.

```sh
python3 benchmark.py
python3 benchmark.py --date 1999-12-22
python3 -m unittest -v
```

The default command verifies all four columns and compares fresh calendar counts to the checked-in files. A mismatch stops the run. The date command prints all 88 v1 values, the ordered tail and only the changes under the alternate rule. Use `python3 benchmark.py --write` to regenerate the three calendar files without altering observations.

## What was measured?

On 2026-12-29, ten synthetic Gregorian dates were compared across four public calculators. Each row in [observations.csv](data/observations.csv) represents one **date × chart position**. Of 3,520 possible site readings, 3,500 had visible values. Partner charts, chakra tables, ages assigned to intervals and textual interpretations are outside this comparison.

| State | Positions | How to read it |
| --- | ---: | --- |
| ALL4 | 812 | The four values agree. |
| DIFF | 48 | Visible values differ. All differences are on eight diagonal positions across six dates. |
| PARTIAL | 20 | TM did not show e1 or e2. MISSING is never zero. |

**Sources.** [DT](https://datemyst.com/), [MC](https://matrixdestinycalculator.com/), [MD](https://matrix-destiny.com/) and [TM](https://www.thematrixofdestiny.com/). Positions were matched by visible coordinates. DT and MC used SVG numbers and positions, with template order and arithmetic checks where transforms were absent. MD used location classes and normalized coordinates. TM used SVG coordinates. The numbers are a dated snapshot. Re-running the script checks the recorded observations, without querying today's versions of those sites.

DT, MC and MD match v1 at all 880 positions. All 860 visible TM readings match the variant using e. This is an explanation that fits the sample. Other input dates, later website versions and different implementations could produce different results.

| Case | Date | e | e1 | Tail, center outward | Differences |
| --- | --- | ---: | ---: | --- | ---: |
| 01 | 2000-02-29 | 3 | 6 | 18-6-15 | 8 |
| 02 | 1999-12-22 | 7 | 5 | 15-5-8 | 8 |
| 03 | 2000-01-01 | 8 | 16 | 12-16-4 | 8 |
| 04 | 2005-01-23 | 8 | 7 | 21-7-13 | 8 |
| 05 | 1993-10-31 | 9 | 9 | 18-9-9 | 0 |
| 06 | 1998-09-09 | 9 | 9 | 18-9-9 | 0 |
| 07 | 2005-05-06 | 9 | 9 | 9-9-18 | 0 |
| 08 | 2000-02-03 | 14 | 10 | 21-10-7 | 8 |
| 09 | 1984-11-30 | 9 | 9 | 18-9-9 | 0 |
| 10 | 2024-02-29 | 6 | 12 | 9-3-21 | 8 |

## The v1 rule

Keep the local calendar date as entered. Reject invalid dates. For a positive integer, **R** keeps 1 through 22 unchanged. Above 22, sum the decimal digits and repeat only while the result exceeds 22. Thus 22 stays 22, 23 becomes 5 and 29 becomes 11. Always sum the digits of the year first. Apply each reduction at the indicated step.

| Position | Recipe |
| --- | --- |
| Left, top, right, bottom | a = R(day), b = month, c = R(sum of year digits), S = a + b + c, d = R(S) |
| Center | e = R(S + d). Doubling d can change the answer. |
| Corners clockwise from upper left | f = R(a+b), g = R(b+c), y = R(c+d), k = R(d+a) |
| Four arms | For q in a,b,c,d use q1 = R(q+e), q2 = R(q+q1). Only a and b also get q3 = R(q1+e). |
| Beside the center | e1 = R(f+g+y+k), e2 = R(e+e1) |
| Each diagonal | Inner = R(corner+e1), outer = R(corner+inner). The alternative replaces e1 with e in the inner step. |
| Diagonal keys, inner first | f → s1,s2 · g → p1,p2 · y → s4,s3 · k → p3,p4 |
| Shared intersection | x = R(d1+c1), x1 = R(d1+x), x2 = R(c1+x) |
| Perimeter | Walk clockwise a,f,b,g,c,y,d,k,a from the left. Bisect each arc three times using R(left+right) for the midpoint. The 56 interior slots are t01…t63, skipping multiples of eight. |

For 1999-12-22, S = 22 + 12 + 10 = 44 and d = 8. The center is R(44+8) = 7. Doubling d would give 16. The corners are 7, 22, 18 and 3, so e1 = R(50) = 5. Compare s1 = R(7+5) = 12 with R(7+7) = 14. When e and e1 agree, this test cannot distinguish the rules.

## Why exactly 26 ordered tails?

Read **d1 → d2 → d** from the center outward, excluding the center. All three numbers depend only on S. Since 1 ≤ a,c ≤ 22 and 1 ≤ b ≤ 12, enumerating S = 3…56 gives an upper bound of 26 distinct triples and 16 personal centers. Enumerating actual dates supplies a witness for each. Some candidate sums need not occur in this date window.

The [calendar data](data/distribution.json) give each of **27,394 dates** from 1950-01-01 through 2024-12-31 the same weight. The counts describe this calendar, not observed birth frequencies. For example, **18-9-9** occurs on 2,177 days and **9-9-18** on 773. Sorting them would merge distinct results. In the tail CSV, `first_date` is the earliest witness in the window and `theoretical_sums` lists all candidate sums separated by spaces. Import the tail column as text to avoid date conversion.

## Resumo em português

Por que duas calculadoras da matriz do destino chegam ao mesmo centro e mostram diagonais diferentes? Em 22/12/1999, o canto superior esquerdo vale 7. Somar o valor dos quatro cantos já reduzido (5) dá 12. Usar o centro (7) dá 14. Essa troca explica as 48 diferenças numéricas observadas em dez datas. Em outras 20 posições, faltou um valor na tela. A contagem de 26 sequências considera a ordem do centro para fora e dá o mesmo peso a cada dia do calendário.

## Resumen en español

Al comparar dos matrices del destino, conviene fijarse en el número que se suma a cada esquina. Para el 22/12/1999, sumar 5 a la esquina superior izquierda da 12. Sumar el centro, que vale 7, da 14. Este cambio explica las 48 diferencias numéricas de la muestra. En otras 20 posiciones faltaba un dato. Al recorrer 27.394 fechas se obtienen 16 centros personales y 26 secuencias distintas en la cola kármica, leídas desde el centro hacia fuera.

## Attribution and scope

The team behind [Destiny Matrix Test](https://destinymatrixtest.com/) maintains this independent implementation and compiled the comparison. Its [interactive method comparison](https://destinymatrixtest.com/method) lets readers switch the diagonal rule. It is separate from the four observed sources. The project has no affiliation with those sources. Corrections are welcome with a synthetic date, position key and expected calculation. Please omit personal details.

[MIT license](LICENSE) for the implementation and accompanying original compilation. Third-party branding and websites remain with their owners.
