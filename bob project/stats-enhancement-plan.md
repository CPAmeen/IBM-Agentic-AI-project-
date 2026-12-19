# Statistics Tab Enhancement Plan

## Overview

Enhance every Statistics tab chart in `task8_dashboard.py` across all 6 pages (T2–T7) with four additions per chart:

1. **Remove star system** — replace `sig_star(p)` output (★★★ / ★★ / ★ / ns) with the plain exact p-value formatted as `p = 0.0032` or `p < 0.0001`
2. **Exact p-values** — show the precise computed p-value in chart titles and narrative text (e.g. `p = 0.0014` instead of `★★ (p < 0.01)`)
3. **Null and alternative hypothesis** — add H₀ / H₁ statements specific to each chart's test and data columns
4. **Why this chart for this data** — add a plain-English explanation of why this specific statistical method was chosen for these specific variables

### Approach

- Replace the `sig_star(p)` helper with a new `fmt_p(p)` helper that returns exact p-values as a string
- Keep `sig_color(p)` unchanged (still used for box plot colouring)
- Update all 30 `narrative_card()` calls: the `what_it_means` argument gets H₀/H₁ + why-this-test; the narrative text gets exact p-value
- Chart **titles** that currently contain `{sig_star(p)}` will be updated to `{fmt_p(p)}`
- The pairwise heatmap **cell annotations** currently show `sig_star(v).split()[0]` (the star) — replace with the numeric p-value already shown in the cell, so annotations just show the number (no stars)
- No structural layout changes — only text content changes inside existing `narrative_card()` calls and chart titles

---

## Sub-Task 1 — Add `fmt_p()` helper and remove `sig_star()` from titles

**Intent:** Create a `fmt_p(p)` function that formats p-values precisely, and wire it into all chart titles that currently use `sig_star(p)`.

**Expected Outcomes:**
- `fmt_p(p)` returns strings like `"p = 0.0032"` for p ≥ 0.0001, or `"p < 0.0001"` for very small p
- All chart `title=` strings that contain `{sig_star(p)}` now show `{fmt_p(p)}` instead
- `sig_star()` function is removed from the file (no longer used anywhere)

**Todo List:**
- [ ] Add `fmt_p(p)` helper below `sig_color()` in the helpers section (line ~54): `return f"p < 0.0001" if p < 0.0001 else f"p = {p:.4f}"`
- [ ] Replace every `{sig_star(p)}` / `{sig_star(p1)}` etc. in chart `title=` strings with `{fmt_p(p)}` equivalents — there are ~20 occurrences across T2–T7
- [ ] Remove the `sig_star()` function definition (lines 43–47)
- [ ] Verify no remaining references to `sig_star` exist in the file

**Relevant Context:**
- `sig_star()` defined at line 43
- Used in titles across: T2 lines ~205, 229, 250, 285, 315; T3 lines ~431, 450, 471, 493, 528, 555; T4 lines ~658, 680, 699, 735, 763; T5 lines ~869, 892, 913, 935, 956; T6 lines ~1078, 1103, 1125, 1148, 1176, 1208; T7 lines ~1341, 1365, 1426
- Also used inside pairwise heatmap annotation text as `sig_star(v).split()[0]` — replace that with an empty string or just show the numeric value

**Status:** [x] done

---

## Sub-Task 2 — Update T2 (Target Audience) stat narratives

**Intent:** Update all 5 stat chart `narrative_card()` calls in `build_t2_statistics()` to include exact p-values, H₀/H₁, and test-choice rationale.

**Expected Outcomes:** Each of the 5 cards has:
- Exact p-value in the `what_it_means` text
- H₀ and H₁ clearly stated
- A sentence explaining why this test was chosen

**Todo List:**
- [ ] **stat1 — Kruskal-Wallis: Satisfaction × City Tier**
  - H₀: The distribution of buyer satisfaction scores is the same across all city tiers
  - H₁: At least one city tier has a significantly different satisfaction distribution
  - Why: Kruskal-Wallis is used because satisfaction scores are ordinal/non-normal, and we have 3 independent groups (Tier 1, 2, 3) — a non-parametric one-way test is appropriate
- [ ] **stat2 — Kruskal-Wallis: Satisfaction × Age Group**
  - H₀: Buyer satisfaction scores do not differ across age groups
  - H₁: At least one age group has a significantly different satisfaction level
  - Why: Same reasoning — ordinal satisfaction across 5 unordered groups, non-parametric test preferred
- [ ] **stat3 — Kruskal-Wallis: CO2 Saved × Income Bracket**
  - H₀: Annual CO2 savings are equal across all income brackets
  - H₁: At least one income bracket shows significantly different CO2 savings
  - Why: CO2 savings are continuous but likely skewed by vehicle type; Kruskal-Wallis handles non-normal distributions across 5 ordered income groups
- [ ] **stat4 — Pairwise Mann-Whitney U: City Tier Satisfaction**
  - H₀ (per pair): The satisfaction distributions of these two city tiers are identical
  - H₁ (per pair): The two city tiers have significantly different satisfaction distributions
  - Why: After Kruskal-Wallis flags an overall difference, Mann-Whitney U pinpoints which specific pairs differ; Bonferroni correction controls family-wise error across 3 pairs
- [ ] **stat5 — Chi-Square: City Tier × Primary Usage**
  - H₀: City tier and primary EV usage type are independent (no association)
  - H₁: City tier and primary usage are associated — where you live influences how you use your EV
  - Why: Chi-Square is the standard test for independence between two categorical variables; both city tier and usage are nominal categories

**Relevant Context:** `build_t2_statistics()` lines 191–326

**Status:** [x] done

---

## Sub-Task 3 — Update T3 (Motivation to Buy) stat narratives

**Intent:** Update all 6 stat chart `narrative_card()` calls in `build_t3_statistics()`.

**Todo List:**
- [ ] **stat1 — Spearman: Petrol Price × Battery Capacity**
  - H₀: There is no monotonic relationship between petrol price and battery capacity chosen
  - H₁: Higher petrol prices are associated with buyers choosing larger battery EVs
  - Why: Spearman is used (not Pearson) because both variables may not be normally distributed, and we care about monotonic rank-order relationship, not strictly linear
- [ ] **stat2 — Spearman: Fast Charge Time × Satisfaction**
  - H₀: There is no monotonic relationship between charging time and buyer satisfaction
  - H₁: Longer charging times are associated with lower buyer satisfaction
  - Why: Satisfaction is ordinal; Spearman handles both variables without assuming normality
- [ ] **stat3 — Mann-Whitney U: Satisfaction — Home Charging Yes vs No**
  - H₀: Buyer satisfaction is the same whether or not the buyer has home charging
  - H₁: Buyers with home charging have significantly different satisfaction than those without
  - Why: Mann-Whitney U compares two independent groups on an ordinal outcome (satisfaction) without assuming normality — the binary home-charging split creates exactly two groups
- [ ] **stat4 — Kruskal-Wallis: Satisfaction × Adoption Driver**
  - H₀: Buyer satisfaction does not differ across the five adoption driver groups
  - H₁: At least one adoption driver group has a significantly different satisfaction level
  - Why: Five categorical groups, ordinal outcome, non-normal distribution — Kruskal-Wallis is the correct non-parametric omnibus test
- [ ] **stat5 — Pairwise Mann-Whitney: Adoption Driver Satisfaction**
  - H₀ (per pair): These two adoption driver groups have the same satisfaction distribution
  - H₁ (per pair): These two groups differ significantly in satisfaction
  - Why: Post-hoc pairwise test after Kruskal-Wallis; Bonferroni correction applied to control error rate across all pairs
- [ ] **stat6 — Chi-Square: Home Charging × Adoption Driver**
  - H₀: Home charging availability and primary adoption driver are independent
  - H₁: Buyers with certain adoption drivers are more likely to have home charging
  - Why: Both variables are categorical (binary × 5-level nominal); Chi-Square tests independence between two categorical distributions

**Relevant Context:** `build_t3_statistics()` lines 418–564

**Status:** [x] done


---

## Sub-Task 4 — Update T4 (Vehicle Analysis) stat narratives

**Intent:** Update all 5 stat chart `narrative_card()` calls in `build_t4_statistics()`.

**Todo List:**
- [x] **stat1 — Kruskal-Wallis: Price × Vehicle Category**
  - H₀: EV prices are the same across all vehicle categories
  - H₁: At least one vehicle category has a significantly different price distribution
  - Why: Price is right-skewed across 6 categories of very different sizes; Kruskal-Wallis is robust to these violations
- [x] **stat2 — Kruskal-Wallis: Driving Range × Vehicle Category**
  - H₀: Driving range does not differ across vehicle categories
  - H₁: At least one vehicle category has a significantly different driving range distribution
  - Why: Range is continuous but highly non-normal across categories (2-wheelers cluster near 0–150 km, SUVs near 300–600 km); Kruskal-Wallis handles this without normality assumptions
- [x] **stat3 — Levene F-test: Price Variance Across Categories**
  - H₀: The variance of EV prices is equal across all vehicle categories (homoscedasticity)
  - H₁: At least one vehicle category has a significantly different price variance
  - Why: Levene's test specifically tests equality of variance (not means); this is used here because we want to understand how spread out prices are within each segment, not just the central tendency
- [x] **stat4 — Pairwise Mann-Whitney: Vehicle Category Price Comparison**
  - H₀ (per pair): These two vehicle categories have the same price distribution
  - H₁ (per pair): These two categories have significantly different price distributions
  - Why: Follow-up to Kruskal-Wallis; non-parametric pairwise comparison with Bonferroni correction to identify which specific category pairs differ
- [x] **stat5 — Chi-Square: Manufacturer × Vehicle Category**
  - H₀: Manufacturer and vehicle category are independent — each manufacturer makes all categories equally
  - H₁: Certain manufacturers are significantly associated with specific vehicle categories
  - Why: Both variables are categorical (nominal); Chi-Square + Cramér's V measures both existence and strength of association between manufacturer identity and product category

**Relevant Context:** `build_t4_statistics()` lines 643–776

**Status:** [x] done

---

## Sub-Task 5 — Update T5 (Market Trends) stat narratives

**Intent:** Update all 5 stat chart `narrative_card()` calls in `build_t5_statistics()`.

**Todo List:**
- [ ] **stat1 — Spearman: Year × Sales Volume**
  - H₀: There is no monotonic trend in EV sales over years
  - H₁: EV sales have a statistically significant monotonic increase over time
  - Why: Only 7–8 data points (one per year); Spearman is preferred over Pearson for small samples and to test monotonic rank-order growth regardless of linearity
- [ ] **stat2 — OLS Regression: Year × Average Price**
  - H₀: There is no linear relationship between year and average EV price (slope = 0)
  - H₁: Average EV price has a statistically significant linear trend over time
  - Why: OLS regression quantifies the rate of price change per year (slope) and tests whether that slope is significantly different from zero — Spearman only gives direction, regression gives magnitude
- [ ] **stat3 — One-Sample T-test: Mean Price vs ₹6L Reference**
  - H₀: The mean EV price in the dataset equals ₹6 Lakhs
  - H₁: The mean EV price is significantly different from ₹6 Lakhs
  - Why: One-sample T-test is the appropriate test when comparing a sample mean against a known fixed reference value (not comparing two groups)
- [ ] **stat4 — Kruskal-Wallis: Price × State**
  - H₀: EV prices do not significantly differ across states
  - H₁: At least one state has a significantly different EV price distribution
  - Why: Price is non-normal and varies by vehicle mix per state; Kruskal-Wallis tests for differences across 10 state groups without normality requirements
- [ ] **stat5 — Kruskal-Wallis: Price × City Tier**
  - H₀: EV prices are the same across Tier 1, Tier 2, and Tier 3 cities
  - H₁: At least one city tier shows a significantly different price distribution
  - Why: Three city-tier groups, continuous skewed outcome (price) — Kruskal-Wallis is preferred over one-way ANOVA due to non-normality of price data

**Relevant Context:** `build_t5_statistics()` lines 858–964

**Status:** [x] done

---

## Sub-Task 6 — Update T6 (Battery & Range) stat narratives

**Intent:** Update all 7 stat chart `narrative_card()` calls in `build_t6_statistics()`.

**Todo List:**
- [ ] **stat1 — Pearson + Spearman: Battery × Range**
  - H₀: There is no linear (Pearson) or monotonic (Spearman) relationship between battery capacity and driving range
  - H₁: Battery capacity and driving range are significantly correlated
  - Why: Both Pearson and Spearman are reported together — Pearson measures linear correlation, Spearman measures monotonic rank-order correlation; reporting both provides a complete picture when the relationship might be non-linear at extremes
- [ ] **stat2 — Spearman: Battery Bin Midpoint × Sales Count**
  - H₀: There is no monotonic relationship between battery bin size and number of units sold
  - H₁: Larger battery bins are associated with monotonically more (or fewer) sales
  - Why: Only 5 data points (one per bin); Spearman rank correlation is appropriate for small samples with ordinal bin ordering
- [ ] **stat3 — Spearman: Range Bin Midpoint × Sales Count**
  - H₀: There is no monotonic relationship between driving range bin and units sold
  - H₁: Longer-range bins are associated with significantly different sales volumes
  - Why: Same reasoning as stat2 — 5 ordinal bins, rank correlation appropriate
- [ ] **stat4 — Kruskal-Wallis: Driving Range × Vehicle Category**
  - H₀: Driving range does not differ across vehicle categories
  - H₁: At least one vehicle category has a significantly different driving range
  - Why: Range is right-skewed across 6 vehicle categories of very unequal sizes; Kruskal-Wallis is non-parametric and robust to these conditions
- [ ] **stat5 — Chi-Square: Battery Bin × Vehicle Category**
  - H₀: Battery bin and vehicle category are independent
  - H₁: Certain vehicle categories are strongly associated with specific battery size ranges
  - Why: Both variables are categorical/ordinal; Chi-Square tests whether the observed battery-category combinations differ significantly from what random distribution would predict
- [ ] **stat6 — Mann-Whitney U: High-Sales vs Low-Sales Battery Bins**
  - H₀: Battery capacity values are the same in high-sales and low-sales battery bins
  - H₁: High-sales battery bins contain significantly different battery capacities than low-sales bins
  - Why: Comparing two independent groups (high-sales bins vs low-sales bins) on a continuous measure; Mann-Whitney U is used because battery capacity within bins may not be normally distributed

**Relevant Context:** `build_t6_statistics()` lines 1063–1219

**Status:** [x] done

---

## Sub-Task 7 — Update T7 (Price vs Usage) stat narratives

**Intent:** Update all 5 stat chart `narrative_card()` calls in `build_t7_statistics()`.

**Todo List:**
- [ ] **stat1 — One-Way ANOVA: Price × Primary Usage**
  - H₀: The mean EV price is equal across all primary usage groups
  - H₁: At least one primary usage group has a significantly different mean EV price
  - Why: ANOVA tests equality of means across multiple groups; it is included here as a parametric reference alongside Kruskal-Wallis to show both parametric and non-parametric results agree
- [ ] **stat2 — Kruskal-Wallis: Price × Primary Usage**
  - H₀: The distribution of EV prices is the same across all primary usage groups
  - H₁: At least one usage group has a significantly different price distribution
  - Why: Prices are right-skewed (many cheap 2-wheelers, few expensive SUVs); Kruskal-Wallis is the more reliable test here and does not assume normally distributed prices within each group
- [ ] **stat3 — Pairwise Mann-Whitney: Usage Type Price Comparison**
  - H₀ (per pair): These two usage groups pay the same prices for EVs
  - H₁ (per pair): These two usage groups pay significantly different prices
  - Why: Post-hoc follow-up to Kruskal-Wallis; identifies which specific usage pairs drive the overall significance; Bonferroni correction applied across 6 pairs
- [ ] **stat4 — Chi-Square: Price Bin × Primary Usage**
  - H₀: Price tier (bin) and primary usage type are independent
  - H₁: Certain usage types are significantly over- or under-represented in specific price tiers
  - Why: Both variables are categorical; Chi-Square tests independence; Cramér's V quantifies effect size; standardised residuals pinpoint the exact cells that deviate most from independence
- [ ] **stat5 — Effect Size Summary**
  - H₀: Primary usage has no meaningful practical effect on EV price (effect sizes near 0)
  - H₁: Primary usage explains a meaningful proportion of price variance
  - Why: This chart is not a significance test but a visual summary of effect sizes (η² and Cramér's V) from the tests above — it answers "how big is the effect?" rather than "is it real?", which is crucial for practical interpretation beyond p-values

**Relevant Context:** `build_t7_statistics()` lines 1324–1472

**Status:** [x] done

---

## Implementation Notes

- All changes are in `task8_dashboard.py` only
- The `narrative_card()` function signature stays unchanged — only the string arguments passed to it change
- For pairwise heatmap annotations: the `sig_star(v).split()[0]` pattern is removed — cells show only the numeric p-value as `{v:.3f}` (no stars, no text labels)
- H₀/H₁ statements use formal notation: **H₀:** and **H₁:** labels; placed in the `what_it_means` argument (the green 🔬 box), prepended before the existing interpretation text
- "Why this chart" goes at the end of the `what_it_means` block as a final sentence starting with "**Why this test:**"
- Exact p-values replace `{sig_star(p)}` in both `narrative_text` (blue 📊 box) and `what_it_means` (green 🔬 box)

