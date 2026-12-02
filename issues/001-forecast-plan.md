# 001 Analysis plan: expected sales per product group and day

Labels: analysis-plan

Checkpoints confirmed by Britta on 2026-11-30; updated 2026-12-02 (temperature feature, check H, confirmed by Britta). Sources: canvas, decision log, glossary.

## Decision and questions

The operations manager decides how much of each product group to bake at the Kiel branch, in a **weekly plan** (Sunday evening, for the coming 1–7 days) and a **daily adjustment** (the evening before). We forecast **expected sales** in turnover and in pieces per product group and day, with a range. We also measure how much the daily adjustment improves on the weekly plan.

## Hypotheses

1. **Kiel Week (M):** average daily sales are higher during Kiel Week than on comparable days outside it. *Analysis:* compare Kiel Week days with comparable days, per product group. *Expected direction:* higher. *Decision rule:* open (see Open questions). *Limit:* only 5 Kiel Weeks.
2. **Public holidays (P):** public holidays (except Kiel Week) influence daily sales. *Analysis:* compare sales around public holidays with comparable days, per product group. *Expected direction:* not stated (the hypothesis says "influence"). *Decision rule:* open.
3. **School holidays (R):** sales are lower during school holidays. **On hold:** no school holiday data is included for now (Britta, 2026-11-30).
4. **Sun and cake (B):** on sunny days (cloud cover ≤ 2 octas) cake sales (group 5) are higher. *Analysis:* one-sided Mann-Whitney U test, overall and within each meteorological season, judged also against the Bonferroni threshold 0.0125. *Expected direction:* higher. *Decision rule:* open.

## Target and unit

- **Target:** turnover (`Umsatz`) per product group and day; pieces = turnover ÷ average price per group (once prices exist).
- **Unit (row):** one product group on one day on which it is on offer. No-sale days and days a group is not on offer are left out, not set to 0.
- **Moment:** weekly plan, Sunday evening after closing (horizon 1–7 days); daily adjustment, the evening before after closing (horizon 1 day).

## Data and known in advance

- **Sources:** sales, observed weather and Kiel Week from the course data; public holidays from the `holidays` package (Schleswig-Holstein).
- **Data decisions** (decision log, 2026-11-18): left join of weather and Kiel Week onto sales by date (missing Kiel Week = 0); missing rows mean "not on offer"; New Year's Eve kept as an input, 2014-05-05 removed; all years plus a trend or year input (validation decides about training from Aug 2015 only); `Wettercode` → precipitation yes/no (missing = no); 3 weather days and 10 cloud-cover days filled from neighbouring days.
- **Features decided so far:** weekday × product group as one combined category (42 values), one-hot encoded, weekdays Monday–Sunday (decision log, 2026-11-30). Holiday category (normal / day_before_closed / holiday_open / day_after), one-hot, plus an interaction with the product group (decision log, 2026-12-01, confirmed by the team 2026-12-02). Temperature × product group for croissants and confectionery, in two versions: a straight line (the day's temperature on that group's rows, 0 elsewhere) and 4 temperature bands (cold < 8 °C, mild, warm, hot ≥ 22 °C), one-hot per group with reference band cold; validation decides which version is used, or neither (decision log, 2026-12-01, confirmed by the team 2026-12-02). Much of the temperature effect is a season effect, so the model also needs a season input.
- **Leakage boundary (canvas block 6):** weekly plan: all sales up to and including the planning Sunday, the calendar (weekday, public holidays, Kiel Week dates) and observed weather for the planned days. Daily adjustment: the same plus that day's sales and the weather for tomorrow. Nothing from the day being forecast (e.g. other groups' sales that day).
- **Known risk:** observed weather stands in for a forecast, so weekly-plan results look better than in real use. Results are reported with and without weather.

## Split and evaluation

- **By time** (confirmed, decision log 2026-12-01): training Jul 2013 – Jul 2017; validation 01.08.2017 – 31.07.2018 (one Aug–Jul year); test = Kaggle year Aug 2018 – Jul 2019.
- All tuning and model choices use the validation year only.
- The test year is used **once**, at the end. No decision is taken after looking at its results.

## Baseline and success

- **Baseline:** average turnover per product group × weekday × month from the training years, without lags; works for any horizon (team decision 2026-12-02, replaces "same weekday last week").
- **Metrics:** MAPE per product group (main, course and Kaggle); MAE in pieces per product group for the manager.
- **Good enough:** beats the baseline in **every** product group, not just on average.
- **Segments reported separately:** Saturdays and Sundays, days around public holidays, Kiel Week, Christmas, the seasonal-bread season (with the 5-case limit stated).

## Checkpoints

All confirmed by Britta on 2026-11-30; H added and confirmed 2026-12-02. Numbers 1–11 are canvas block 8; A–H are new. Check 8 covers every feature, including temperature.

| Checkpoint | # | Check | Source of truth |
|---|---|---|---|
| Load | 1 | One row per (date, group); `id` unique and = `YYMMDD` + group | Key definition |
| Load | 2 | Groups only 1–6; `Umsatz` > 0; no missing values | Domain bounds |
| Load | 3 | Dates 2013-07-01 – 2018-07-31; exactly 1,819 sales days | Calendar, data fact sheet |
| Load | 4 | Seasonal bread (6) only Oct–Jan | Glossary |
| Merge | 5 | 9,334 rows after the join; 9,329 after removing 2014-05-05; `KielerWoche` only 0/1, 223 Kiel Week rows | Raw row count, data decision, Kiel Week file |
| Merge | 6 | No missing temperature, cloud cover or wind on any sales day after filling | Data decision |
| Features | 8 | Changing sales after the planning time (weekly: last Sunday; daily: the day before) changes no input | Leakage boundary |
| Features | A | Weekday × product group: exactly 42 fixed categories, weekdays Monday–Sunday, exactly one `1` per row before dropping the reference, every combination present in training | Decision 2026-11-30 |
| Features | G | Holiday feature: 4 fixed categories, exactly one `1` per row, hand-checked dates, 24 fixed interaction columns | Decision 2026-12-01, official holiday calendar |
| Features | H | Temperature × product group: each straight-line column equals the temperature on its own group's rows and 0 elsewhere; 4 bands in fixed order cold < mild < warm < hot, boundary values checked by hand (a boundary value belongs to the warmer band); exactly one `1` in a croissant or confectionery row's own band columns, all 0 on other groups; stops with an error on unfilled temperature | Decision 2026-12-01 (temperature), values worked out by hand |
| Features | B | Precipitation yes/no only 0/1; missing `Wettercode` → 0 | Data decision |
| Split | 7 | No overlap: training < validation < test | Split decision |
| Predictions | C | Kaggle predictions: `id`s equal the Kaggle template (same set, no duplicates), no missing values, all > 0 | Kaggle template |
| Predictions | D | Validation predictions for every (date, group) row of the validation year, no extra rows | Cleaned validation data |
| Metrics | 9 | Baseline computed for every group, MAPE reported | Baseline definition |
| Metrics | E | Baseline MAPE per group on validation equals the value first recorded in the experiment log | Known result |
| Metrics | F | Metrics computed on validation data only until the single final test run | Split decision |
| Output | 10 | Weekdays ordered Monday–Sunday in all tables and charts | Team convention |
| Output | 11 | Pieces × price = turnover (once prices exist) | Bakery prices |

## Out of scope

- School holidays (on hold). (The "day before a public holiday" input, out of scope on 2026-11-30, is now in scope as `day_before_closed`, confirmed by the team 2026-12-02.)
- Temperature inputs for product groups other than croissants and confectionery (rolls also react strongly, correlation +0.56; possible later).
- A recommended baking amount including a safety margin (needs the costs of leftovers and selling out).
- Real archived weather forecasts (none exist for 2013–2019).
- Staffing decisions (parked).
- Promotions and price changes (not in the data); true demand on sell-out days.

## Open questions

- ~~**Decision rules for hypotheses 1, 2 and 4**~~ Resolved 2026-12-02: rule R in the experiment cards (`DECISIONS.md` 2026-12-02).
- **Compute budget for the neural network** (experiment card 13). Resolves: the team, before tuning starts.
- **Direction of hypothesis 2** (higher or lower around public holidays?). Resolves: Phelgon / the team.
- **Today's baking practice** (defines the real baseline). Resolves: the team asks the operations manager.
- **Average price per product group** (needed for pieces). Resolves: the team asks the bakery.
- **Which error costs more** (too little vs. too much). Resolves: the team asks the operations manager.
- **What happened on 2014-05-05?** Resolves: the team asks the manager.
- **Start of the seasonal-bread season** each year (known-in-advance input). Resolves: the team asks the manager.
- **Team members and responsibilities** still to be filled in.
