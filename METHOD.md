# Method: real NNI per head and its growth split

This file states the formulas in the order in which the code calculates them. The code is `nni_model/decomposition.py` and `nni_model/measures.py`.

## Indices

| Index | Symbol | Members |
|---|---|---|
| Economy | e | United States, euro area (21 members), United Kingdom, China, India, Japan |
| Year | t | 2000 to 2025; [t−1] is the year before |
| Edition | r | WDI of 8 October 2026; WDI of March 2024 |

## Inputs

| Variable | Unit | Source series |
|---|---|---|
| GDP | Local currency, current prices | WDI `NY.GDP.MKTP.CN` |
| GDP volume | Local currency, constant prices | WDI `NY.GDP.MKTP.KN` |
| Household consumption | Local currency, current prices | WDI `NE.CON.PRVT.CN` |
| Household consumption volume | US dollars, constant 2015 prices | WDI `NE.CON.PRVT.KD` |
| GNI | Local currency, current prices | WDI `NY.GNP.MKTP.CN` |
| GNI in dollars | US dollars, current prices | WDI `NY.GNP.MKTP.CD` |
| Adjusted NNI in dollars | US dollars, current prices | WDI `NY.ADJ.NNTY.CD` |
| Adjusted NNI per head in dollars | US dollars, current prices | WDI `NY.ADJ.NNTY.PC.CD` |
| Exchange rate | Local currency per US dollar, average over the year | WDI `PA.NUS.FCRF` |
| Household PPP | Local currency per international dollar | WDI `PA.NUS.PRVT.PP` |
| Population | Persons | WDI `SP.POP.TOTL` |
| Persons in work | Persons | Penn World Table 11.0, `emp` |
| Hours per worker | Hours a year | Penn World Table 11.0, `avh` |

For the euro area, each input is built from the 21 members (`nni_model/data.py`). Values in current prices are added up; volumes are chain-linked at the previous year's prices, with 2021 as the base year.

## Levels

Each formula below is an identity, except the ratio of NNI to GNI after its last published year.

```
NNI to GNI[e, t, r]
    = Adjusted NNI in dollars[e, t, r] / GNI in dollars[e, t, r]
```

WDI publishes adjusted NNI to 2021 (the United Kingdom to 2018). After that, the ratio is kept at its last published value, and the year is flagged "nowcast".

```
NNI[e, t, r]
    = GNI[e, t, r] × NNI to GNI[e, t, r]

GDP deflator[e, t, r]
    = GDP[e, t, r] / GDP volume[e, t, r]

Household deflator[e, t, r]
    = Household consumption[e, t, r] / Household consumption volume[e, t, r]

Unscaled real NNI per head[e, t, r]
    = NNI[e, t, r] / Household deflator[e, t, r] / Population[e, t, r]

Real NNI per head at constant 2021 PPPs[e, t, r]
    = NNI[e, 2021, r] / Household PPP[e, 2021, r] / Population[e, 2021, r]
      × Unscaled real NNI per head[e, t, r]
      / Unscaled real NNI per head[e, 2021, r]
```

WDI's household consumption volume is in dollars at one fixed exchange rate, so the household deflator and unscaled real NNI per head are used only as changes, or as ratios between two years of the same economy. The fixed rate then cancels.

## Growth split

`change(x)` is 100 × (ln x[e, t, r] − ln x[e, t−1, r]), in log points.

```
C1a income gap[e, t, r]
    = change(NNI / GDP)

C2 deflator mix[e, t, r]
    = change(GDP deflator) − change(Household deflator)

C4 real GDP per head[e, t, r]
    = change(GDP volume / Population)

Growth in real NNI per head[e, t, r]
    = change(Unscaled real NNI per head)
```

**Check 1 (identity).** C1a + C2 + C4 = growth in real NNI per head. It is exact because

```
NNI / (Household deflator × Population)
    = (NNI / GDP) × (GDP deflator / Household deflator) × (GDP volume / Population)
```

## Split of C4

Hours and persons in work are available to 2023. For later years, C4 is not split.

```
C4a output per hour worked[e, t, r]
    = change(GDP volume / (Persons in work × Hours per worker))

C4b hours per worker[e, t, r]
    = change(Hours per worker)

C4c workers per person[e, t, r]
    = change(Persons in work / Population)
```

**Check 2 (identity).** C4a + C4b + C4c = C4.

## Check against WDI

```
CHK[e, t, r]
    = change(Adjusted NNI per head in dollars × Exchange rate / Household deflator)
      − (C1a + C2 + C4)
```

CHK is zero where WDI converts at the official exchange rate. If it exceeds 1 percentage point, the data quality rating is Low.

## Known breaks

- **India, 2019:** the source of the employment data changes, so C4a and C4c move in opposite directions. Their sum is unaffected.
- **India, 2022:** GDP is on a new base from 2022, and on the old base for 2021.
