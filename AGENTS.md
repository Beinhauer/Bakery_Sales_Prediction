# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Romina: tbd
Mercy: tbd
Phelgon: tbd
Britta: tbd

[Names and who is responsible for what, e.g. data preparation, baseline model, neural network, presentation.]

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - Public holidays: Python package [`holidays`](https://pypi.org/project/holidays/) (`holidays.Germany(subdiv="SH")`) → public holiday inputs.
  - School holidays Schleswig-Holstein 2013–2019: hand-made CSV from the official dates (still to be built) → school holiday input.
- Kaggle competition (side output): https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2025-26 (link from the course notes)
  - Product groups: 1 Bread, 2 Rolls, 3 Croissants, 4 Confectionery, 5 Cakes, 6 Seasonal bread.
  - Test period: 01.08.2018 – 31.07.2019 ("the 12 months after the last date in the training data"); predict one value per `id` in `test.csv`.
  - Metric: MAPE = 100% / n · Σ |(y − ŷ) / y| over **all** test rows together (one score, lower is better). Our own success rule stays per product group (canvas block 4).
  - Submission: CSV with header `id,umsatz` (lower-case), exactly one prediction per `id` of the test file. Kaggle `id` = `YYMMDD` + group (e.g. `1808011` = 01.08.2018, bread), the same format as our sales file (checked in Kaggle's `test.csv`, 2026-12-02); no conversion needed. Kaggle's `test.csv` is kept outside the repository, in the folder that contains `Bakery_Sales_Prediction`.
  - Rules: max. 5 submissions per day; max. team size 5; data only for the course project.
  - The Kaggle page text differs from the files in small details: Kiel Week "10 days, 2013–2019" (Kaggle's own `kiwo.csv` and ours: 9 days, 2012–2019); "Temperature" (column `Temperatur`); sales "to July 30" (file: 31.07.2018). The data files decide.

## Conventions

- Environment: managed with **uv**. Install with `uv sync`; add packages only with `uv add <package>` (never `pip install`), and commit `pyproject.toml` and `uv.lock`.
- Work in Jupyter notebooks in the folder of the respective project step (`0_DataPreparation`, `1_DatasetCharacteristics`, `2_BaselineModel`, `3_Model`). Notebooks must run from top to bottom without errors.
- Every notebook starts with a short markdown cell explaining its purpose; important steps are explained in plain language.
- Weekdays are ordered Monday to Sunday, never alphabetically.
- [Further team conventions, e.g. naming of files and variables]

## Agentic data science

- Canvas: `CANVAS.md` (read before any analysis work; update when something is decided)
- Glossary: `GLOSSARY.md`; decisions: `DECISIONS.md`
- Checks: `checks/`, run with `uv run pytest checks`; experiment log: `experiments/LOG.md`
- Tracker: local files under `issues/` (labels `analysis-plan`, `experiment`, `ready-for-agent`; see `issues/README.md`)
- Data: loaded from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/` (main file `umsatzdaten_gekuerzt.csv`). Raw data is read-only.

## How the agent should work

- Explain what you do in plain language and name the concept behind it. Many team members are not programmers.
- State your plan before you change code, and point out what we should check in the results.
- Never invent results: run the code and report what it actually returns.
- Questions about the decision, the audiences, what counts as success, what is known in advance, how to split the data and which checks to run are the team’s to decide. If the canvas or the decision log does not settle them yet, ask; do not decide them yourself.
- Only work inside this repository. Ask before deleting files, installing software outside the project environment or pushing to GitHub.
- Never write passwords, API keys or personal data into files.
