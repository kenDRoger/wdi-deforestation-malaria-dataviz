# Forest Loss and Malaria: Mapping Zoonotic Vulnerability Across Regions

Course project for **CS ELEC 3C – Data Analysis and Visualization** (1st Term, AY 2026–2027), 4CSE Group 5.

SDG 3 (Good Health and Well-being) · SDG 15 (Life on Land)

**Research question.** How does the loss of forest land cover correlate with malaria incidence across
countries and regions from 2000 to 2023, and to what extent does rural population density amplify
malaria incidence in high-deforestation zones?

**Framing.** Global scope (as approved in the proposal), Sub-Saharan-Africa-centered analysis: SSA
is where this dataset can actually see the relationship — 45 of 48 entities report malaria with
6.2% of country-years missing, against 51.5% missing globally.

## Repository layout

```
.
├── data/
│   ├── raw/            World Bank WDI payloads, downloaded as-is (5 .xls files)
│   └── processed/      FInal_output.csv — the analysis table the workbook connects to
├── tableau/
│   ├── Course-Project.twb        Tableau Desktop workbook: worksheets, calculations, dashboards
│   └── prep/
│       ├── flow2.tfl             Tableau Prep flow (reshape, join, derive, filter)
│       ├── build_final_output.py Builds FInal_output.csv from data/raw
│       └── verify_numbers.py     Recomputes the report's figures from data/raw (73 checks)
├── deliverables/
│   ├── report.md                                  Full paper, sections I–VII, ACM structure
│   ├── figures/                                   6 charts embedded in report.md
│   │   └── make_figures.ipynb                     Regenerates all 6 charts from the CSV
│   ├── Course-Project_4CSE_Group5-1.pdf           Earlier PDF (Sections I–V only)
│   └── Data Visualization Project Proposal Group 5.pptx   Approved proposal
```

The visualization work is in `tableau/Course-Project.twb` (workbook: sheets, calculated fields,
dashboards) and `tableau/prep/flow2.tfl` (data preparation flow). Those files are the deliverables;
the Python scripts under `tableau/prep/` reproduce their data pipeline outside Tableau.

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
2. Open `tableau/prep/flow2.tfl` in Tableau Prep Builder, repoint the five inputs at `data/raw/`,
   and run the flow to write `FInal_output.csv` into `data/processed/`. The flow keeps years
   1999–2023 because the 2000 forest-loss value needs the 1999 forest area; the display window
   starts at 2000 inside the workbook.
3. Open `tableau/Course-Project.twb` and repoint the `FInal_output` text connection at
   `data/processed/FInal_output.csv`.
4. Without Tableau, the same file comes from the repo:

   ```
   pip install --user xlrd        # once; pandas, numpy, scipy are assumed
   python3 tableau/prep/build_final_output.py
   ```

   It writes the identical 6,600-row, 17-column table the workbook's text connection expects.

**Not in the repo:** the Tableau Public dashboard link. Region and income group come from the
`Metadata - Countries` sheet inside each raw workbook, so no extra download is needed.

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

## Contributors

Fajardo · Mamangun · Pimentel — 4CSE, College of Information and Computing Sciences.
