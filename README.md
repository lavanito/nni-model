# nni-model

The model from which the figures in [*The Governed RAG*](https://github.com/lavanito/python-rag-textbook) come. It works out real NNI per head at constant 2021 PPPs for six economies and splits each year's growth into parts that add up exactly.

Economies: United States, euro area (21 members, built here), United Kingdom, China, India, Japan.

## Install

```
pip install "nni-model @ git+https://github.com/lavanito/nni-model@COMMIT"
```

Replace COMMIT with a commit id so results can be reproduced. The data files are installed with the code.

## What it computes

Growth in real NNI per head, in log points, splits into:

| Part | What it shows |
|---|---|
| C1a Income gap | Depreciation, resource depletion, net income from abroad |
| C2 Deflator mix | Whether output prices rise faster than household prices |
| C4 Real GDP per head | To 2023, also split into C4a output per hour worked, C4b hours per worker and C4c workers per person |

The parts add up to the total exactly. The check term (CHK) compares the total with WDI's published adjusted NNI per head; it is zero where WDI converts at the official exchange rate.

The formulas, line by line, are in [`METHOD.md`](METHOD.md).

## Flags

- **Nowcast** (replaced "estimated" and "backfilled", 22 Nov 2026): WDI's adjusted NNI ends in 2021 (United Kingdom: 2018). After that, NNI = GNI × the last published NNI/GNI. Recent years are needed, so the gap is filled and every filled year says so.
- **Break:** India's 2021 to 2022 change mixes the old and new GDP bases.

## Files

| Path | What it holds |
|---|---|
| `nni_model/data.py` | Loads WDI snapshots; builds the euro area from its members |
| `nni_model/decomposition.py` | The decomposition class |
| `nni_model/contracts.py` | Data contracts (S3 Layer B): C-complete, C-valid, C-integrity (uniqueness, referential integrity, cardinality); a failing series is blocked. Also the S3 units test |
| `nni_model/fingerprints.py` | SHA-256 fingerprint of each raw data file, stored in `nni_model/data/FINGERPRINTS.csv` (first written 23 Nov 2026 from the files then in the repository); a test fails if any file changes. After a deliberate new download: `python -m nni_model.fingerprints --write` |
| `nni_model/dqr.py` | DQR: S3 ratings as data, input flags, weakest link, CHK cap, digits by band (rates one more decimal, counts whole), proxy cap at Low; each reason names its criterion and CDDQ underlying concept |
| `nni_model/measures.py` | Real NNI per head in constant 2021 international dollars; household PPP, built from members for the euro area (from the textbook's Chapter 13) |
| `nni_model/crosschecks.py` | Cross-checks against PWT and Eurostat, reported on the page; tests fail if a gap turns severe |
| `nni_model/export.py` | Writes `build/model_input.json` for the page: data, breaks, DQR tables |
| `js/nni.js` | JavaScript port of the decomposition and DQR; a test checks it matches Python |
| `tests/` | Exact sums, check term, flags, euro area build, contracts (pass and block), DQR worked examples |
| `nni_model/data/wdi/` | WDI snapshots (see its README) |
| `nni_model/data/pwt/` | PWT 11.0 hours, employment and real output (see its README) |
| `nni_model/data/eurostat/` | Eurostat hours and persons employed, 21 euro area members (cross-check only) |

## Run

```
python -m pytest --doctest-modules nni_model tests
```

Python 3.10 or later; pytest is the only package needed. The JavaScript test needs Node.js 18 or later; it is skipped without it. GitHub runs all tests on every push.

To write the page's input file: `python -m nni_model.export`.

## Licence

Code: MIT, Lavan Mahadeva Limited. Data: World Bank, World Development Indicators, CC BY 4.0; Penn World Table 11.0, CC BY 4.0; Eurostat, reuse allowed with the source acknowledged. Each data folder's README gives the full terms.

## How to cite

Use "Cite this repository" on GitHub, or `CITATION.cff`. The DOI of version 0.9.0 is https://doi.org/10.5281/zenodo.25325176.

## Glossary

- **Adjusted NNI:** gross national income minus consumption of fixed capital and natural resource depletion (WDI's definition).
- **Chain-linked volume:** a total built by linking each year's growth at the previous year's prices.
- **Fingerprint (SHA-256):** a 64-character code calculated from every byte of a file; change one byte and the code changes.
- **Log point:** the change in the natural log of a value, times 100; log points add exactly.
- **PPP (purchasing power parity):** a conversion rate that equalises what money buys across economies.
- **Vintage:** one dated release of the data.

## Links

- [World Bank API](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392)
- [WDI archives](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html)
- [Textbook repository](https://github.com/lavanito/python-rag-textbook)
