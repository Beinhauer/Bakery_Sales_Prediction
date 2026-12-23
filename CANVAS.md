# Agentic Data Science Canvas

**Project:** 13_RBMP
**Team:** <!-- names: still to be filled in by the team -->
**Version:** 2026-11-18 (blocks 1–4 and 6 confirmed by the team)

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
<!-- Who decides what, when and how often? What happens today without this analysis? -->
The bakery's **operations manager** decides **how much of each product group (1–6) to bake** at the one branch in Kiel. Two steps:
- **Weekly plan:** every Sunday evening, after closing, for each day of the coming week (1–7 days ahead).
- **Daily adjustment:** the evening before each day, after closing, the plan for tomorrow may be changed based on today's sales and the weather.

Our answer: **expected turnover per product group and day, with a range**, plus the **same in pieces** (turnover ÷ average price per group, prices from the bakery). The safety margin is the manager's choice. A recommended baking amount that already includes a margin is optional, if the bakery provides the cost of leftovers and of selling out.
Today's practice (the baseline to beat) is unknown → Open questions.

### 2. Questions 👤
<!-- The analysis questions that would change the decision. For each: what the data can answer, and what it cannot. -->
1. **Weekly plan:** What turnover will each product group have on each day of the coming week (1–7 days ahead)? *Can answer:* weekday, season, holiday, Kiel Week and weather patterns. *Cannot answer:* promotions or price changes (not in the data); true demand on sell-out days; Christmas, Kiel Week and the seasonal-bread season rest on **only 5 cases each**.
2. **Daily adjustment:** How much better does tomorrow's forecast get with today's sales and tomorrow's weather forecast? This tells us whether the adjustment is worth the effort. *Cannot answer:* the effect of *real* forecasts, because archived forecasts only exist from about 2021 (we test with observed weather instead, see block 6).
3. **Pieces:** How many pieces per product group is that? Needs average prices from the bakery (Open questions).

Hypotheses:
1. Average daily bakery sales are higher during Kiel Week than during comparable days outside the festival periode. (M)
2. Public holidays (except for Kiel week) influence daily sales. (P)
3. Sales are lower during school holidays. (R) — **on hold:** no school holiday data included for now (Britta, 2026-11-30).
4. On sunny days cake sales are higher. (B)

### 3. Audiences 👤
<!-- Who receives which result, in which form? At least: the decision-maker and the technical reader. -->
- **Operations manager** (decision-maker): one-page table per day × product group with turnover, pieces and range, plus one plain sentence per special day (e.g. "Kiel Week: Rolls about +30%").
- **Technical readers** (course instructors, team): notebooks plus README with the metrics per product group and the comparison against the baseline.
- **Kaggle competition** (side output): turnover forecast for 01.08.2018–31.07.2019 in the required `id` format.

### 4. Success 👤
<!-- Metric(s), the baseline to beat, what is good enough to act on. Which errors are worse than others? -->
- **Main metric:** MAPE per product group (course and Kaggle). **For the manager:** MAE in pieces per product group.
- **Baseline:** average turnover per product group × weekday × month from the training years, without lags (works for any horizon, including the Kaggle year; team decision 2026-12-02, replaces "same weekday last week"). Validation MAPE 22.0% overall, 18.7–25.5% per group, seasonal bread 54.3% (`experiments/LOG.md`).
- **Good enough:** beats the baseline in **every** product group, not just on average. A % threshold follows once today's practice is known.
- **Which error is worse** (too little vs. too much): unknown; treated as equal for now. Open question for the manager.
- **Segments reported separately:** Saturdays and Sundays, days around public holidays, Kiel Week, Christmas, the seasonal-bread season (with the 5-case limit stated).
- Analysis plan: [`issues/001-forecast-plan.md`](issues/001-forecast-plan.md).

---

## Data and method

### 5. Data 🤖
<!-- Sources, unit of observation, period covered, keys, known gaps. Link the data fact sheet. -->
Details: [`docs/data-fact-sheet.md`](docs/data-fact-sheet.md).
- **Sales** (meteolytix, via the course): one row per day × product group, only on days with sales; 2013-07-01 – 2018-07-31; 9,334 rows; key (`Datum`, `Warengruppe`) unique; no missing values. 38 days with no sales (mostly holidays); confectionery has no row on 53 days (2013–2016 only); seasonal bread only Oct–Jan (292 rows). The 2014-05-05 value is probably 3 days booked together. Level about 10–15% lower from Aug 2015.
- **Weather**: one row per day, 2012-01-01 – 2019-08-01; 3 sales days have no row; cloud cover missing 30.10.–08.11.2017; `Wettercode` missing on 25% of days, **not at random** (clearer, warmer days, and less often in later years). Observed values only.
- **Kiel Week**: 9 days per year; **only 5 Kiel Weeks (2014–2018) fall inside the sales period**.
- **Missing for our questions:** prices (for pieces), public and school holidays (external source needed), weather forecasts.

### 6. Known in advance 👤
<!-- What information is available at the moment the result is needed? Everything else is leakage. -->
- **Weekly plan (Sunday evening, after closing):** all sales up to and including that Sunday; the calendar (weekday, public and school holidays, Kiel Week dates); weather: **observed weather** for the planned days (team decision, see risk).
- **Daily adjustment (evening before, after closing):** the same, plus that day's sales and the weather forecast for tomorrow. Live use: a forecast from a weather website or API. Training and testing: observed weather as a stand-in, because no archived forecasts exist for 2013–2019.
- **Feature: weekday × product group** (both known in advance from the calendar and the product list): one combined category with 42 values (e.g. `3_Sun` = croissants on Sunday), one-hot encoded; weekdays Monday–Sunday. See `DECISIONS.md` (2026-11-30).
- **Feature: holiday category × product group** (known in advance from the calendar and a fixed list of closed holidays): 4 categories normal / day_before_closed / holiday_open / day_after, one-hot, plus 24 interaction columns. See `DECISIONS.md` (2026-12-01, confirmed by the team 2026-12-02).
- **Feature: temperature × product group** for croissants (3) and confectionery (4) (known in advance: observed weather of the planned day, see above; never sales): two versions, validation picks one or neither. (1) Straight line: `temp_x_croissants`, `temp_x_confectionery` = the day's temperature on that group's rows, 0 elsewhere. (2) Bands: cold < 8 °C, mild 8 to < 15, warm 15 to < 22, hot ≥ 22, one-hot per group (8 columns, reference band `cold`). Gaps filled by linear interpolation. Much of the effect is season, so a season input is needed too. See `DECISIONS.md` (2026-12-01, confirmed by the team 2026-12-02).
- **Not allowed:** anything from the day being forecast (e.g. other groups' sales that day).
- ⚠️ **Risk:** observed weather 1–7 days ahead is more accurate than any real 7-day forecast, so test results for the weekly plan will look **better than in real use**. Results are reported with and without weather, so the size of this effect is visible.
- Analysis plan: [`issues/001-forecast-plan.md`](issues/001-forecast-plan.md).

### 7. Data decisions 👤
<!-- Joins, missing values, encodings, exclusions, each with a reason. Link the entries in DECISIONS.md. -->
All with reasons in `DECISIONS.md` (2026-11-18).
- **Join:** left join of weather and Kiel Week onto sales by date; missing Kiel Week = 0.
- **Missing rows = not on offer, not 0:** leave out the 38 no-sale days, the 53 days without confectionery and the 15 in-season days without seasonal bread. Seasonal bread is only forecast when it's on offer (known from the manager's plan).
- **Unusual values:** keep the New Year's Eve cake peaks (New Year's Eve becomes an input). Remove 2014-05-05 from training and evaluation (probably 3 days booked together; manager asked).
- **Level shift from Aug 2015:** all years plus a trend or year input by default; validation decides whether training from Aug 2015 only is better.
- **Weather:** `Wettercode` → precipitation yes/no (missing = no). Fill the 3 missing weather days and 10 missing cloud values from neighbouring days.
- **Holidays:** public holidays from the `holidays` package (Schleswig-Holstein), joined into 4 categories; "closed" from a fixed list (see `DECISIONS.md` 2026-12-01). School holidays on hold.
- **Split (confirmed 2026-12-01):** training Jul 2013 – Jul 2017 · validation 01.08.2017 – 31.07.2018 · test = Kaggle year, used once.
- Analysis plan: [`issues/001-forecast-plan.md`](issues/001-forecast-plan.md).

### 8. Checks 🤖
<!-- Checkpoints and the invariants that must hold at each (row counts, keys, date ranges, IDs, baseline). Link checks/. -->
All 11 confirmed by the team (2026-11-18). Run with `uv run pytest checks`. ✅ = written, ⏳ = written when the matching step is built.
- **Raw sales** ([`checks/test_raw_sales.py`](checks/test_raw_sales.py)):
  1. ✅ One row per (date, group); `id` unique and = `YYMMDD` + group.
  2. ✅ Groups only 1–6; `Umsatz` > 0; no missing values.
  3. ✅ Dates 2013-07-01 – 2018-07-31; exactly 1,819 sales days.
  4. ✅ Seasonal bread (6) only in Oct–Jan.
- **After join and cleaning:**
  5. ✅ 9,334 rows after the join; 9,329 after removing 2014-05-05; `KielerWoche` only 0/1, 223 Kiel Week rows. [`checks/test_baseline.py`](checks/test_baseline.py)
  6. ✅ No missing temperature, cloud cover or wind on any sales day after filling. [`checks/test_features.py`](checks/test_features.py)
- **Modelling:**
  7. ✅ Split without overlap: training < validation < test. [`checks/test_baseline.py`](checks/test_baseline.py)
  8. ✅ (weekday × product group, holiday feature, temperature feature) / ⏳ (later features) Leakage: changing sales after the planning time (weekly: last Sunday; daily: the day before) changes no input. [`checks/test_features.py`](checks/test_features.py)
  9. ✅ Baseline (average per group × weekday × month) computed for every group, with its MAPE reported. [`checks/test_baseline.py`](checks/test_baseline.py)
- **Output:**
  10. ✅ (weekday table of card 1) / ⏳ (later tables and charts) Weekdays ordered Monday–Sunday in all tables and charts. [`checks/test_baseline.py`](checks/test_baseline.py)
  11. ⏳ Pieces × price = turnover (once prices exist).
- **Added with the analysis plan** (confirmed by Britta, 2026-11-30), ⏳ unless marked:
  A. ✅ Weekday × product group: 42 fixed categories, Monday–Sunday, exactly one `1` per row, every combination in training. [`checks/test_features.py`](checks/test_features.py)
  B. Precipitation yes/no only 0/1; missing `Wettercode` → 0. Moved to card 9 (which codes count as precipitation is still open).
  C. ✅ Kaggle predictions: `id`s equal the Kaggle template, no missing values, all > 0. Skipped when Kaggle's `test.csv` is not next to the repository folder. [`checks/test_baseline.py`](checks/test_baseline.py)
  D. ✅ Validation predictions for every (date, group) row of the validation year, no extra rows.
  E. ✅ Baseline MAPE per group on validation equals the value first recorded in `experiments/LOG.md`.
  F. ✅ Metrics on validation data only until the single final test run. [`checks/test_baseline.py`](checks/test_baseline.py)
  G. ✅ Holiday feature: 4 fixed categories, exactly one 1 per row, hand-checked dates, 24 fixed interaction columns. [`checks/test_features.py`](checks/test_features.py)
  H. ✅ Temperature × product group (confirmed 2026-12-02): straight-line columns only on their own group's rows; 4 fixed bands, boundary values checked by hand, exactly one 1 per croissant/confectionery row; error on unfilled temperature. [`checks/test_features.py`](checks/test_features.py)
  I. ✅ Network (card 13, 2026-12-22): the training rows are forecast in prediction mode about as well as the reported training loss says (≤ 1.25×); card 13 fails it by design (expected failure), card 13d passes it (ratio 0.96). [`checks/test_card13_network.py`](checks/test_card13_network.py), [`checks/test_card13d_network.py`](checks/test_card13d_network.py)
- Analysis plan: [`issues/001-forecast-plan.md`](issues/001-forecast-plan.md).

---

## Evidence and action

### 9. Experiments 🤖
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->
15 cards approved by Britta (2026-12-02), revised 2026-12-08 after the baseline change (cards 2, 6, 7, 9, 12, 15); cards 1, 2, 3, 7, 8, 13, 13d and 13c done, the rest open. Decision rule R: overall validation MAPE at least 0.5 points lower, no product group more than 1 point worse (`DECISIONS.md` 2026-12-02). Results: [`experiments/LOG.md`](experiments/LOG.md). Best so far and **forecast to use: card 3** (card 2 without trend + holidays × group), validation MAPE 21.10% overall, lower than card 1 (22.0%) in every group (team decision 2026-12-11). Comparison model for cards 4–9 so far: the card-2 model without trend, 22.02% (decision 2026-12-08); whether they now compare against card 3 is for the team call.
1. ✅ [End-to-end baseline](issues/002-card01-end-to-end-baseline.md) · blocked by: none · MAPE 22.0%
2. ❌ [Linear regression: weekday × group + month × group + year trend](issues/003-card02-linear-regression.md) · 1 · MAPE 23.1%, not adopted; without trend 22.02% (not better than card 1) → comparison model
3. ✅ [+ Holidays × group](issues/004-card03-holidays.md) (H2) · 2 · owner Phelgon, detailed card [019](issues/019-card03-holidays-phelgon.md) · rule R + holiday-day MAPE must drop · MAPE 21.10%, adopted (holiday days 33.68 → 23.93%); vs. card 1: lower in all 6 groups; finding accepted; Kaggle file written, not submitted
4. [+ Kiel Week × group](issues/005-card04-kiel-week.md) (H1) · 2
5. [+ New Year's Eve](issues/006-card05-new-years-eve.md) · 2
6. [Month vs. season × group](issues/007-card06-season.md) · 2
7. ❌ [+ Temperature × group](issues/008-card07-temperature.md) · 2 · owner Mercy, detailed card [017](issues/017-card07-temperature-mercy.md) · MAPE 22.00% (line) / 21.94% (bands), not adopted (rule R needs ≤ 21.52%); vs. card 1: not lower in every group; Kaggle file written, not submitted
8. ❌ [+ Sunny days × cakes](issues/009-card08-sun-cakes.md) (H4) · 2 · owner Britta, detailed card [018](issues/018-card08-sun-cakes-britta.md) · MAPE 22.02% (one flag) / 21.97% (split Sep–Feb / Mar–Aug; cakes 19.61 → 19.37), not adopted (needs ≤ 21.52%); vs. card 1: not lower in every group; Kaggle file written, not submitted
9. [+ Precipitation](issues/010-card09-precipitation.md) · 2, team decision on weather codes
10. [Train from Aug 2015 only](issues/011-card10-train-from-2015.md) · 11
11. [Combine the winning features](issues/012-card11-combine.md) · 3–9
12. [Daily adjustment with today's sales](issues/013-card12-daily-adjustment.md) (question 2; manager only, not for Kaggle) · 11
13. ❌ [Neural network](issues/014-card13-neural-network.md) · detailed card [020](issues/020-card13-network.md) (decision 2026-12-15): card-3 inputs (117), BatchNormalization → 2 × Dense 16 ReLU → Dense 1, 3 seeds · rule R vs. card 3 · MAPE 29.88% mean over seeds (28.09–32.65), not adopted, worse than card 3 in every group; cause: BatchNormalization on the rare 0/1 inputs (forecasts differ from training, best epoch 1–2) · folder `3_Model/network/`
    - 13d. ❌ [Same network without BatchNormalization](issues/024-card13d-network-without-batchnorm.md) · owner: the team (2026-12-23) · rule R vs. card 3 · MAPE 21.43% mean over seeds (21.11–21.85), not adopted (needs ≤ 20.60%; bread and seasonal bread more than 1 point worse); the fix works (trains to epoch 5–10, no overfitting) and the network reaches card 3's level, not better; starting point of 13a–13c (decision 2026-12-22) · folder `3_Model/network_13d/` · 13
    - 13a. [Lever inputs](issues/021-card13a-network-inputs-phelgon.md) · owner Phelgon · 13d
    - 13b. [Lever learning rate](issues/022-card13b-network-learning-rate-britta.md) · owner Britta · 13d
    - 13c. ❌ [Lever regularisation](issues/023-card13c-network-regularisation-mercy.md) · owner Mercy · dropout 0.2 after each hidden layer, one value, 3 seeds (decision 2026-12-23) · MAPE 20.98% mean over seeds (19.77–22.48), not adopted (needs ≤ 20.60%; bread, confectionery, seasonal bread more than 1 point worse; gain smaller than the seed spread); hypothesis not supported; the gains for rolls and cakes come from dropout pulling forecasts toward the overall average, which happens to offset the 2015 level drop · folder `3_Model/network_13c/` · 13d
14. [Forecast ranges](issues/015-card14-ranges.md) · 11
15. [Final test run and Kaggle submission](issues/016-card15-final-test.md) · 10, 12, 13, 14

### 10. Findings 🤖
<!-- What we learned, how sure we are, and what the data cannot tell. -->
- **Card 1 (accepted 2026-12-02):** a simple average per product group, weekday and month is off by about **22%** on an average day of the validation year (18.7–25.5% per group). It is weakest for seasonal bread (54%), Christmas (36%) and days around public holidays (32%). Rolls and cakes are forecast too high on most days, probably because of the lower level since Aug 2015. "Same weekday last week" is about as good overall, and better for rolls. One validation year only, so these are estimates without a range.
- **Card 2 (not adopted, 2026-12-08):** a model that adds up a weekday effect and a month effect per product group is no better than the averages of card 1 (22.02% vs. 21.96%; the small differences are within noise). Adding one downward trend for all groups made it worse (23.1%). In the one validation year it helped rolls and cakes, which stayed about 10–15% lower from 2015/16, but it forecast bread, confectionery and seasonal bread 23–37% too low on a typical day: bread and croissants dipped and partly came back, confectionery and seasonal bread stayed flat. So the drop looks more like a step that differs by product group than a steady decline (5 yearly averages, the last one from the validation year; a hint, not proof). Card 10 tests training from Aug 2015 only. **For the manager nothing changes yet: card 1 remains the forecast to use.** One validation year only, so these are estimates without a range; small segments (Kiel Week, Christmas, holidays) are hints.
- **Card 7 (not adopted, 2026-12-11, Mercy):** adding the day's temperature for croissants and confectionery barely changes the forecast: 21.94% at best vs. 22.02% without it (within noise). Croissants do sell more on warm days (about +42 € on a hot vs. a cold day in the same month and weekday, clear in the training data), but the month already carries most of that pattern; confectionery shows no reliable temperature effect. Results use observed weather, so they would be slightly worse with a real forecast. **For the manager nothing changes: card 1 remains the forecast to use.**
- **Card 3 (adopted, 2026-12-11, Phelgon; forecast to use by team decision):** telling the forecast about public holidays, the day before the shop closes and the day after a closure makes it more accurate: off by about **21%** on an average day of the validation year vs. 22% for card 1, and lower in **all 6 product groups** (the first card to manage this). Days around holidays improve most (24% vs. 32% for card 1). Ordinary days around Easter and Christmas improve too, because the holiday days no longer distort the weekday and month averages. Learned in the training years: on open holidays bread sells less (about −58 € vs. a normal day) while rolls, croissants, confectionery and cakes sell more (rolls about +226 €); the day before a closure every group except seasonal bread sells more. These are associations, not causes. Limits: one validation year with only 12 special days (3 open holidays), so the effect per type of day is a hint; the result depends on the fixed list of closed holidays (to be confirmed by the manager); seasonal bread (52%) and the Christmas week (30%) stay hard; one negative seasonal-bread forecast (30.10.2017).

### 11. Recommendation 👤
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->
Signed off by Britta for the team (2026-12-11), based on card 3, the forecast to use (README section "For the operations manager"):
- On the day before a public holiday closure, sales are higher than on a normal day for bread, rolls, croissants and cakes; confectionery barely changes and seasonal bread sells less.
- On average days, the forecast is 1 %pt better than the initial forecast and 8 %pt better around holidays.
- Predicted sales on Christmas Eve to New Year's Eve are off by about 30% and stay uncertain.

---

## Open questions
<!-- Parking lot. Each item names who resolves it. -->
- Team members and responsibilities: the team fills in the header and the `## Team` section of `AGENTS.md`.
- **How does the manager plan the baking today?** (same weekday last week, gut feeling, a fixed plan per weekday, …). This defines the baseline. Resolves: the team asks the operations manager. Until then: "same weekday last week" as a stand-in.
- **Average price per product group** (needed to convert turnover into pieces; not in the data). Resolves: the team asks the bakery. Without it, the piece analysis is not possible.
- **Cost of leftovers vs. cost of selling out**, per group (only needed for the optional recommended baking amount). Resolves: the team asks the bakery.
- **Which error costs more, baking too little or too much?** (maybe per product group). Resolves: the team asks the operations manager. Until then: both treated as equal.
- **What happened on 2014-05-05?** (no sales on 03./04.05., then about 3× normal). Resolves: the team asks the manager. Until then the day is removed.
- **What happened on 2013-12-28?** (Saturday between Christmas and New Year's Eve: no sales for any product group, also missing in the raw sales file). Closed, or data lost? Resolves: the team asks the manager. Until then the day is simply absent (nothing filled in).
- **Start of the seasonal-bread season** each year (needed as known-in-advance input). Resolves: the team asks the manager.
- **School holiday CSV for Schleswig-Holstein 2013–2019**: still to be built from the official dates. Resolves: the team (who?).
- **Manager: confirm the closed-holiday list** (and whether 1 May / Whit Monday vary). Resolves: the team asks the manager.
- **Staffing decisions** (from the earlier README draft): parked, possibly a later decision. Resolves: the team.

## Decision log
See `DECISIONS.md`.
