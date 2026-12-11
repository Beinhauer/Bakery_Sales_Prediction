# Sales Forecasting for a Bakery Branch

## Description

This project focuses on sales forecasting for a bakery branch, utilizing historical sales data spanning from July 1, 2013, to July 31, 2018, to inform inventory and staffing decisions. We aim to predict future sales for six specific product categories: Bread, Rolls, Croissants, Confectionery, Cakes, and Seasonal Bread. Our methodology integrates statistical and machine learning techniques, beginning with a baseline linear regression model to identify fundamental trends, and progressing to a sophisticated neural network designed to discern more nuanced patterns and enhance forecast precision. The initiative encompasses data preparation, crafting bar charts with confidence intervals for visualization, and fine-tuning models to assess their performance on test data from August 1, 2018, to July 31, 2019, using the Mean Absolute Percentage Error (MAPE) metric for each product category.

### Task Type

Regression

### Results Summary

-   **Best Model:** Card 3: linear regression (weekday × product group + month × product group) + holidays × product group ([notebook](3_Model/phelgon-holidays.ipynb))
-   **Evaluation Metric:** MAPE on the validation year 01.08.2017 – 31.07.2018: **21.10%** over all rows
-   **Result by Category** (Identifier):
    -   **Bread** (1): 18.36%
    -   **Rolls** (2): 17.81%
    -   **Croissant** (3): 20.55%
    -   **Confectionery** (4): 24.74%
    -   **Cake** (5): 19.22%
    -   **Seasonal Bread** (6): 51.87%

## For the operations manager

-   On the day before a public holiday closure, sales are higher than on a normal day for bread, rolls, croissants and cakes; confectionery barely changes and seasonal bread sells less.
-   On average days, the forecast is 1 %pt better than the initial forecast and 8 %pt better around holidays.
-   Predicted sales on Christmas Eve to New Year's Eve are off by about 30% and stay uncertain.

Validation MAPE (average percentage error, lower is better) on the validation year 01.08.2017 – 31.07.2018:

| | Card 1: initial forecast (average per group × weekday × month) | Linear model (card 2 without trend) | Card 3: linear model + holidays × group (forecast to use) |
|---|---|---|---|
| **All rows** | 21.96% | 22.02% | **21.10%** |
| Bread | 19.93% | 19.80% | 18.36% |
| Rolls | 18.74% | 19.11% | 17.81% |
| Croissants | 21.01% | 21.48% | 20.55% |
| Confectionery | 25.45% | 24.91% | 24.74% |
| Cakes | 19.58% | 19.61% | 19.22% |
| Seasonal bread | 54.31% | 55.10% | 51.87% |
| Days around public holidays (64 rows) | 32.27% | 33.68% | 23.93% |
| Christmas Eve to New Year's Eve (32 rows) | 35.79% | 33.40% | 30.34% |

One validation year only; the small segments (holidays, Christmas week) are hints. Details: [`experiments/LOG.md`](experiments/LOG.md), decisions: [`DECISIONS.md`](DECISIONS.md).

## Documentation

1.  [**Data Import and Preparation**](0_DataPreparation/)
2.  [**Dataset Characteristics (Barcharts)**](1_DatasetCharacteristics/)
3.  [**Baseline Model**](2_BaselineModel/)
4.  [**Model Definition and Evaluation**](3_Model/)
5.  [**Presentation**](4_Presentation/README.md)

## Data

The sales, weather and Kiel Week data are documented in the [course resources repository](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load them directly from there, e.g.:

```python
import pandas as pd

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
```

[List here any additional data sources you use and the variables you created from them.]

## Setup

This repository uses [uv](https://docs.astral.sh/uv/). To reproduce the results, clone the repository and run `uv sync`; then select the Python interpreter from `.venv` as kernel for the notebooks. Add packages with `uv add <package>` so that `pyproject.toml` and `uv.lock` stay up to date for the whole team.

### Agent skills

The project uses the [agentic data science skills](https://github.com/steffen74/agentic-data-science) (`/setup-ds-project`, `/grill-question`, `/explore-data`, …).

- **Claude Code (CLI or VS Code extension):** nothing to install. When you open this folder for the first time, Claude Code asks whether you trust it: answer **yes**. The repository’s `.claude/settings.json` then loads the skills as a plugin and keeps them up to date with each new release. If the skills do not show up, check that VS Code is not in Restricted Mode and restart Claude Code.
- **GitHub Copilot, Codex, Cursor or another agent:** install the skills into this repository once with `npx skills@latest add steffen74/agentic-data-science` (needs [Node.js](https://nodejs.org/) 22.20 or newer) and commit them, so the whole team has them. If the installer asks which agents to install for, leave out Claude Code: it already gets the skills from the plugin. This makes a copy: run the command again when a new version is announced in the course room.


## Cover Image

[Replace `CoverImage/cover_image.png` with an image that represents your project.]

![Cover image](CoverImage/cover_image.png)
