# Decisions

Newest first. One entry per decision taken at a stop point.

<!--
## YYYY-MM-DD: <short title>
**Canvas block:** <number>
**Decision:** <what was decided>
**Reason:** <why>
**Alternatives considered:** <what else, and why not>
**Decided by:** <names>
-->

## 2026-12-23: Card 13c (dropout 0.2) not adopted; result and diagnosis accepted
**Canvas block:** 9
**Decision:** Card 13c (`issues/023-card13c-network-regularisation-mercy.md`) is logged as run: **not adopted** under rule R (mean validation MAPE 20.98% over seeds 0–2, range 19.77–22.48%, vs. 21.10% for card 3; bread +1.23, confectionery +1.67, seasonal bread +8.68 points vs. card 3; gain +0.12 points, spread 2.71). The hypothesis is not supported. The diagnosis is accepted: dropout pulls the forecasts toward the overall average (rolls and cakes too low, confectionery and seasonal bread too high), which in the validation year partly offsets the level drop of rolls and cakes; the gains for rolls, cakes and days around holidays are not evidence of better patterns. Card 3 stays the best card and the forecast to use.
**Reason:** All three conditions of rule R fail; the gain over card 3 and card 13d is far smaller than the spread across seeds (training protocol). Review (/review-results) without blocking findings.
**Risk:** One validation year and three seeds. The level drop since 2015 affects network results noticeably (card 10's topic). The Kaggle file of card 13c carries the same level error and is not to be submitted as a best result.
**Open for the team call:** a check for network cards that the average forecast per product group on the training rows is within ±5% of actual sales (card 13c would fail it: rolls about 94%, seasonal bread about 113%). Not added; a new check is a team decision.
**Alternatives considered:** Redo with more seeds or more dropout values (more tries on the validation year; not planned on the card); drop the result.
**Decided by:** Mercy

## 2026-12-23: Card 13d not adopted; result accepted; stays the starting network of 13a–13c
**Canvas block:** 9
**Decision:** Card 13d (`issues/024-card13d-network-without-batchnorm.md`, owner: the team) is logged as run: **not adopted** under rule R (mean validation MAPE 21.43% over seeds 0–2, range 21.11–21.85%, vs. 21.10% for card 3; bread +1.75 and seasonal bread +1.11 points vs. card 3; gain −0.33 points, spread 0.74). Review (/review-results) without blocking findings; result accepted. Card 3 stays the best card and the forecast to use. Card 13d stays the starting network of the lever cards 13a–13c (decision 2026-12-22), which start as copies of `3_Model/network_13d/`.
**Reason:** Removing BatchNormalization fixed the card-13 problem (best epochs 5–10, guard ratio 0.96), and the network then reaches card 3's level but not better. Its learning curves show no overfitting.
**Risk:** Early stopping and the card-13 diagnosis both looked at the validation year, so the numbers are slightly optimistic. One validation year; small segments are hints only.
**Alternatives considered:** Redo with other settings (that is what the lever cards 13a–13c do, one change each).
**Decided by:** Mercy

## 2026-12-23: Card 13c regularisation fixed: dropout 0.2, one value
**Canvas block:** 9
**Decision:** Card 13c (`issues/023-card13c-network-regularisation-mercy.md`) tests **dropout 0.2 after each of the two hidden layers** of the card-13d network: input (117) → `Dense(16, relu)` → `Dropout(0.2)` → `Dense(16, relu)` → `Dropout(0.2)` → `Dense(1)`. Everything else as card 13d. **One value only**, 3 seeds (0, 1, 2). The mean validation MAPE over the 3 seeds is the result; rule R against the best card so far. Hypothesis written on the card before the first run. Blocked by card 13d.
**Reason:** Without BatchNormalization the network can train for many epochs and may memorise single days behind the rare 0/1 inputs (holidays on a few training days); dropout makes it spread what it learns over several neurons. One value keeps the budget at 3 runs and limits the extra looks at the validation year.
**Risk:** If 0.2 is too strong or too weak, the card does not show it (no other rates tested). If card 13d does not overfit, dropout has nothing to fix and may make the forecast slightly worse (only 16 neurons per layer). Dropout raises the reported training loss, so the guard check (≤ 1.25 × training loss) passes more easily; say so next to the result.
**Alternatives considered:** Dropout 0.1 / 0.2 / 0.3 (9 runs, more looks at the validation year); L2 penalty on the hidden layers (0.0001 / 0.001 / 0.01).
**Decided by:** Mercy

## 2026-12-22: Kaggle file for the network: mean of the validated networks, no clipping
**Canvas block:** 9
**Decision:** The Kaggle file of a network card uses the networks **exactly as evaluated** (card 13: seeds 0–2, trained to 31.07.2017, early stopping on the validation year) and averages their forecasts per id. No refit on training + validation. Negative forecasts are reported, not clipped (check C fails if any forecast is ≤ 0). File for card 13: `3_Model/network/submission_card13_network.csv`, not submitted.
**Reason:** Early stopping needs the validation year; refitting on all sales would need a fixed number of epochs chosen from the validation runs (card 13: 1–2 epochs). The averaged file is the model whose validation MAPE is logged.
**Risk:** The last year of sales (Aug 2017 – Jul 2018) is not used for training, unlike the Kaggle files of cards 1–8, so the network misses the most recent level.
**Alternatives considered:** Refit on training + validation for each seed's best epoch and average; one seed only (choosing the best validation seed would be a selection on the validation year); clipping negative forecasts at a small floor.
**Decided by:** Britta

## 2026-12-22: Card 13 not adopted; card 13d (without BatchNormalization) becomes the starting network
**Canvas block:** 9
**Decision:** Card 13 is logged exactly as written: **not adopted** under rule R (mean validation MAPE 29.88% over seeds 0–2, range 28.09–32.65%, vs. 21.10% for card 3; every group worse). Its cause, `BatchNormalization` on the rare 0/1 inputs (diagnosis in `experiments/LOG.md`, card 13), is fixed on a **new card 13d** (`issues/024-card13d-network-without-batchnorm.md`): the same network with that one layer removed, same training, 3 seeds, rule R against card 3. Cards 13a–13c start from card 13d instead of card 13. A permanent guard check (`checks/test_card13_network.py`): the MSE on the training rows in prediction mode is at most 1.25 × the reported training loss; marked as an expected failure for card 13, a plain check for card 13d.
**Reason:** The card-13 network trains in a different way from how it forecasts (forecasts on its own training rows: 0.34 vs. reported training loss 0.16, standardised MSE), so early stopping keeps epoch 1–2. Changing the architecture of card 13 after the run would make the card's result depend on what the validation year showed; a new card keeps card 13's result as it is.
**Risk:** The diagnosis trained the network without BatchNormalization once on the validation year (seed 0, 12 epochs: validation loss 0.141 vs. 0.140 for card 3), one more look at that year; card 13d must say so.
**Alternatives considered:** Amending card 13 (drop BatchNormalization, re-run, apply rule R); logging only and leaving the architecture for the team call.
**Decided by:** Britta

## 2026-12-15: Network card 13 fixed; levers and owners
**Canvas block:** 9
**Decision:** Detailed card 13 (`issues/020-card13-network.md`): the 117 card-3 inputs (all features adopted so far); `BatchNormalization` → `Dense(16, relu)` → `Dense(16, relu)` → `Dense(1)` without activation; loss MSE; Adam (Keras default learning rate 0.001); Keras default batch size (32); at most 300 epochs; early stopping on the validation loss, patience 20, best weights restored; sales standardised with training mean and standard deviation. Compute budget: 3 seeds (0, 1, 2) per configuration. Decision rule: rule R against the best card so far (card 3, 21.10%) on the same validation rows as card 1, mean over seeds, gain larger than the spread across seeds; reported next to card 1. Blocked by card 3 instead of card 11. Lever cards, each with one change on top of card 13: inputs → Phelgon (13a, `issues/021-…`), learning rate → Britta (13b, `issues/022-…`), regularisation → Mercy (13c, `issues/023-…`). Everything in `3_Model/network/`.
**Reason:** Course step 3 (neural network), started with the features adopted so far rather than waiting for card 11. 3 seeds is the minimum of the training protocol for comparing configurations.
**Risk:** Early stopping watches the validation year, the same rows that decide the card, so the result is slightly optimistic; the lever cards add more tries on the same year.
**Alternatives considered:** Early stopping on the last training year (Aug 2016 – Jul 2017), which keeps the validation year for judging only (less training data); 1 or 5 seeds; patience 10 or 50; one card with the levers listed instead of three lever cards.
**Decided by:** Britta (for the team)

## 2026-12-11: Recommendation for the operations manager signed off (card 3)
**Canvas block:** 11
**Decision:** Canvas block 11 and the README section "For the operations manager" get three statements based on card 3: (1) on the day before a public holiday closure, bread, rolls, croissants and cakes sell more than on a normal day, confectionery barely changes and seasonal bread sells less; (2) on average days the forecast is 1 %pt better than the initial forecast (card 1: 21.96 → 21.10%) and 8 %pt better around holidays (32.27 → 23.93%); (3) Christmas Eve to New Year's Eve stays uncertain (30.34%). The README shows the validation MAPE of card 1, the linear model (card 2 without trend) and card 3.
**Reason:** Card 3 is the forecast to use (entry "Card 3 replaces card 1 as the forecast to use"). Statement 1 was first drafted as "drive the sales in all product groups"; changed because the learned effects are not positive for all groups (confectionery +4 €, seasonal bread −26 €) and are associations, not causes.
**Alternatives considered:** The draft decision memo (recommendation to use card 3 from the next weekly plan); not used for block 11.
**Decided by:** Britta (for the team)

## 2026-12-11: Card 3 replaces card 1 as the forecast to use
**Canvas block:** 9, 10
**Decision:** The team accepts **card 3** (card 2 without trend + holidays × product group, 117 inputs) as the forecast to use for the manager, in place of the card-1 baseline. Answers the open point in the entry "Card 3 (holidays × product group) adopted; finding accepted". Not decided here: whether cards 4–9 now compare against card 3, whether card 3 is submitted to Kaggle, and the recommendation for canvas block 11 (draft memo pending).
**Reason:** Card 3 is the first card that is lower than card 1 in all 6 product groups (success rule, canvas block 4): validation MAPE 21.10% vs. 21.96% overall, days around holidays 23.93% vs. 32.27%. Its inputs come from the calendar only, so they are known in advance.
**Alternatives considered:** Keeping card 1 until more cards are done (card 3 already meets the success rule).
**Decided by:** the team (reported by Britta)

## 2026-12-11: Card 3 (holidays × product group) adopted; finding accepted
**Canvas block:** 9, 10
**Decision:** **Forecast: adopted.** Card 3 passes its rule: overall validation MAPE 21.10% (≤ 21.52%; card 2 without trend 22.02%), no product group worse than card 2 (largest change −0.17 points), MAPE on the 64 rows around holidays 23.93% (< 33.68%). It is also lower than card 1 in all 6 product groups (success rule, canvas block 4). **Finding: accepted** (review without blocking findings). Holidays × group joins the comparison model: card 2 without trend + holidays × group (117 inputs) is the best linear card so far.
**Reason:** Change vs. card 2 −0.92 points, bootstrap 95% [−1.29, −0.55], beyond noise and beyond the 0.5-point bar. Holiday days improve most (33.68 → 23.93%); normal days in holiday months improve too (21.60 → 21.00%), because the extreme holiday days no longer pull the weekday and month averages (diagnosis in `experiments/LOG.md`).
**Limit:** One validation year with 12 special days (3 open holidays); learned effects are associations, not causes; Reformation Day on the closed list comes from the validation year (without its 2 days: −0.82 points); one negative seasonal-bread forecast (30.10.2017). Not decided here: whether card 3 replaces card 1 as the forecast to use and is submitted to Kaggle, and whether cards 4–9 now compare against card 3 — team call.
**Alternatives considered:** Rule R only (also passed); a two-step model that keeps normal days equal to card 2 (not "card 2 + one change").
**Decided by:** Phelgon (verdicts); adoption as the team's forecast open for the team call.

## 2026-12-11: Phelgon's change to the linear model: holidays × product group (card 3)
**Canvas block:** 9
**Decision:** For the course step "card 2 plus your change", Phelgon adds **holiday category × product group** (hypothesis 2, card 3), Phelgon's week-4 feature (`0_DataPreparation/holiday_feature.py`, confirmed 2026-12-02, check G), on top of the card-2 model without trend. Notebook `3_Model/phelgon-holidays.ipynb`, own Kaggle file; detailed card `issues/019-card03-holidays-phelgon.md` (one version, 117 inputs). Decision rule: rule R against card 2 without trend (overall ≤ 21.52%, no product group more than 1 point worse) **and** the MAPE on the 64 validation rows around holidays must drop (< 33.68%); reported next to card 1 (success rule). Completes Phelgon's part of the entry "Who adds which change to the linear model" (2026-12-11).
**Reason:** Course instruction: one change per person. Holidays show the clearest effects per group in the training years (open holidays: bread 0.55×, rolls/croissants/confectionery 1.65–1.80×; day before a closure: bread 1.66×), and days around holidays are the weakest segment of card 1 (MAPE 32.27%, 64 validation rows). The feature depends only on the date, so it covers every Kaggle test id.
**Alternatives considered:** Kiel Week × group (card 4) or New Year's Eve (card 5): not Phelgon's week-4 feature. Rule R alone (only 64 of 1,841 rows can change, so the holiday condition checks that the gain comes where expected). A second version without `day_before_closed` (only 4 such validation days: too few to measure it separately, and one more try on the validation year).
**Decided by:** Phelgon

## 2026-12-11: Card 8 (sunny days × cakes) not adopted
**Canvas block:** 9, 10
**Decision:** Card 8 fails its rule (rule R + cake MAPE must drop): overall validation MAPE 22.02% (one flag) and 21.97% (split Sep–Feb / Mar–Aug) against 22.02% for card 2 without trend; rule R needs ≤ 21.52%. The split version lowers the cake MAPE (19.61 → 19.37) and no group gets worse, but the gain is too small. Sunny days × cakes is not added to the comparison model; card 1 remains the forecast to use.
**Reason:** Only cakes can change (357 of 1,841 rows). The model learned +17 € on sunny Sep–Feb days (−4 € Mar–Aug), and the validation year shows the same direction, but cakes are already forecast too high on most days (level shift, card 10), so part of the gain comes from that error and the sunny Sep–Feb days (28) partly got worse.
**Limit:** One validation year; the half-year split was chosen with knowledge that includes the validation year; observed weather. Not decided here: whether the split version stays a candidate for card 11, perhaps re-checked after card 10 — team decision.
**Alternatives considered:** Keeping the split version because the cake gain is outside noise (bootstrap −0.42 to −0.04 points): rejected under the rule as written.
**Decided by:** Britta (verdict confirmed 2026-12-11, card-8 rule applied as written); card-11 question open for the team.

## 2026-12-11: Britta's change to the linear model: sunny days × cakes (card 8), two versions
**Canvas block:** 9
**Decision:** For the course step "card 2 plus your change", Britta adds **sunny days × cakes** (hypothesis 4, card 8), not weekday × product group as reported earlier (that interaction is already part of card 2). Detailed card `issues/018-card08-sun-cakes-britta.md`, notebook `3_Model/britta-sun-cakes.ipynb`. Two versions on top of the card-2 model without trend, each run separately: **(a)** one flag `sun_x_cakes` = 1 on cake rows on a sunny day (cloud cover ≤ 2 octas after filling), else 0 (100 inputs); **(b)** the same flag split by half-year, `sun_x_cakes_sep_feb` and `sun_x_cakes_mar_aug` (101 inputs). Decision rule as on card 8: rule R against card 2 without trend (the best linear card so far; card 7 was not adopted), plus the cake MAPE must drop; if both versions pass, keep the lower overall MAPE. Reported next to card 1 with a second verdict under the success rule (canvas block 4).
**Reason:** Britta's week-4 analysis (`1_DatasetCharacteristics/britta-sun.ipynb`) found the sun effect only in autumn (+9% median) and winter (+14%), not in spring (+4%, not significant) or summer (−2%). One flag would average these; version (b) lets the model learn the two halves separately.
**Limit:** The half-year split in (b) was chosen from a finding that used all data up to July 2018, including the validation year, so (b) is slightly favoured on validation. Version (a) is free of this. Observed cloud cover is used (canvas block 6).
**Alternatives considered:** Only the single flag (as card 8 was written); only the split version; four season columns (spring and summer showed no effect, so two halves keep the inputs fewer).
**Decided by:** Britta


## 2026-12-11: Card 7 (temperature × product group) not adopted under rule R
**Canvas block:** 9, 10
**Decision:** Card 7 fails rule R: overall validation MAPE 22.00% (straight line) and 21.94% (bands) against 22.02% for card 2 without trend; rule R needs ≤ 21.52%. No product group is more than 1 point worse. Temperature is not added to the comparison model; card 1 remains the forecast to use. Card 2 without trend stays the comparison model for cards 3–9.
**Reason:** The gain is far below 0.5 points and within noise (bootstrap 95% intervals contain 0). Only croissants and confectionery can change (714 of 1,841 rows). In the training data croissants do rise with temperature (bands: +42 € on hot vs. cold days, p < 0.0001), but the effect barely changes validation errors; confectionery shows no reliable effect.
**Limit:** One validation year; observed weather; `hot` band 40 validation days. Not decided here: whether temperature (croissants, bands) stays a candidate for card 11 (combine) — team decision.
**Alternatives considered:** Keeping the bands version because it is 0.02 points better than card 1 (rejected: noise, and the rule compares with card 2 without trend).
**Decided by:** Mercy (applying rule R); card-11 question open for the team.

## 2026-12-11: Who adds which change to the linear model (card 2 + one change)
**Canvas block:** 9
**Decision:** Course step "card 2 plus your change": each person adds one change to the card-2 model without trend. **Mercy:** temperature × product group (her week-4 feature), card 7, detailed in `issues/017-card07-temperature-mercy.md`, notebook `3_Model/mercy-temperature.ipynb`, decision rule R against card 2 without trend, reported next to card 1. **Britta:** sunny days × cakes, card 8 (her entry "Card 8 (sunny days × cakes) not adopted"; first recorded here by mistake as weekday × product group). **Phelgon:** holidays × product group, card 3 (his entry "Phelgon's change to the linear model").
**Reason:** Course instruction: one change per person, written into the decision log.
**Alternatives considered:** Numbering Mercy's card "card 2" (clashes with the existing card 2, Britta's linear regression).
**Decided by:** Mercy for her own part; Britta and Phelgon confirmed theirs in their own entries (2026-12-11).

## 2026-12-08: Card 2 not adopted; the linear model without trend is the comparison model for cards 3–9
**Canvas block:** 9, 10
**Decision:** Card 2 (linear regression with weekday × group, month × group and a shared time trend) is not adopted: it is worse than card 1 in bread, croissants and confectionery. The same model **without the trend** (99 inputs; validation MAPE 22.02%) is the model the feature cards 3–9 add to and are compared with (rule R). It is **not better** than card 1: slightly worse in 4 of 6 groups (at most 0.8 points) and 0.06 points worse overall; in the review's bootstrap over validation days every per-group difference lies within noise (95% intervals contain 0). It is the comparison model only, not a new best; card 1 remains the forecast to use. The level shift around 2015 is left to card 10 (train from Aug 2015 only). Its MAPE per group is fixed by check E in `checks/test_card02.py`.
**Reason:** Diagnosis found no bug; the shared trend (−10.80 € per year, about −27 € in the validation year) fits rolls and cakes, which stepped down around 2015, but pushes bread, confectionery and seasonal bread 23–37% too low on a typical day and gave one negative forecast. Option A spends no further try on the validation year, and card 10 was planned for this level shift.
**Limit:** The comparison model has no input for the level shift, so rolls and cakes stay forecast too high until card 10. A feature card can pass rule R against this model and still not beat card 1 in every group, so card 11 is also reported next to card 1 (success rule, canvas block 4). The trend form (line) was chosen before the run; the step and per-group alternatives were not tried.
**Alternatives considered:** B: one retry with a 0/1 step from Aug 2015 per group (matches the shape, overlaps with card 10); C: one retry with a per-group linear trend (still a line). A check "all validation forecasts > 0" was proposed and not added.
**Decided by:** Britta

## 2026-12-08: Experiment cards revised after the baseline change
**Canvas block:** 9
**Decision:** Card 2 = linear regression with weekday × product group (42 categories, 41 columns), month × product group (58 columns: every occurring combination, January as reference per group) and a year trend, all as separate, additive effects. Card 6 becomes month vs. meteorological season (season adopted only if it passes rule R against card 2). Card 7 is compared with and blocked by card 2. Card 9 waits for the team's decision on which weather codes count as precipitation and adds check B. Card 12 (daily adjustment with recent sales) is reported for the manager's daily adjustment only; the Kaggle submission (card 15) uses the lag-free model. Card 1's text now describes what was built. Granularity and order otherwise unchanged; no extra check that guards against the old "same weekday last week" baseline.
**Reason:** The card-1 baseline already contains the monthly pattern, so a regression with weekday × group and trend only would lose the summer wave and the seasonal-bread season and fail for a known reason. Additive effects rest on many days each, unlike the weekday × month × group cells (as few as 1 day). A model with recent sales cannot forecast the Kaggle year beyond its first week.
**Limit:** The additive model assumes the weekly shape is the same in every month and that effects are in euros, not percent.
**Alternatives considered:** Full weekday × month × group in card 2 (mostly rebuilds the card-1 averages); weekday × group + trend only (likely fails in croissants and seasonal bread); a check that forbids `last_week_reference()` outside card 1 (discarded).
**Decided by:** Britta

## 2026-12-02: Card 1 result accepted
**Canvas block:** 9, 10
**Decision:** The card-1 baseline (average per product group × weekday × month) is accepted as the comparison point for all later cards: validation MAPE 21.96% overall; per group 18.74–25.45%, seasonal bread 54.31%.
**Reason:** Review without blocking findings: all checks green, averages from training only, validation rows complete, Kaggle ids equal Kaggle's `test.csv`.
**Limit:** One validation year, no spread; small segments are hints only. "Same weekday last week" is about as good overall (22.00% vs. 21.75% on the same rows) and clearly better for rolls (13.5% vs. 18.8%), so the new baseline is not an easy bar for every group.
**Decided by:** Britta

## 2026-12-02: Lag-free baseline: average per product group × weekday × month; Kaggle test.csv outside the repo
**Canvas block:** 4, 7
**Decision:** The baseline is the average turnover per (product group, weekday, month). For the validation year the averages come from the training years only; for the Kaggle file from training + validation. Kaggle's `test.csv` is used only as the id template (no sales in it); it stays outside the repository, next to the project folder, and check C is skipped where it is missing. Kaggle ids are `YYMMDD` + group (as in Kaggle's `test.csv`), so no id conversion is needed (corrects `AGENTS.md`). The precipitation flag and check B move from card 1 to card 9 (which weather codes count as precipitation is still open).
**Reason:** "Same weekday last week" cannot be computed for the Kaggle year beyond its first week (no sales after Jul 2018). A lag-free baseline works for any horizon and for both the validation year and the Kaggle year. Every (group, weekday, month) of the validation and Kaggle years has at least one training day, so no fallback is needed.
**Replaces:** the baseline "same weekday last week" (decision 2026-11-18, metric, baseline and success threshold).
**Limit:** The averages mix the years before and after the Aug 2015 level shift, so rolls and cakes are forecast too high on most validation days (cards 2 and 10). Seasonal-bread averages rest on few days (fewest: 1 day per cell).
**Alternatives considered:** Same weekday last week, repeating the last known week for the Kaggle year; same day one year earlier; no Kaggle predictions in card 1.
**Decided by:** Britta

## 2026-12-02: Experiment cards and decision rule R
**Canvas block:** 4, 9
**Decision:** 15 experiment cards (`issues/002` – `issues/016`), each changing one thing; feature cards 3–9 each compared with card 2, then combined in card 11. **Rule R** for adopting a change: MAPE over all validation rows at least 0.5 points lower than the comparison model, and no product group more than 1 point worse; otherwise reject. Card 12 (daily adjustment) is worth it if MAPE drops by at least 1 point in at least half of the product groups. Neural network (card 13): at least 3 seeds per setting; **compute budget still open**, set by the team before tuning starts.
**Reason:** One change per card shows what each feature does, which the hypotheses and the per-group success rule need; cards 3–9 can be worked on in parallel. The 0.5 / 1 point thresholds keep tiny differences on one validation year from deciding.
**Alternatives considered:** Fewer, bundled cards (faster, but effects mix); "any improvement" (more chance effects kept); stricter (≥ 1 point, no group worse).
**Decided by:** Britta

## 2026-12-01: Feature temperature × product group for croissants and confectionery, as a straight line and as bands
**Canvas block:** 6, 7
**Decision:** Two versions of the feature, both kept. **(1) Straight-line interaction:** `temp_x_croissants` and `temp_x_confectionery` hold the day's temperature on rows of croissants (3) or confectionery (4) and 0 on all other rows. **(2) Temperature bands × product group:** temperature is turned into 4 fixed bands, `cold` (< 8 °C), `mild` (8 to < 15), `warm` (15 to < 22), `hot` (≥ 22); a value on a boundary belongs to the warmer band. For croissants and confectionery each band becomes a one-hot column `tb_<group>_<band>` (8 columns); on other product groups all 8 are 0. Reference band `cold`: next to the weekday × product group columns only the 6 non-cold columns are used, because the 4 band columns of a group add up to the product group. Temperature is the observed daily mean, with gaps filled by linear interpolation (decision 2026-11-18). Validation decides which version is used, or neither. Code: `0_DataPreparation/temperature_feature.py`; notebook `0_DataPreparation/mercy-temperature-feature.ipynb`; checks 6, H and 8 in `checks/test_features.py`. Mercy builds the feature.
**Reason:** In the training period (Jul 2013 – Jul 2017) croissants and confectionery react to temperature in opposite directions: correlation +0.63 for croissants, −0.12 for confectionery. A single temperature input for all groups would force one shared effect on both. Croissant sales are not a straight line: about 113 € a day when cold, 145 € mild, 210 € warm, 255 € hot, flat below about 8 °C and levelling off above about 22 °C. The band boundaries follow this shape. Confectionery: 95, 87, 86, 75 €.
**Encoding (course options):** interaction (temperature × product group), binning (metric → categorical: 4 bands), one-hot with a fixed list and a reference band. Not an embedding: only 4 bands.
**Leakage check:** passes. The feature uses only the weather of the same day, never sales (check 8). Observed weather for the planned days is allowed at planning time (canvas block 6). Filling a gap also uses the next day's observed weather, which lies within the same boundary. Correlations and band boundaries come from the training period only.
**Limit:** Much of the effect is a season effect: comparing days within the same month, the correlation drops to +0.14 (croissants) and 0.00 (confectionery), so the model also needs a season input. The `hot` band is small (159 sales days; 119 croissant days in training), so its effect is the least precise. Observed weather makes weekly-plan results look better than in real use (canvas block 6). Band boundaries were chosen by eye from the training data. Rolls also react strongly to temperature (+0.56) but are not covered: the feature follows the scope of this notebook (croissants and confectionery).
**Alternatives considered:** One temperature input for all groups (forces one shared effect); the straight line only (misses the levelling off above about 22 °C); 4 equal-size bands at 6.8 / 11.9 / 18.0 °C (follow the spread of the data, not where sales change); 3 bands at 10 / 20 °C (easier to explain, but cannot show the levelling off); interaction for all 6 product groups (wider than this notebook's scope; possible later).
**Decided by:** Mercy; confirmed by the team 2026-12-02 (reported by Britta). Check H added to the checkpoint table in `issues/001-forecast-plan.md`.

## 2026-12-01: Time-based split confirmed
**Canvas block:** 7
**Decision:** Validation 01.08.2017 – 31.07.2018; training everything before (01.07.2013 – 31.07.2017); test = Kaggle year 01.08.2018 – 31.07.2019, used once at the end. Confirms the provisional split of 2026-11-18, which is no longer provisional.
**Reason:** Strictly in time order, so training contains no information from the validation days; validation covers a full year with one Christmas and one Kiel Week.
**Limit:** Validation contains only 1 Christmas and 1 Kiel Week; training only 4 Kiel Weeks.
**Alternatives considered:** Several rolling validation years (more robust, more work); a random split (mixes future days into training, see `05_time_series/review_lab_first_forecast.ipynb`).
**Decided by:** Britta

## 2026-12-01: Product groups per person for the time-series analysis
**Canvas block:** 2
**Decision:** Each person analyses one or two product groups in `1_DatasetCharacteristics/<name>-time-series.ipynb` (moving averages, percent change, seasonality, one chart per group over calendar days) and contributes one finding to `docs/trends-for-manager.md`. Phelgon: bread (1) and rolls (2). Other groups: still to be assigned (croissants 3, confectionery 4, cakes 5, seasonal bread 6).
**Reason:** Course assignment (step 3). Bread and rolls react in opposite directions on public holidays, which links to the holiday feature.
**Alternatives considered:** Britta's notebook covering all six groups (written before the split; stays as the overview).
**Decided by:** Phelgon, pending team confirmation

## 2026-12-01: Feature holiday category × product group, joined categories and one-hot encoded
**Canvas block:** 6, 7
**Decision:** Two combinations. **(1) Joining categories:** the holiday name (`holidays` package, 10 names), whether the shop closes on that holiday (fixed list) and the position relative to a closed holiday (the day itself, the day before, the day after) are joined into 4 fixed categories: `normal`, `day_before_closed` (tomorrow is a public holiday on which the shop closes), `holiday_open` (today is a public holiday), `day_after` (yesterday was a closed public holiday). Priority if two apply: holiday_open > day_before_closed > day_after. 31.12. counts as `normal` (it has its own New Year's Eve input); 24.12. counts as `day_before_closed`. Encoded one-hot (`hol_*`, reference `normal`). **(2) Interaction holiday category × product group** (`Warengruppe`): 24 categories `hg_<group>_<category>` (e.g. `1_holiday_open` = bread on an open holiday), one-hot; next to the weekday × product group columns, only the 18 special-day columns are used. Not combined with the weekday (too few cases: 20 open holidays). "Closed" comes from a fixed list (Neujahr, Karfreitag, Erster Mai, 1./2. Weihnachtstag, Reformationstag), not from missing sales rows. All of them except Reformationstag are read from the training years. Reformationstag only occurs in the validation year (31.10.2017); it stays on the list because its closure is known in advance from the manager's plan, and because it is a permanent holiday in the Kaggle year (from 2018). Code: `0_DataPreparation/holiday_feature.py`. Phelgon builds the feature.
**Reason:** Hypothesis 2: open holidays, the day before a closure and the day after a closure all differ clearly from normal days, and differently per group (training, open holidays: bread 0.55×, rolls/croissants/confectionery 1.65–1.80×; day before a closure: bread 1.66×). A fixed closed list depends only on the date, so it is known in advance and also works for the Kaggle year, where there are no sales.
**Encoding (course options):** joining categories (holiday name + closure + neighbouring day → 4 categories), one-hot (fixed list, reference `normal`), interaction (holiday category × product group). Not binning: the input isn't a number. Not embedding: only pays off with many categories; we have 4.
**Data source:** `holidays` package (`Germany(subdiv="SH")`, v0.109) for the dates; the closed list stands in for the manager's closing plan (read from the sales data, training years; Reformationstag see above).
**Reverses:** the out-of-scope note in `issues/001-forecast-plan.md` (Britta, 2026-11-30) for a "day before a public holiday" input, based on the new evidence from hypothesis 2. The column `hol_day_before_closed` can be removed on its own if the team decides against it.
**Leakage check** (course skill `leakage`, 2026-12-01): passes. The feature depends only on the date, uses a fixed category list and doesn't touch the test year. One point taken knowingly: Reformationstag's place on the closed list comes from the validation year; this affects 2 validation days (30.10. and 1.11.2017).
**Limit:** only 15–21 days per special category (holiday_open: 3 in validation). The closed list differs from reality on 4 days (around 1 May 2016, Whit Monday 2018). In live use, the manager's closing plan replaces it.
**Alternatives considered:** closures from missing sales rows (leakage, no Kaggle-year data); holiday yes/no only (misses the days around closures); one column per holiday name (4–5 cases each); holiday × weekday (too few cases); 24.12. and 31.12. inside `day_before_closed` (31.12. is 2–4× normal and would dominate).
**Decided by:** Phelgon; confirmed by the team 2026-12-02, including the reversal (reported by Britta). The closed-holiday list still needs the manager's confirmation (canvas, Open questions).

## 2026-11-30: Feature weekday × product group, one-hot encoded
**Canvas block:** 6
**Decision:** Weekday and product group are combined into one category with 42 values (6 groups × 7 weekdays, e.g. `3_Sun` = croissants on Sunday) and one-hot encoded, with a fixed list of all 42 categories and weekdays ordered Monday–Sunday. One category is dropped as the reference in models with an intercept. Britta builds the feature.
**Reason:** The weekday effect differs strongly between groups (training period Jul 2013 – Jul 2017, Sunday vs. Mon–Fri average: bread 0.58×, croissants 1.39×, confectionery 1.76×). Separate weekday and group inputs would force one shared Sunday effect on all groups.
**Alternatives considered:** A single flag "croissants on Sunday" (covers only one combination); separate one-hot columns for group and weekday plus 30 interaction columns (same information, more code); an embedding in the neural network (possible later in `3_Model`).
**Decided by:** Britta

## 2026-11-21: Hypothesis 4 also compared within each season
**Canvas block:** 2
**Decision:** In addition to the overall comparison, hypothesis 4 is repeated within each meteorological season (spring Mar–May, summer Jun–Aug, autumn Sep–Nov, winter Dec–Feb): descriptive statistics, a one-sided Mann-Whitney U test and a boxplot per season. Because 4 tests are run, results are also judged against the Bonferroni threshold 0.05 / 4 = 0.0125.
**Reason:** The overall comparison cannot separate the effect of the sun from the effect of the season.
**Alternatives considered:** Within the same month (12 small groups); astronomical seasons.
**Decided by:** Britta (season definition proposed by the agent)

## 2026-11-21: Hypothesis 4 compares sunny and non-sunny days overall
**Canvas block:** 2
**Decision:** For hypothesis 4 ("On sunny days cake sales are higher"), cake sales (group 5) on sunny days are compared with non-sunny days across the whole period, not within the same month or season.
**Reason:** Team choice.
**Limit:** Sunny days are more common in some seasons, so an overall difference can partly reflect the season rather than the sun itself.
**Alternatives considered:** Compare within the same month or season (separates sun from season).
**Decided by:** Britta

## 2026-11-18: Time-based split (provisional)
**Canvas block:** 7
**Decision:** Training Jul 2013 – Jul 2017; validation Aug 2017 – Jul 2018; test = Kaggle year Aug 2018 – Jul 2019, used once at the end. Provisional: the team may change it before modelling starts.
**Reason:** Strictly in time order (no future information in training); validation covers a full year with one Christmas and one Kiel Week.
**Limit:** Validation contains only 1 Christmas and 1 Kiel Week; training only 4 Kiel Weeks.
**Alternatives considered:** Several rolling validation years (more robust, more work).
**Decided by:** Team (via /explore-data)

## 2026-11-18: Public and school holidays from external sources
**Canvas block:** 7
**Decision:** Public holidays from the Python package `holidays` (`Germany(subdiv="SH")`, version 0.109). School holidays for Schleswig-Holstein 2013–2019 from a hand-made CSV in the repo, built from the official dates.
**Reason:** Block 6 lists holidays as allowed inputs, but the data doesn't contain them. The package correctly includes Reformation Day (31.10.2017 one-off, from 2018 permanently).
**Alternatives considered:** No holidays (leaves out a strong driver); a holiday API (adds a dependency at run time).
**Decided by:** Team (via /explore-data)

## 2026-11-18: Weather gaps and weather code
**Canvas block:** 7
**Decision:** `Wettercode` is turned into "precipitation yes/no"; a missing code counts as "no". The 3 sales days without a weather row and the 10 days without cloud cover (30.10.–08.11.2017) are filled from the days just before and after the gap.
**Reason:** Missing codes come with clearer, warmer weather, and their share falls from 36% (2013) to 8% (2018); keeping "missing" as a category would teach the model the change in recording practice. Only 13 days need filling.
**Alternatives considered:** Drop `Wettercode`; keep the codes with "missing" as a category; drop the rows with gaps.
**Decided by:** Team (via /explore-data)

## 2026-11-18: Level shift from August 2015
**Canvas block:** 7
**Decision:** Default: use all years and add a time trend or year input. Validation decides whether training only from Aug 2015 works better.
**Reason:** Rolls, croissants and cakes are about 10–15% lower from Aug 2015 onwards, but the older years contain Christmas and Kiel Week cases we can't afford to lose (only 5 of each).
**Alternatives considered:** Train only from Aug 2015 (fewer special-day cases).
**Decided by:** Team (via /explore-data)

## 2026-11-18: Unusual values: New Year's Eve kept, 2014-05-05 removed
**Canvas block:** 7
**Decision:** The New Year's Eve cake peaks (all 5 years) stay in the data; New Year's Eve becomes a calendar input. 2014-05-05 is removed from training and evaluation, unless the manager gives a different explanation.
**Reason:** New Year's Eve is a real, recurring peak. 2014-05-05 is about 2.5–3× normal in every group right after a weekend with no sales; most likely 3 days were booked together, and their real spread is unknown.
**Alternatives considered:** For 2014-05-05: split evenly over 03.–05.05. (makes up numbers); keep it (false Monday spike).
**Decided by:** Team (via /explore-data); waiting for the manager's answer

## 2026-11-18: Missing rows are "not on offer", not zero
**Canvas block:** 7
**Decision:** The 38 no-sale days, the 53 days without confectionery and the 15 in-season days without seasonal bread are left out; they are not set to 0. Seasonal bread is only forecast on days it's on offer; "on offer" is known in advance from the manager's plan.
**Reason:** The neighbouring days show no sign of zero demand; the manager knows closed days and the offer. Zeros would also break MAPE.
**Alternatives considered:** Set to 0; fill in estimates.
**Decided by:** Team (via /explore-data)

## 2026-11-18: Joining sales, weather and Kiel Week
**Canvas block:** 7
**Decision:** Left join of weather and Kiel Week onto sales by `Datum`; missing Kiel Week values become 0.
**Reason:** Keeps every sales row (row count checked: 9,334 before and after).
**Alternatives considered:** Inner join (would lose the 16 rows on the 3 days without weather).
**Decided by:** Team (via /explore-data)

## 2026-11-18: Weather inputs per horizon
**Canvas block:** 6
**Decision:** Weekly plan: observed weather for the planned days. Daily adjustment: weather forecast for tomorrow (live: from a weather website or API; training and testing: observed weather as a stand-in).
**Reason:** Team choice. Archived forecasts for 2013–2019 don't exist (Open-Meteo Historical Forecast API: from about 2021–2022; Previous Runs API: from 2024), so real forecasts can only be used in live operation.
**Risk:** Weekly-plan test results will be optimistic, because observed weather is more accurate than a 7-day forecast. Mitigation: report results with and without weather.
**Alternatives considered:** No weather in the weekly plan (honest, but leaves out a likely useful input); no weather at all.
**Decided by:** Team (via /grill-question)

## 2026-11-18: Metric, baseline and success threshold
**Canvas block:** 4
**Decision:** MAPE per product group as the main metric, plus MAE in pieces for the manager. Baseline: same weekday last week. Success: beat the baseline in every product group. Segments reported separately: weekends, days around holidays, Kiel Week, Christmas, the seasonal-bread season.
**Reason:** MAPE is the course and Kaggle metric; MAE in pieces is easier for the manager to read. Beating the baseline in every group prevents a good average from hiding a bad group.
**Alternatives considered:** MAE only; a fixed % improvement (postponed until today's practice is known); average over all groups.
**Decided by:** Team (via /grill-question)

## 2026-11-18: Audiences
**Canvas block:** 3
**Decision:** Operations manager: one-page table per day × group (turnover, pieces, range) with plain sentences for special days. Technical readers: notebooks plus README. Kaggle as a side output.
**Reason:** The manager needs something to act on; the instructors need to be able to check the method.
**Alternatives considered:** Also the bakers directly (not requested).
**Decided by:** Team (via /grill-question)

## 2026-11-18: Two planning horizons: weekly plan plus daily adjustment
**Canvas block:** 1
**Decision:** The baking amount is planned every Sunday evening (after closing) for the coming week, and can be adjusted the evening before each day (after closing) based on that day's sales and the weather.
**Reason:** This is how the client wants to plan. The weekly plan gives the bakery lead time; the daily adjustment uses the newest information.
**Alternatives considered:** Only a daily forecast made the evening before (simpler, but doesn't match the client's planning rhythm); a morning plan with adjustments during the day (no hourly data, so not possible).
**Decided by:** Team (via /grill-question)

## 2026-11-18: Expected sales with a range, not a baking amount with a margin
**Canvas block:** 1
**Decision:** We forecast the expected turnover per product group and day, with a range. The manager chooses the safety margin. A recommended baking amount (including a margin) is optional, only if the bakery provides the costs of leftovers and selling out.
**Reason:** The data records sales, not demand or leftovers; the cost of each type of error is not in the data.
**Alternatives considered:** A recommended baking amount right away (would need costs we don't have).
**Decided by:** Team (via /grill-question)

## 2026-11-18: Results in turnover and in pieces
**Canvas block:** 1
**Decision:** Results are given both as turnover and as pieces (turnover ÷ average price per product group). Both are required.
**Reason:** The data only holds turnover, but the manager bakes pieces.
**Alternatives considered:** Turnover only (doesn't match how the manager plans); share of a typical day (harder to act on).
**Risk:** Prices aren't in the data; the bakery has to provide them (see Open questions).
**Decided by:** Team (via /grill-question)

## 2026-11-18: The baking amount replaces the draft decision
**Canvas block:** 1
**Decision:** The canvas decision is "how much of each product group to bake". It replaces the README draft "inventory and staffing decisions". Staffing is parked under Open questions.
**Reason:** One canvas holds one decision; the baking amount is what the client asked about.
**Alternatives considered:** Keep both (two decisions in one canvas, with different timing and different targets).
**Decided by:** Team (via /grill-question)
