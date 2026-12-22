# Release notes

## 0.9.1

- **Data quality ratings:** the reason for the Low rating of hours worked in China and India now reads "PWT hours are estimated from indirect sources (TED, ILO modelled estimates), not observed directly", to match the data quality statement of 21 December 2026. No rating changes.

## 0.9.0

First release of nni-model, the model from which the figures in *The Governed RAG* come.

**In this release**

- **Model:** real NNI per head at constant 2021 PPPs for six economies, and its growth split into five parts. The formulas are in `METHOD.md`.
- **Checks:** data contracts, fingerprints of the data files, and cross-checks against the Penn World Table and Eurostat.
- **Data quality ratings:** one for each series, purpose and economy, each with a reason.
- **Data:** the files from the World Bank, the Penn World Table and Eurostat that the model reads.
- **JavaScript version:** tested to give the same results as the Python version.

**Limits**

- Net national income after the last published year is a nowcast, and is flagged.
- Hours worked end in 2023.
- The level of real GDP in 2021 agrees closely with the Penn World Table for 1 of 6 economies.

**Licences**

- Code: MIT. Data: the World Bank and the Penn World Table, CC BY 4.0; Eurostat, reuse allowed with the source acknowledged.
