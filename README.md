# US Road Accidents — Data Visualization Project

End-to-end data visualization project on the **US Accidents (2016–2023)** dataset:
cleaning and wrangling → data reduction → static and interactive visualizations → insights, ethics and narrative.

> Course: Data Visualization · Complex Engineering Problem (Labs 15–16)

## Dataset

| | |
|---|---|
| Name | US Accidents (2016 – 2023), file `US_Accidents_March23.csv` |
| Source | Kaggle — <https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents> |
| Authors | Moosavi et al., *"A Countrywide Traffic Accident Dataset"* (2019), arXiv:1906.05409 |
| Size | ~7.7 M records × 46 columns (~3 GB CSV) |
| Licence | CC BY-NC-SA 4.0 (non-commercial, academic use) |

The raw file is **not committed** (too large for GitHub). See [Reproduce](#reproduce) to download it.

### Requirement coverage

| Project requirement | Columns used |
|---|---|
| Quantitative | `Severity`, `Distance(mi)`, `Temperature(F)`, `Humidity(%)`, `Visibility(mi)`, `Wind_Speed(mph)`, `Precipitation(in)` |
| Categorical | `State`, `City`, `Weather_Condition`, `Wind_Direction`, `Sunrise_Sunset`, road-feature flags |
| Temporal | `Start_Time`, `End_Time`, `Weather_Timestamp` |
| Spatial | `Start_Lat`, `Start_Lng` |

## Repository structure

```
├── data/
│   ├── raw/            # original Kaggle CSV (git-ignored)
│   ├── interim/        # intermediate files, e.g. full parquet (git-ignored)
│   └── processed/      # cleaned + reduced datasets used for plotting
├── notebooks/          # numbered notebooks; run them in order
├── src/                # reusable helper functions imported by notebooks
├── reports/
│   ├── figures/        # exported charts for the report and slides
│   ├── interactive/    # standalone Plotly HTML charts; open index.html in a browser
│   └── cleaning_log.md # before/after record of every transformation
├── requirements.txt
└── README.md
```

## Notebook pipeline

| # | Notebook | Rubric area |
|---|---|---|
| 01 | `01_load_and_profile.ipynb` — load, data types, nulls, cardinality, first look | Data preparation |
| 02 | `02_cleaning_wrangling.ipynb` — missing values, redundant attributes, outliers, category standardisation | Data preparation & wrangling (20%) |
| 03 | `03_data_reduction.ipynb` — stratified sampling, temporal aggregation, PCA on weather variables | Data reduction (15%) |
| 04 | `04_eda_static.ipynb` — distributions, time series, multivariate (matplotlib / seaborn) | Visualization variety, insights |
| 05 | `05_interactive_plotly.ipynb` — 8 Plotly charts: range slider, metric dropdown, animated map, zoomable grid map, toggle heatmap, sunburst drill-down, bubble scatter, 3-D PCA | Interactive visualizations |
| 06 | `06_insights_ethics.ipynb` — key findings, misleading-chart checks, accessibility | Insights, ethics & design |

## Reproduce

```bash
# 1. environment
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 2. data — download from Kaggle into data/raw/
#    Option A: browser — download the zip from the Kaggle page above and extract it into data/raw/
#    Option B: Kaggle CLI (needs your own API token in ~/.kaggle/kaggle.json)
kaggle datasets download -d sobhanmoosavi/us-accidents -p data/raw --unzip

# 3. run notebooks/01 … 06 in order
jupyter lab
```

## Team

| Member | Responsibilities |
|---|---|
| _name_ | |
| _name_ | |
| _name_ | |

## Citation

Moosavi, S., Samavatian, M. H., Parthasarathy, S., & Ramnath, R. (2019). *A Countrywide Traffic Accident Dataset.* arXiv:1906.05409.
