# Fact sheet for the operations manager

**Status:** 30.11.2026 · first results, not yet a forecast
**Based on:** canvas block 5 (`CANVAS.md`), the technical [data fact sheet](data-fact-sheet.md) and the team's analysis notebooks

<!--
HOW THIS FACT SHEET IS BUILT (for team members; this comment is not shown when the file is displayed)

Page 1 (the summary) must stay on ONE page: "In short", the overview table and the questions.
Everything else goes under "Details" (page 2 onwards).

To add your result:
1. Page 1: update your row in the overview table. "First answer" = at most 15 words
   (Yes / No / Partly + the key figure). Status values: "open" -> "in progress" -> "first answer".
2. Details: fill in your subsection under "First answers in detail", using the same parts as hypothesis 4:
   - **Answer:** one sentence that answers the question, first.
   - Key figures: at most 3 numbers, rounded, in % or turnover, always compared with something
     (e.g. "+30% compared with similar days outside Kiel Week"). A small table is fine.
   - **How sure we are:** in plain words (no p-values), e.g. "very unlikely to be chance", "only 5 cases".
   - **What this does not show:** link vs. cause, missing data, special cases.
   - **What this means for the forecast:** how the result will be used.
3. Write for the operations manager: no code, no technical terms without explanation, no recommendation
   (recommendations need the team's sign-off, canvas block 11).
4. Link your notebook in the "Source" line.
-->

## In short

- **Data:** five years of daily sales from your branch (**01.07.2013 – 31.07.2018**, 1,819 sales days) for all six product groups, plus the daily weather and the Kiel Week dates. All figures are **turnover**, not pieces.
- **Missing:** the **prices** per product group (needed to turn turnover into pieces), **holiday dates** (we add them from official sources) and **weather forecasts** (we only have the weather as it actually was).
- **Special periods are rare:** Kiel Week, Christmas and the seasonal-bread season occur only **5 times each** in the data, so results for them are less certain.

## First answers to our hypotheses

| # | Hypothesis | Owner | First answer | Status |
|---|---|---|---|---|
| 1 | Sales are higher during Kiel Week than on comparable days. | Mercy | **No:** compared with other summer days, sales differ by only −9% to +2% | first answer |
| 2 | Public holidays (except Kiel Week) influence sales. | Phelgon | **Yes:** open holidays +42% vs. the same weekday; bread falls, other groups rise | first answer |
| 3 | Sales are lower during school holidays. | *not assigned* | *still open* | open |
| 4 | Cake sales are higher on sunny days. | Britta | **Partly:** yes in autumn (+9%) and winter (+14%), not in spring and summer | first answer |

These are links found in past sales, not yet proven causes. Details from page 2.

## Questions for you

1. How do you plan the baking amounts today? (This is what our forecast has to beat.)
2. What is the average price per product group?
3. What happened on 05.05.2014? (All groups sold about 3× the normal amount after a weekend without sales.)
4. When does the seasonal-bread season start each year?
5. Which is worse for you: baking too little or too much?

<div style="page-break-after: always;"></div>

# Details

## Which data we used

| Data | What it contains | Source |
|---|---|---|
| **Sales** | Turnover per product group and day: bread, rolls, croissants, confectionery, cakes, seasonal bread | Your branch in Kiel (provided by meteolytix via the course) |
| **Weather** | Observed weather per day: temperature, cloud cover, wind, weather type (e.g. rain) | Weather data provided with the course |
| **Kiel Week** | The 9 Kiel Week days of each year | Provided with the course |

All figures are **turnover** (money taken), not pieces.

## Which period is covered

- **Sales:** 01.07.2013 – 31.07.2018, which is **1,819 days with sales**.
- **The shop had no sales on 38 days**, mostly Christmas (25./26.12.), New Year's Day, 1 May and Good Friday. We treat these as closed days, not as days with zero demand.
- **Weather:** every day from 2012 to mid-2019.
- **Kiel Week:** only **5 Kiel Weeks** (2014–2018) fall in the sales period. The same goes for Christmas and the seasonal-bread season (October to January): only 5 cases each. Results for these special periods are therefore less certain.

## What is missing or unusual

**Not in the data. We need these from you or from other sources:**
- **Prices per product group.** Without them we cannot turn turnover into pieces to bake.
- **Public and school holidays.** We add them from official sources.
- **Weather forecasts.** The data only holds the weather as it actually was. When you plan, you only have a forecast, which is less accurate, especially a week ahead. Our results with weather will therefore look somewhat better than they will in practice.
- **How much was left over, or when an item sold out.** The data shows what was sold, not what customers would have bought. On a sell-out day, demand was higher than the sales show.

**Gaps and unusual values in the data:**
- **Confectionery** has no sales on 53 days (2013–2016 only), and **seasonal bread** is only sold from October to January. We treat these as "not on offer".
- **Cloud cover is missing on 12 days.** We filled these from the neighbouring days.
- **On 05.05.2014 all groups sold about 3× the normal amount**, after a weekend with no sales. We assume three days were booked together and left this day out. *Can you confirm what happened?*
- **New Year's Eve:** cake sales are 5–7× a normal day, every year. This is real and is kept.
- **From August 2015 on**, rolls, croissants and cakes sell about 10–15% less than before, and they stay at that lower level.

## First answers in detail

### Hypothesis 1: Are sales higher during Kiel Week?

*Owner: Mercy · Source: `1_DatasetCharacteristics/mercy-kiel-week.ipynb`*

**Comparable days** here means the other days in June, July and August. Kiel Week always falls in late June, when sales are higher anyway, so comparing it with winter days would be unfair.

**Answer: No. During Kiel Week, sales are about the same as on other summer days.**

| Product group | Average daily turnover during Kiel Week compared with other summer days |
|---|---|
| Bread | −2%, could be chance |
| Rolls | +1%, could be chance |
| Croissants | **−9%**, see below |
| Confectionery | −1%, could be chance |
| Cakes | +2%, could be chance |

- **Compared with all other days of the year, Kiel Week looks much stronger** (rolls +35%, croissants +38%). This gap comes from the season, not from Kiel Week: sales are higher in summer in general.
- **Croissants** sold about 9% less during Kiel Week than on other summer days, in 4 of the 5 years.
- **How sure we are:** the data covers only 5 Kiel Weeks (45 days). For bread, rolls, confectionery and cakes the differences are so small that they are most likely chance. For croissants it is a borderline case: the dip may be real, but it could still be chance.
- **What this does not show:** what customers would have bought on days when items sold out. Also, July and August are the main holiday months, so "other summer days" are not a perfect comparison for late June, and this could partly explain the croissant dip. We compared averages only and have not yet separated out weekday or weather.
- **What this means for the forecast:** the season matters much more than Kiel Week. We will check whether marking Kiel Week days adds anything once the season is part of the forecast. Seasonal bread is not on offer in summer and is not affected.

### Hypothesis 2: Do public holidays influence sales?

*Owner: Phelgon · Source: `1_DatasetCharacteristics/Phelgon-public-holidays.ipynb`*

**Comparable days** here means normal days with the **same weekday** in the 4 weeks before and after each holiday (no holidays, no Kiel Week, no 24.12. or 31.12.). This way a holiday on a Monday in May is compared with other Mondays in spring. No public holiday falls in Kiel Week.

**Answer: Yes. On public holidays when the shop is open, total turnover is about 42% higher than on a normal day of the same weekday. But bread goes the other way.**

- **Closed or open:** in the data the shop is closed on **26 of 46** public holidays: always on Christmas Day and Boxing Day, New Year's Day, Good Friday and Reformation Day, and on 4 of 5 Labour Days (1 May). It is open on Easter Monday, Ascension Day, German Unity Day and on 4 of 5 Whit Mondays. You know these closures in advance, so they don't need a forecast.

| Product group | Typical turnover on an open holiday compared with the same weekday | … compared with a normal Sunday |
|---|---|---|
| Bread | **−46%** | −6%, could be chance |
| Rolls | **+64%** | **+12%** |
| Croissants | **+70%** | **+14%** |
| Confectionery | **+70%** | +3%, could be chance |
| Cakes | **+30%** | +10% |

- **A holiday is like "a Sunday plus a bit":** total turnover is about **+11%** above a normal Sunday. Bread and confectionery sell like on a Sunday; rolls, croissants and cakes sell a little more than on a Sunday.
- **The day before a closed holiday** (e.g. the Thursday before Good Friday, or 30 April) sells about **+43%** more than a normal day of the same weekday. 24.12. and 31.12. are not counted here; they are special days of their own.
- **How sure we are:** the higher turnover on open holidays is very unlikely to be chance: it appears on 19 of 20 open holidays, and a second calculation method gives almost the same size (+39%). The per-group differences against the same weekday are clear for every group. The "day before" result rests on only 10 days, so its size is rough.
- **What this does not show:** there are only 20 open holidays in five years, so each single holiday (e.g. Whit Monday) has only 4–5 cases, too few to give it its own figure. The only exception to the rise was German Unity Day 2015, which fell on a Saturday: a holiday on a day that is already a weekend day barely changes anything. As always, the data shows sales, not demand: on sell-out days customers would have bought more. Seasonal bread is not included, because it is almost never on sale on an open holiday.
- **What this means for the forecast:** public holidays clearly matter, and differently for each product group. The team still decides how holidays will enter the forecast.

### Hypothesis 3: Are sales lower during school holidays?

*Owner: not assigned · Source: notebook still to be linked*

*Still open.*

### Hypothesis 4: Are cake sales higher on sunny days?

*Owner: Britta · Source: `1_DatasetCharacteristics/britta-sun.ipynb`*

A **sunny day** here is a day with little or no cloud: at most 2 on the usual 0–8 scale, where 0 = clear sky and 8 = fully overcast. About one day in four is sunny.

**Answer: Yes, in autumn and winter. Not in spring and summer.**

| Season | Typical cake turnover on a sunny day compared with a cloudy day |
|---|---|
| Spring (Mar–May) | +4%, could be chance |
| Summer (Jun–Aug) | −2%, could be chance |
| Autumn (Sep–Nov) | **+9%**, clear |
| Winter (Dec–Feb) | **+14%**, clear |

- Over the whole year the difference is only about **+5%**, because most sunny days fall in spring and summer, when the sun hardly matters for cake sales.
- **How sure we are:** in autumn and winter the difference is very unlikely to be chance. The winter figure rests on only 52 sunny days, so it is the least precise.
- **What this does not show:** that the sun is the *cause*. Sunny days may also fall more often on weekends or holidays, and we have not separated those effects yet. That is the next step.
- **What this means for the forecast:** we will test the weather as an input for the cake forecast, with an effect that can differ by season, and check whether it actually makes the forecast more accurate.
