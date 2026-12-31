# Method: the NNI model

The model calculates real net national income (NNI) per head for six economies, and splits its growth into parts that add up exactly.

This is the specification of the model. The same text is in *The Governed RAG*, in the part ["The data product used to demonstrate the Governed RAG"](https://github.com/lavanito/python-rag-textbook/blob/main/book/data_product.md), which also explains why this example was chosen. If one of the two is changed, the other is changed too.

## How the calculation model is documented

The documentation is a specification. It does not depend on any programming language, and it can be read from top to bottom, because no variable is used before it is defined.

- **A variable** is written as its name with its indices in square brackets, such as GDP[e, t, r].
- **Units and allowed ranges** are in the tables, not in the formulas.
- **Each formula is marked** as an identity, which is true by definition, or as an estimate, which is not.
- **Each condition that must be true** is written as a check.

In code, the model is a class. The inputs are its data, the formulas are its methods, and the checks are its tests. The section "The model as a class" shows which is which.

### Terms

Each term has one meaning.

- **Edition** is the published version of the data in which a value was current. "Release" and "vintage" are not used.
- **Volume** is a value at constant prices. "Real" is used only in the names of measures.
- **Deflator** is a value at current prices divided by the volume of the same thing.
- **Adjusted NNI** is the World Bank's series: GNI less depreciation of fixed capital and depletion of natural resources. "NNI" in this specification always means adjusted NNI.
- **Persons in work** includes the self-employed. "Employees" is not used.
- **Log point** is 100 times the change in the natural logarithm. For small changes, it is almost the same as one per cent. Log points are used because the parts then add up exactly.

### Indices

| Index | Symbol | Members |
| --- | --- | --- |
| Economy | e | United States, euro area, United Kingdom, Japan, China, India |
| Member of the euro area | m | 21 economies: Austria, Belgium, Bulgaria, Croatia, Cyprus, Estonia, Finland, France, Germany, Greece, Ireland, Italy, Latvia, Lithuania, Luxembourg, Malta, Netherlands, Portugal, Slovakia, Slovenia, Spain |
| Year | t | 2000 to 2025; t − 1 is the year before |
| Edition | r | World Development Indicators (WDI) of 8 October 2026 ("latest"); WDI of March 2024 ("archive") |

One edition is used throughout a calculation. A model often has one more index, for who may see each output. It is not needed here, because all the inputs are public.

The archive edition has less data. It ends in 2022, the euro area cannot be calculated from it, and hours worked are not used with it.

### Inputs

All inputs are loaded from files, and none is typed in by hand. Every value must be greater than zero.

| Variable | Unit | Source series | Years required | Allowed range |
| --- | --- | --- | --- | --- |
| GDP[e, t, r] | local currency, current prices | WDI `NY.GDP.MKTP.CN` | 2000 to 2024 | above 0 |
| GDP volume[e, t, r] | local currency, constant prices; the base year is set by each country | WDI `NY.GDP.MKTP.KN` | 2000 to 2024 | above 0 |
| Household consumption[e, t, r] | local currency, current prices | WDI `NE.CON.PRVT.CN` | 2000 to 2024 | above 0 |
| Household consumption volume[e, t, r] | US dollars, constant 2015 prices | WDI `NE.CON.PRVT.KD` | 2000 to 2024 | above 0 |
| GNI[e, t, r] | local currency, current prices | WDI `NY.GNP.MKTP.CN` | 2000 to 2024 | above 0 |
| GNI in dollars[e, t, r] | US dollars, current prices | WDI `NY.GNP.MKTP.CD` | 2000 to 2024 | above 0 |
| NNI in dollars[e, t, r] | US dollars, current prices | WDI `NY.ADJ.NNTY.CD` | 2000 to 2021; United Kingdom to 2018 | above 0 |
| NNI per head in dollars[e, t, r] | US dollars per person, current prices | WDI `NY.ADJ.NNTY.PC.CD` | 2000 to 2021; United Kingdom to 2018 | above 0 |
| Exchange rate[e, t, r] | local currency per US dollar, average over the year | WDI `PA.NUS.FCRF` | 2000 to 2024 | above 0 |
| Household PPP[e, t, r] | local currency per international dollar | WDI `PA.NUS.PRVT.PP` | 2000 to 2024 | above 0 |
| Population[e, t, r] | persons | WDI `SP.POP.TOTL` | 2000 to 2024 | 100,000 to 2 billion |
| Persons in work[e, t] | persons | Penn World Table (PWT) 11.0, `emp` | 2000 to 2023 | 50,000 to 1 billion |
| Hours per worker[e, t] | hours a year per person in work | PWT 11.0, `avh` | 2000 to 2023 | 1,000 to 3,000 |

For 2025, there are enough data for the euro area, the United Kingdom and India only. Greece (from 2006) and Malta (none) have fewer years of NNI. The two series from the Penn World Table have no edition index, because only one edition is used.

### Settings

A setting is changed only by agreement of the two domain experts.

| Setting | Value | What it is for |
| --- | --- | --- |
| Base year | 2021 | The year whose prices and PPPs are used for real NNI per head |
| Limit for the check against WDI | 1 log point | Above this, the data quality rating is Low |
| Rule after the last published NNI | the last published ratio of NNI to GNI is kept | Without it, there would be no figure after 2021 |

## The formulas

The formulas are in the order in which they are calculated.

### Step 1. The euro area

WDI has no series in euros for the euro area as a whole. Therefore, each input is built from the 21 members. For the other economies, this step is left out.

**1a. Values that are added up (identity).** This is done for GDP, GNI, GNI in dollars, household consumption, population and persons in work. If one member has no value, there is no value for the euro area.

```
Value[euro area, t, r]
    = SUM over m of Value[m, t, r]
```

**1b. Volumes (identity).** Volumes cannot be added up, because each member has its own base year. They are chain-linked: the growth of each member is weighted with its share of last year's value. This is done for GDP and for household consumption.

```
Volume growth factor[t, r]
    = SUM over m of ( Value[m, t−1, r] × Volume[m, t, r] / Volume[m, t−1, r] )
      / SUM over m of Value[m, t−1, r]

Volume index[2000, r]
    = 1

Volume index[t, r]
    = Volume index[t−1, r] × Volume growth factor[t, r]

Volume[euro area, t, r]
    = Value[euro area, 2021, r] × Volume index[t, r] / Volume index[2021, r]
```

**1c. NNI (estimate).** Some members have no NNI in some years. The ratio of the members that do have it is used for all 21. These members had about 98% of the euro area's GNI from 2000 to 2005, and 99.9% from 2006.

```
NNI in dollars[euro area, t, r]
    = SUM over members with NNI of NNI in dollars[m, t, r]
      / SUM over members with NNI of GNI in dollars[m, t, r]
      × GNI in dollars[euro area, t, r]

NNI per head in dollars[euro area, t, r]
    = NNI in dollars[euro area, t, r] / Population[euro area, t, r]
```

**1d. Hours, PPP and the exchange rate (identities).** Averages are calculated again from their two parts, and are not averaged across members. The exchange rate is that of the euro.

```
Hours per worker[euro area, t]
    = SUM over m of ( Persons in work[m, t] × Hours per worker[m, t] )
      / SUM over m of Persons in work[m, t]

Household PPP[euro area, t, r]
    = SUM over m of Household consumption[m, t, r]
      / SUM over m of ( Household consumption[m, t, r] / Household PPP[m, t, r] )
```

### Step 2. NNI in local currency

NNI is published only in dollars, and only up to 2021. Dividing it by GNI in dollars removes the exchange rate.

```
Last published year[e, r]
    = MAX of t for which NNI in dollars[e, t, r] is published

NNI to GNI ratio[e, t, r]
    = NNI in dollars[e, t, r] / GNI in dollars[e, t, r]
          up to the last published year (identity)
    = NNI to GNI ratio[e, Last published year, r]
          after it (estimate; the year is flagged "nowcast")

NNI[e, t, r]
    = GNI[e, t, r] × NNI to GNI ratio[e, t, r]
```

**What this means.** After the last published year, GNI is still measured, but the share taken off for depreciation and depletion is assumed not to change.

### Step 3. Prices and levels (identities)

```
GDP deflator[e, t, r]
    = GDP[e, t, r] / GDP volume[e, t, r]

Household deflator[e, t, r]
    = Household consumption[e, t, r] / Household consumption volume[e, t, r]

NNI share of GDP[e, t, r]
    = NNI[e, t, r] / GDP[e, t, r]

Real GDP per head[e, t, r]
    = GDP volume[e, t, r] / Population[e, t, r]

Unscaled real NNI per head[e, t, r]
    = NNI[e, t, r] / Household deflator[e, t, r] / Population[e, t, r]
```

For most economies, the household deflator has mixed units, because household consumption volume is in dollars. The dollars are at one fixed exchange rate. Therefore, the household deflator and unscaled real NNI per head are used only to compare two years of the same economy, where the fixed rate cancels.

### Step 4. Real NNI per head at constant 2021 PPPs (identity)

This is the level that is shown to the user, in international dollars at 2021 prices. The level in 2021 is converted with the PPP of that year. The other years are moved by the growth of unscaled real NNI per head.

```
Real NNI per head[e, 2021, r]
    = NNI[e, 2021, r] / Household PPP[e, 2021, r] / Population[e, 2021, r]

Real NNI per head[e, t, r]
    = Real NNI per head[e, 2021, r]
      × Unscaled real NNI per head[e, t, r] / Unscaled real NNI per head[e, 2021, r]
```

### Step 5. Growth, and the parts that add up to it (identities)

The change in any variable X, in log points, is:

```
Change in X[e, t, r]
    = 100 × ( ln X[e, t, r] − ln X[e, t−1, r] )
```

The total and its three parts are:

```
Growth in real NNI per head[e, t, r]
    = Change in Unscaled real NNI per head[e, t, r]

Income gap[e, t, r]
    = Change in NNI share of GDP[e, t, r]

Deflator mix[e, t, r]
    = Change in GDP deflator[e, t, r] − Change in Household deflator[e, t, r]

Growth in real GDP per head[e, t, r]
    = Change in Real GDP per head[e, t, r]
```

Where there are data on hours worked, up to 2023, the third part is split again:

```
Growth in output per hour worked[e, t, r]
    = Change in ( GDP volume[e, t, r] / ( Persons in work[e, t] × Hours per worker[e, t] ) )

Growth in hours per worker[e, t]
    = Change in Hours per worker[e, t]

Growth in workers per person[e, t, r]
    = Change in ( Persons in work[e, t] / Population[e, t, r] )
```

| Part | What a positive value means |
| --- | --- |
| Income gap | NNI grew faster than GDP. This can come from more income from abroad, or from less depreciation or depletion compared with GDP. |
| Deflator mix | The prices of what the economy produces rose faster than the prices its households pay. |
| Growth in output per hour worked | More was produced in each hour. |
| Growth in hours per worker | Each person in work worked more hours. |
| Growth in workers per person | A larger share of the population was in work. |

### Step 6. The checks

**Check 1: the three parts add up (identity).**

```
Income gap + Deflator mix + Growth in real GDP per head
    = Growth in real NNI per head
```

It is exact because unscaled real NNI per head is the product of three ratios:

```
NNI / ( Household deflator × Population )
    = ( NNI / GDP ) × ( GDP deflator / Household deflator ) × ( GDP volume / Population )
```

**Check 2: the third part's own parts add up (identity).**

```
Growth in output per hour worked + Growth in hours per worker + Growth in workers per person
    = Growth in real GDP per head
```

In the latest edition, there are 147 results for the six economies, from 2001 to 2025. The largest difference in either check is less than one million millionth of a log point, which is only rounding by the computer.

**Check 3: the result agrees with WDI's own NNI per head (not an identity).** WDI also publishes NNI per head. Here it is converted back to local currency, and its growth is compared with the model's.

```
WDI real NNI per head[e, t, r]
    = NNI per head in dollars[e, t, r] × Exchange rate[e, t, r] / Household deflator[e, t, r]

Difference from WDI[e, t, r]
    = Change in WDI real NNI per head[e, t, r] − Growth in real NNI per head[e, t, r]
```

It is close to zero if WDI converts at the official exchange rate. For five of the six economies, the largest difference is 0.04 log points. For India, it is above the limit of 1 log point in 13 years, and as large as 8.2 (in 2008). In those years, the data quality rating is Low.

### Step 7. Flags

A flag is a warning that is sent with the result.

| Flag | When | What the user should know |
| --- | --- | --- |
| nowcast | any year after the last published NNI: from 2022, and from 2019 for the United Kingdom | The ratio of NNI to GNI is the last one published. |
| break | India, 2019 | The source of the data on persons in work changes. Growth in output per hour and in workers per person move in opposite directions; their sum is not affected. |
| break | India, 2022 | GDP is on a new base from 2022, and on the old base for 2021. |

The data quality rating is then set by fixed rules from the inputs, the flags and check 3. The rules are in `nni_model/dqr.py`, and are explained in Chapter 13 of [*The Governed RAG*](https://github.com/lavanito/python-rag-textbook).

## A worked example: Japan

The table has every input needed for one result, growth in real NNI per head in 2023. A reader can repeat the calculation with a spreadsheet.

| Input | Unit | 2022 | 2023 |
| --- | --- | --- | --- |
| GDP | trillion yen | 584.9006 | 616.0330 |
| GDP volume | trillion yen | 581.4640 | 585.6551 |
| Household consumption | trillion yen | 319.0268 | 330.1797 |
| Household consumption volume | billion US dollars | 2,461.302 | 2,463.368 |
| GNI | trillion yen | 619.4974 | 651.4719 |
| Population | million persons | 125.1250 | 124.5167 |
| Persons in work | million persons | 67.6911 | 67.9327 |
| Hours per worker | hours a year | 1,652.13 | 1,653.90 |

The last published year of NNI is 2021. In that year, NNI was 3,835.811 billion dollars and GNI was 5,466.431 billion dollars, so the ratio is 0.7017. This ratio is used for both years.

| Result for 2023 | Log points |
| --- | --- |
| Income gap | −0.15 |
| Deflator mix | 1.12 |
| Growth in real GDP per head | 1.21 |
| of which: output per hour worked | 0.25 |
| of which: hours per worker | 0.11 |
| of which: workers per person | 0.84 |
| **Growth in real NNI per head** | **2.17** |

The three parts add up to 2.17 before rounding; the rounded figures add up to 2.18.

**What the user is shown** is "2.2 log points", with a data quality rating of Medium, the flag "nowcast", the source and the edition. One decimal is shown, because the number of decimals depends on the rating.

## The model as a class

The specification above is translated into Python as one class. An object of the class is one economy in one edition.

| Part of the class | Name in the code | What it is in the specification |
| --- | --- | --- |
| Class | `NNIDecomposition(snapshot, economy)` | The model for one economy e and one edition r |
| Data | `snapshot`, of the class `Snapshot` | All the inputs of one edition, found by economy, series and year. Step 1 has already been applied. |
| Method | `nni_to_gni(year)` | Step 2: the ratio, and whether it was filled |
| Method | `levels(year)` | Steps 2 and 3: the levels of one year, as an object of the class `Levels` |
| Method | `year(year)` | Steps 5 to 7: one result, as an object of the class `YearResult` |
| Method | `run(years)` | All the results of one economy |
| Function | `real_nni_per_head_ppp(snapshot, economy, year)` | Step 4: the level at constant 2021 PPPs |
| Tests | `part_gaps(result)` | Checks 1 and 2 |

Each result has these fields. The short names are used in the code only.

| Field | Short name | Can it be empty? |
| --- | --- | --- |
| Growth in real NNI per head | `total` | no |
| Income gap | `c1a` | no |
| Deflator mix | `c2` | no |
| Growth in real GDP per head | `c4` | no |
| Growth in output per hour worked | `c4a` | yes, after 2023 |
| Growth in hours per worker | `c4b` | yes, after 2023 |
| Growth in workers per person | `c4c` | yes, after 2023 |
| Difference from WDI | `chk` | yes, after the last published NNI |
| Flags | `flags` | an empty list if there is no warning |

## Sources

- World Bank, World Development Indicators, editions of 8 October 2026 and March 2024 (CC BY 4.0)
- Feenstra, R. C., Inklaar, R. and Timmer, M. P. (2015), Penn World Table 11.0, https://doi.org/10.34894/FABVLR (CC BY 4.0)
- European System of Accounts 2010, para. 10.20: chain-linking at the previous year's prices
