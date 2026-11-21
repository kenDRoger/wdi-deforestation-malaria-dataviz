# Forest Loss and Malaria: Mapping Zoonotic Vulnerability Across Regions

Course project for **CS ELEC 3C – Data Analysis and Visualization** (1st Term, AY 2026–2027), 4CSE Group 5.

SDG 3 (Good Health and Well-being) · SDG 15 (Life on Land)

**Research question.** How does the loss of forest land cover correlate with malaria incidence across
countries and regions from 2000 to 2023, and to what extent does rural population density amplify
malaria incidence in high-deforestation zones?

**Framing.** Global scope (as approved in the proposal), Sub-Saharan-Africa-centered analysis: SSA
is where this dataset can actually see the relationship — 45 of 48 entities report malaria with
6.2% of country-years missing, against 51.5% missing globally. Verified figures for both scales

## Repository layout

```
.
├── data/
│   ├── raw/            World Bank WDI payloads, downloaded as-is (5 .xls files)
│   └── processed/      FInal_output.csv — Tableau Prep output consumed by the workbook
├── tableau/
│   ├── Course-Project.twb   Tableau Desktop workbook (worksheets + 2 dashboards)
│   └── prep/
│       ├── flow2.tfl              Tableau Prep flow (reshape, join, derive, filter)
│       └── verify_numbers.py      Recomputes the report's figures from data/raw (70 checks)
├── deliverables/
│   ├── report.md                                  Full paper, sections I–VII, ACM structure
│   ├── figures/                                   6 charts embedded in report.md
│   ├── Course-Project_4CSE_Group5-1.pdf           Earlier PDF (Sections I–V only)
│   └── Data Visualization Project Proposal Group 5.pptx   Approved proposal
```

## Data

Five World Bank WDI indicators, downloaded from <https://data.worldbank.org/indicator> (country
payload, all years):

| Indicator | Code | File in `data/raw/` |
| --- | --- | --- |
| Forest area (% of land area) | `AG.LND.FRST.ZS` | `API_AG.LND.FRST.ZS_DS2_en_excel_v2_34874.xls` |
| Land area (sq. km) | `AG.LND.TOTL.K2` | `API_AG.LND.TOTL.K2_DS2_en_excel_v2_36115.xls` |
| Malaria incidence (per 1,000 at risk) | `SH.MLR.INCD.P3` | `API_SH.MLR.INCD.P3_DS2_en_excel_v2_37518.xls` |
| Population, total | `SP.POP.TOTL` | `API_SP.POP.TOTL_DS2_en_excel_v2_290931.xls` |
| Rural population (% of total) | `SP.RUR.TOTL.ZS` | `API_SP.RUR.TOTL.ZS_DS2_en_excel_v2_36872.xls` |

Study subset: 217 countries and economies, 2000–2023, one row per country-year, 5,208 rows.
The 47 World Bank aggregate entities are retained but flagged with `IsAggregate` so they can be
excluded from any total.

## Quick start

1. Download the five indicators above into `data/raw/` (same filenames).
2. Build the analysis dataset without leaving the repo:

   ```
   pip install --user xlrd        # once; pandas, numpy, scipy are assumed
   python3 tableau/prep/build_final_output.py
   ```

   It writes `data/processed/FInal_output.csv` (6,600 rows, years 1999–2023, 264 entities with
   aggregates flagged) in the exact 17-column schema the workbook's text connection expects.
3. Open `tableau/Course-Project.twb` and repoint the `FInal_output` text connection at
   `data/processed/FInal_output.csv`.

**Not in the repo:** the Tableau Public dashboard link, and the metadata join table (the builder
script reads region and income group straight from the `Metadata - Countries` sheet inside the raw
workbooks, so no extra download is needed).

## Reproducing the report's numbers

```
pip install --user xlrd          # once; pandas, numpy, scipy are assumed
python3 tableau/prep/verify_numbers.py
```

It rebuilds the 217-country, 2000–2023 panel straight from `data/raw` and checks every statistic the
report quotes: coverage, missingness, the five distributions, all six correlations, and the period and
Sub-Saharan-Africa trends. Exit code 0 means the dataset matches the report.

## Tools

Tableau Prep Builder (data preparation) · Tableau Desktop (calculated fields, visualizations) ·
Tableau Public (published dashboard). SAS Viya is permitted by the brief but not used.

## Known gaps

- The workbook has no time-series, region-comparison, or map worksheet yet; the report's trend and
  regional claims are not yet backed by a dashboard view.

## Contributors

Fajardo · Mamangun · Pimentel — 4CSE, College of Information and Computing Sciences.
