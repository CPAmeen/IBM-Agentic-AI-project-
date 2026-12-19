# Statistical Analysis Plan — EV Data Insights Dashboard

## Overview

Append statistical analysis cells to the **end of each existing task notebook** (Tasks 2–7).
Each task gets its own dedicated stats section with **individual chart files per test** — no summary charts,
no single combined notebook.

**Goal:** Embed inferential statistics directly alongside the visuals they validate.
**Scope:** Append cells to Tasks 2–7 only. Task 1 is data prep — no stats needed there.
**Key library:** `scipy.stats` (already in `Requirements.txt` via scipy).
**Output:** Each test produces its own `.png` saved into the existing task chart folder.

---

## Approach: Embedding per Task

Each task notebook gets a new markdown cell (`## Statistical Analysis`) followed by one code cell
per test. Each code cell:
1. Runs the test on the same `df` already loaded in the notebook
2. Prints the full result (statistic, p-value, effect size, interpretation line)
3. Saves one individual chart PNG to the task's existing `charts/` subfolder

---

## Data Context

| Column | Type | Notebooks |
|--------|------|-----------|
| `buyer_satisfaction_score` | numeric ordinal (1–5) | Task 2, Task 3 |
| `annual_co2_saved_tons` | numeric continuous | Task 2, Task 3 |
| `ex_showroom_price_inr_lakhs` | numeric continuous, right-skewed | Task 5, Task 7 |
| `battery_capacity_kwh` | numeric continuous | Task 3, Task 6 |
| `driving_range_km` | numeric continuous | Task 6 |
| `petrol_price_per_liter_inr` | numeric continuous | Task 3 |
| `fast_charge_time_hours` | numeric continuous | Task 3 |
| `city_tier` | categorical 3 levels | Task 2, Task 5 |
| `primary_usage` | categorical 4 levels | Task 2, Task 3, Task 7 |
| `buyer_age_group` | categorical 5 levels | Task 2 |
| `annual_income_bracket` | categorical 5 levels | Task 2 |
| `home_charging_available` | binary Yes/No | Task 3 |
| `primary_adoption_driver` | categorical 5 levels | Task 3 |
| `vehicle_category` | categorical 6 levels | Task 4, Task 6 |
| `manufacturer` | categorical 10 levels | Task 4 |
| `state` | categorical 10 levels | Task 5 |
| `year` | numeric/ordinal 2019–2026 | Task 5 |

**Normality note:** Price, battery, and range are non-normal (right-skewed / bimodal from histograms).
Satisfaction is ordinal (1–5). → Non-parametric tests are primary; parametric tests added as comparison.

---

## Sub-Tasks

---

### Sub-Task 1 — Task 2: Target Audience Statistical Analysis

**Intent:** Validate whether satisfaction scores and CO2 savings differ significantly across demographic
groups, and whether city tier is associated with primary usage.

**Notebook:** `task2_target_audience.ipynb` — append cells after the last existing cell.
**Output folder:** `charts/page1_target_audience/statistics/`

**Individual charts to produce (one file per test):**

| Chart filename | Test | Variables |
|---|---|---|
| `t2_stat1_kruskal_satisfaction_city_tier.png` | Kruskal-Wallis H-test | satisfaction × city_tier (3 groups) |
| `t2_stat2_kruskal_satisfaction_age_group.png` | Kruskal-Wallis H-test | satisfaction × age_group (5 groups) |
| `t2_stat3_kruskal_co2_income_bracket.png` | Kruskal-Wallis H-test | CO2 saved × income_bracket (5 groups) |
| `t2_stat4_mannwhitney_pairwise_city_tier.png` | Mann-Whitney U + Bonferroni | pairwise satisfaction: Tier1 vs Tier2 vs Tier3 |
| `t2_stat5_chisquare_tier_vs_usage.png` | Chi-Square + Cramér's V | city_tier × primary_usage |

**What each chart shows:**
- **stat1–3:** Box plot of the numeric variable split by the grouping variable; H-statistic and p-value annotated in the title; significance stars (ns / * / ** / ***) on each group
- **stat4:** Heatmap grid of pairwise p-values (Bonferroni-adjusted) for all city tier pairs; cells coloured by significance level
- **stat5:** Annotated heatmap of the contingency table (observed counts + residuals); chi2, p, Cramér's V in title

**Todo List:**
1. Add markdown cell: `## Statistical Analysis — Task 2: Target Audience`
2. Add imports cell: `from scipy import stats; import itertools`
3. `stat1`: group satisfaction by city_tier → `kruskal(*groups)` → box plot → annotate H, p, η² → save
4. `stat2`: group satisfaction by buyer_age_group → `kruskal(*groups)` → box plot → save
5. `stat3`: group CO2 by income_bracket → `kruskal(*groups)` → box plot → save
6. `stat4`: all pairs in city_tier → `mannwhitneyu` → Bonferroni adjust → p-value heatmap → save
7. `stat5`: contingency city_tier × primary_usage → `chi2_contingency` → Cramér's V → heatmap → save

**Relevant Context:** `df` already loaded with cols `city_tier`, `buyer_age_group`, `annual_income_bracket`, `primary_usage`, `buyer_satisfaction_score`, `annual_co2_saved_tons`

**Status:** `[x] done`

---

### Sub-Task 2 — Task 3: Motivation to Buy Statistical Analysis

**Intent:** Quantify whether petrol price correlates with battery adoption, whether home charging access
changes satisfaction, and whether adoption drivers produce different satisfaction levels.

**Notebook:** `task3_motivation_to_buy.ipynb` — append cells after last existing cell.
**Output folder:** `charts/page2_motivation_to_buy/statistics/`

**Individual charts to produce:**

| Chart filename | Test | Variables |
|---|---|---|
| `t3_stat1_spearman_petrol_vs_battery.png` | Spearman correlation | petrol_price × battery_capacity |
| `t3_stat2_spearman_fastcharge_vs_satisfaction.png` | Spearman correlation | fast_charge_time × buyer_satisfaction |
| `t3_stat3_mannwhitney_home_charging_satisfaction.png` | Mann-Whitney U test | satisfaction: home_charging Yes vs No |
| `t3_stat4_kruskal_adoption_driver_satisfaction.png` | Kruskal-Wallis H-test | satisfaction × primary_adoption_driver (5 groups) |
| `t3_stat5_mannwhitney_pairwise_adoption_driver.png` | Mann-Whitney U + Bonferroni | pairwise satisfaction across all adoption driver pairs |
| `t3_stat6_chisquare_homecharging_vs_driver.png` | Chi-Square + Cramér's V | home_charging_available × primary_adoption_driver |

**What each chart shows:**
- **stat1–2:** Scatter plot with Spearman regression line; ρ (rho) and p-value annotated
- **stat3:** Side-by-side violin/box plots (Yes vs No); U-statistic, p-value, effect size r annotated
- **stat4:** Box plot of satisfaction split by adoption driver; H and p annotated
- **stat5:** Pairwise p-value heatmap (Bonferroni-adjusted) for all adoption driver pairs
- **stat6:** Contingency heatmap (standardised residuals); chi2, p, Cramér's V in title

**Todo List:**
1. Add markdown header cell
2. Add imports if not already present
3. `stat1`: scatter petrol × battery → `spearmanr` → annotate ρ, p → save
4. `stat2`: scatter fast_charge × satisfaction → `spearmanr` → annotate ρ, p → save
5. `stat3`: split by home_charging → `mannwhitneyu` → violin + box → annotate U, p, r → save
6. `stat4`: group satisfaction by adoption_driver → `kruskal` → box plot → annotate H, p, η² → save
7. `stat5`: all pairs of adoption drivers → `mannwhitneyu` + Bonferroni → p-value heatmap → save
8. `stat6`: contingency home_charging × adoption_driver → `chi2_contingency` → Cramér's V → heatmap → save

**Relevant Context:** `df` already has cols `home_charging_available`, `primary_adoption_driver`, `petrol_price_per_liter_inr`, `fast_charge_time_hours`, `battery_capacity_kwh`, `buyer_satisfaction_score`, `primary_usage`

**Status:** `[x] done`

---

### Sub-Task 3 — Task 4: Vehicle Analysis Statistical Analysis

**Intent:** Test whether price, range, and battery capacity differ significantly across vehicle
categories and manufacturers; test whether manufacturer and category are associated.

**Notebook:** `task4_vehicle_analysis.ipynb` — append cells after last existing cell.
**Output folder:** `charts/page3_vehicle_analysis/statistics/`

**Individual charts to produce:**

| Chart filename | Test | Variables |
|---|---|---|
| `t4_stat1_kruskal_price_vehicle_category.png` | Kruskal-Wallis H-test | price × vehicle_category (6 groups) |
| `t4_stat2_kruskal_range_vehicle_category.png` | Kruskal-Wallis H-test | driving_range × vehicle_category |
| `t4_stat3_kruskal_price_manufacturer.png` | Kruskal-Wallis H-test | price × manufacturer (10 groups) |
| `t4_stat4_levene_ftest_price_variance.png` | Levene F-test | equality of price variance across vehicle_category |
| `t4_stat5_mannwhitney_pairwise_category_price.png` | Mann-Whitney U + Bonferroni | pairwise price comparison across all 6 category pairs |
| `t4_stat6_chisquare_manufacturer_vs_category.png` | Chi-Square + Cramér's V | manufacturer × vehicle_category |

**What each chart shows:**
- **stat1–3:** Box plot of numeric var by grouping; H, p, η² in title
- **stat4:** Bar chart of within-group price variance per category; F-statistic and p from Levene annotated
- **stat5:** 6×6 heatmap of pairwise Bonferroni-adjusted p-values for vehicle category price pairs
- **stat6:** Contingency heatmap of manufacturer × category; chi2, p, Cramér's V annotated

**Todo List:**
1. Add markdown header cell
2. `stat1`: group price by vehicle_category → `kruskal` → box plot → η² → save
3. `stat2`: group range by vehicle_category → `kruskal` → box plot → save
4. `stat3`: group price by manufacturer → `kruskal` → box plot → save
5. `stat4`: `levene(*price_groups_by_category)` → bar chart of group variances + F, p annotation → save
6. `stat5`: all pairs of vehicle_category → `mannwhitneyu` + Bonferroni → 6×6 heatmap → save
7. `stat6`: contingency manufacturer × vehicle_category → `chi2_contingency` → Cramér's V → heatmap → save

**Relevant Context:** `df` has cols `manufacturer`, `vehicle_category`, `battery_capacity_kwh`, `driving_range_km`, `ex_showroom_price_inr_lakhs`

**Status:** `[x] done`

---

### Sub-Task 4 — Task 5: Market Trends Statistical Analysis

**Intent:** Test whether the year-on-year sales growth is statistically significant, whether price trends
over time are real, and whether price differs across states and city tiers.

**Notebook:** `task5_market_trends.ipynb` — append cells after last existing cell.
**Output folder:** `charts/page4_market_trends/statistics/`

**Individual charts to produce:**

| Chart filename | Test | Variables |
|---|---|---|
| `t5_stat1_spearman_year_vs_sales.png` | Spearman correlation | year vs yearly_sales_volume |
| `t5_stat2_linreg_year_vs_price.png` | Linear regression (OLS) | year → avg_ex_showroom_price |
| `t5_stat3_ttest_price_vs_reference.png` | One-sample T-test | mean price vs reference value Rs.6L |
| `t5_stat4_kruskal_price_by_state.png` | Kruskal-Wallis H-test | price × state (10 groups) |
| `t5_stat5_kruskal_price_by_city_tier.png` | Kruskal-Wallis H-test | price × city_tier (3 groups) |
| `t5_stat6_mannwhitney_pairwise_city_tier.png` | Mann-Whitney U + Bonferroni | pairwise price: Tier1 vs Tier2 vs Tier3 |

**What each chart shows:**
- **stat1:** Scatter of (year, yearly_sales_count) with Spearman ρ and p annotated
- **stat2:** Scatter of (year, avg_price) with OLS regression line; slope, R², p annotated
- **stat3:** Distribution of prices (histogram + KDE) with reference line at Rs. 6L; t-statistic and p annotated
- **stat4:** Box plot of price by state; H, p, η² in title
- **stat5:** Box plot of price by city_tier; H, p, η² in title
- **stat6:** 3×3 p-value heatmap for all tier pairs (Bonferroni-adjusted)

**Todo List:**
1. Add markdown header cell
2. `stat1`: aggregate year → count → `spearmanr(years, counts)` → scatter → annotate → save
3. `stat2`: aggregate year → mean_price → `linregress` → scatter + regression line → slope, R², p → save
4. `stat3`: `ttest_1samp(all_prices, 6.0)` → histogram → reference line → t, p annotation → save
5. `stat4`: group price by state → `kruskal` → box plot → η² → save
6. `stat5`: group price by city_tier → `kruskal` → box plot → η² → save
7. `stat6`: pairs of city_tier → `mannwhitneyu` + Bonferroni → 3×3 heatmap → save

**Relevant Context:** `df` has cols `year`, `state`, `city_tier`, `ex_showroom_price_inr_lakhs`

**Status:** `[x] done`

---

### Sub-Task 5 — Task 6: Battery & Range vs. Sales Statistical Analysis

**Intent:** Statistically confirm the battery–range relationship, test whether sales concentrate in
specific spec tiers, and whether vehicle category predicts battery tier.

**Notebook:** `task6_battery_range_vs_sales.ipynb` — append cells after last existing cell.
**Output folder:** `charts/task6_battery_range_sales/statistics/`

**Individual charts to produce:**

| Chart filename | Test | Variables |
|---|---|---|
| `t6_stat1_pearson_spearman_battery_range.png` | Pearson + Spearman correlation | battery_capacity × driving_range |
| `t6_stat2_spearman_batbin_vs_sales.png` | Spearman correlation | battery_bin_midpoint vs bin_sales_count |
| `t6_stat3_spearman_rngbin_vs_sales.png` | Spearman correlation | range_bin_midpoint vs bin_sales_count |
| `t6_stat4_kruskal_range_by_category.png` | Kruskal-Wallis H-test | driving_range × vehicle_category (6 groups) |
| `t6_stat5_kruskal_battery_by_category.png` | Kruskal-Wallis H-test | battery_capacity × vehicle_category |
| `t6_stat6_chisquare_batterybin_vs_category.png` | Chi-Square + Cramér's V | battery_bin × vehicle_category |
| `t6_stat7_mannwhitney_highsales_vs_lowsales_battery.png` | Mann-Whitney U test | battery capacity: high-sales bins vs low-sales bins |

**What each chart shows:**
- **stat1:** Scatter battery vs range, colour = vehicle_category; Pearson r and Spearman ρ annotated
- **stat2–3:** Bar chart of sales per bin with Spearman ρ trend line; ρ and p annotated
- **stat4–5:** Box plot of range/battery by vehicle_category; H, p, η² annotated
- **stat6:** Contingency heatmap battery_bin × vehicle_category; chi2, Cramér's V annotated
- **stat7:** Split violin/box comparing battery in high-sales vs low-sales bins; U, p, r annotated

**Todo List:**
1. Add markdown header cell; recreate same `bat_bin` and `rng_bin` as Task 6 (same cut points)
2. `stat1`: scatter battery × range coloured by category → `pearsonr` + `spearmanr` → annotate → save
3. `stat2`: bin midpoints vs sales counts → `spearmanr` → bar + trend line → annotate → save
4. `stat3`: same for range bins → `spearmanr` → save
5. `stat4`: group range by vehicle_category → `kruskal` → box plot → save
6. `stat5`: group battery by vehicle_category → `kruskal` → box plot → save
7. `stat6`: contingency bat_bin × vehicle_category → `chi2_contingency` → Cramér's V → heatmap → save
8. `stat7`: high-sales bins (top 2) vs low-sales bins (bottom 2) battery values → `mannwhitneyu` → violin → save

**Relevant Context:** `df` has cols `vehicle_category`, `battery_capacity_kwh`, `driving_range_km`; bat_bin and rng_bin cut points are `[0,5,15,30,55,100]` and `[0,150,250,350,500,800]`

**Status:** `[x] done`

---

### Sub-Task 6 — Task 7: Price vs. Primary Usage Statistical Analysis

**Intent:** Formally confirm that price distributions differ across usage types and that price-tier
membership is non-randomly associated with usage type.

**Notebook:** `task7_price_vs_primary_usage.ipynb` — append cells after last existing cell.
**Output folder:** `charts/task7_price_vs_usage/statistics/`

**Individual charts to produce:**

| Chart filename | Test | Variables |
|---|---|---|
| `t7_stat1_anova_price_by_usage.png` | One-way ANOVA (F-test) | price × primary_usage (4 groups) — parametric |
| `t7_stat2_kruskal_price_by_usage.png` | Kruskal-Wallis H-test | price × primary_usage — non-parametric primary |
| `t7_stat3_mannwhitney_pairwise_usage.png` | Mann-Whitney U + Bonferroni | all 6 pairwise price comparisons across usage types |
| `t7_stat4_chisquare_pricebin_vs_usage.png` | Chi-Square + Cramér's V | price_bin × primary_usage |
| `t7_stat5_effectsize_summary.png` | Effect size comparison chart | η² (Kruskal) and Cramér's V side by side |

**What each chart shows:**
- **stat1:** Bar chart of group means with error bars (±1 SD); F-statistic and p in title
- **stat2:** Box plot of price by usage type; H, p, η² annotated; significance stars above each group
- **stat3:** 4×4 pairwise p-value heatmap (Bonferroni-adjusted) for all usage type pairs; colour = significance tier
- **stat4:** Contingency heatmap price_bin × primary_usage (standardised residuals); chi2, p, Cramér's V in title
- **stat5:** Horizontal bar chart comparing effect sizes: η² from Kruskal-Wallis and Cramér's V from Chi-Square; reference lines at 0.01 (small), 0.06 (medium), 0.14 (large)

**Todo List:**
1. Add markdown header cell; recreate same price bins as Task 7 (cut points `[0,2,5,10,20,50]`)
2. `stat1`: group price by usage → `f_oneway(*groups)` → bar chart means ± SD → F, p → save
3. `stat2`: `kruskal(*groups)` → compute η² = (H − k + 1) / (n − k) → box plot → annotate → save
4. `stat3`: all 6 pairs → `mannwhitneyu` → Bonferroni: multiply p by 6 → 4×4 heatmap → save
5. `stat4`: contingency price_bin × usage → `chi2_contingency` → standardised residuals → Cramér's V → heatmap → save
6. `stat5`: collect η² and Cramér's V from prior steps → horizontal bar chart → effect size reference lines → save

**Relevant Context:** `df` has cols `primary_usage`, `ex_showroom_price_inr_lakhs`; price bins `[0,2,5,10,20,50]`; usage order `['Daily Commute', 'Commercial/Delivery', 'Family/City', 'Long Distance']`

**Status:** `[x] done`

---

## Statistical Methods Quick Reference

| Method | Use Case | Scipy Function | Effect Size |
|--------|----------|---------------|-------------|
| Shapiro-Wilk | Normality check | `stats.shapiro` | — |
| Spearman ρ | Monotonic correlation (non-normal) | `stats.spearmanr` | ρ itself |
| Pearson r | Linear correlation (normal) | `stats.pearsonr` | r itself |
| Kruskal-Wallis H | Compare 3+ groups (non-normal) | `stats.kruskal` | η² |
| One-way ANOVA F | Compare 3+ group means (normal) | `stats.f_oneway` | η² |
| Mann-Whitney U | Compare 2 groups (non-normal) | `stats.mannwhitneyu` | r = Z/√N |
| Independent T-test | Compare 2 group means (normal) | `stats.ttest_ind` | Cohen's d |
| One-sample T-test | Compare mean to reference | `stats.ttest_1samp` | Cohen's d |
| Levene F-test | Equality of variances | `stats.levene` | — |
| Chi-Square | Independence of 2 categorical vars | `stats.chi2_contingency` | Cramér's V |
| Linear regression | Trend / slope over time | `stats.linregress` | R² |
| Bonferroni correction | Multiple comparisons | p_adj = p × n_pairs | — |

---

## Final Output Map

Each task folder keeps its analytics charts at the **root level** (unchanged).
Statistical charts go into a `statistics/` **subfolder** inside each task folder.

```
charts/
  page1_target_audience/              <- analytics charts (existing, unchanged)
    chart1_city_tier.png
    chart2_age_group.png
    ...
    statistics/                       <- NEW: stat charts for Task 2
      stat1_kruskal_satisfaction_city_tier.png
      stat2_kruskal_satisfaction_age_group.png
      stat3_kruskal_co2_income_bracket.png
      stat4_mannwhitney_pairwise_city_tier.png
      stat5_chisquare_tier_vs_usage.png

  page2_motivation_to_buy/            <- analytics charts (existing, unchanged)
    chart1_home_charging.png
    ...
    statistics/                       <- NEW: stat charts for Task 3
      stat1_spearman_petrol_vs_battery.png
      stat2_spearman_fastcharge_vs_satisfaction.png
      stat3_mannwhitney_home_charging_satisfaction.png
      stat4_kruskal_adoption_driver_satisfaction.png
      stat5_mannwhitney_pairwise_adoption_driver.png
      stat6_chisquare_homecharging_vs_driver.png

  page3_vehicle_analysis/             <- analytics charts (existing, unchanged)
    chart1_manufacturer.png
    ...
    statistics/                       <- NEW: stat charts for Task 4
      stat1_kruskal_price_vehicle_category.png
      stat2_kruskal_range_vehicle_category.png
      stat3_kruskal_price_manufacturer.png
      stat4_levene_ftest_price_variance.png
      stat5_mannwhitney_pairwise_category_price.png
      stat6_chisquare_manufacturer_vs_category.png

  page4_market_trends/                <- analytics charts (existing, unchanged)
    chart1_year_sales_price.png
    ...
    statistics/                       <- NEW: stat charts for Task 5
      stat1_spearman_year_vs_sales.png
      stat2_linreg_year_vs_price.png
      stat3_ttest_price_vs_reference.png
      stat4_kruskal_price_by_state.png
      stat5_kruskal_price_by_city_tier.png
      stat6_mannwhitney_pairwise_city_tier.png

  task6_battery_range_sales/          <- analytics charts (existing, unchanged)
    chart1_battery_capacity_sales.png
    ...
    statistics/                       <- NEW: stat charts for Task 6
      stat1_pearson_spearman_battery_range.png
      stat2_spearman_batbin_vs_sales.png
      stat3_spearman_rngbin_vs_sales.png
      stat4_kruskal_range_by_category.png
      stat5_kruskal_battery_by_category.png
      stat6_chisquare_batterybin_vs_category.png
      stat7_mannwhitney_highsales_vs_lowsales_battery.png

  task7_price_vs_usage/               <- analytics charts (existing, unchanged)
    chart1_price_distribution_sales.png
    ...
    statistics/                       <- NEW: stat charts for Task 7
      stat1_anova_price_by_usage.png
      stat2_kruskal_price_by_usage.png
      stat3_mannwhitney_pairwise_usage.png
      stat4_chisquare_pricebin_vs_usage.png
      stat5_effectsize_summary.png

Total new charts: 30 (one statistics/ subfolder per task, 6 subfolders total)
```

**Implementation note:** Each task's stats section defines its own
`STAT_DIR = 'charts/<task_folder>/statistics'` and calls
`os.makedirs(STAT_DIR, exist_ok=True)` before saving. No prefixes needed
on filenames since each subfolder already scopes them to their task.
