# Task 8 — Interactive Web Dashboard Plan

## Overview

Build a **localhost Plotly Dash web app** (`task8_dashboard.py`) that presents all
EV analytics and statistics as interactive charts inside a polished multi-page dashboard.

**Goal:** A single `python task8_dashboard.py` command launches the app at
`http://127.0.0.1:8050` — no server deployment required.

**Key design decisions:**
- **Plotly Dash** for interactivity (pure Python, no JS needed, works on localhost)
- **State filter** at the top — "All States" dropdown + individual states; every chart
  on every page responds to it
- **Tasks 2–7 each get a page** with **two tabs: Analytics | Statistics**
- **Data narrative** below every chart — plain-English explanation aimed at a
  non-technical reader; stat charts get extra "What does this mean?" callout boxes
- `plotly` and `dash` added to `Requirements.txt` (not currently listed)

---

## Technology Stack

| Component | Library | Reason |
|---|---|---|
| Web framework | `dash` (Plotly Dash) | Pure Python, localhost, reactive |
| Charts | `plotly.express` + `plotly.graph_objects` | Interactive, hover, zoom, filter |
| Stats engine | `scipy.stats` | Already in Requirements.txt |
| Layout | `dash-bootstrap-components` | Clean tabs, cards, grid |
| State filter | `dcc.Dropdown` → `dcc.Store` | Shared across all pages via URL |

**New packages to add to Requirements.txt:**
- `plotly>=5.22.0`
- `dash>=2.17.0`
- `dash-bootstrap-components>=1.6.0`

---

## App Structure

```
task8_dashboard.py          ← single entry point: python task8_dashboard.py
  └─ app layout (dbc.Container fluid)
       ├─ Top bar   (EV Dashboard title + State filter dropdown)
       └─ Body row
            ├─ Left sidebar  (dbc.Nav vertical: T2 Target Audience | T3 Motivation |
            │                  T4 Vehicle Analysis | T5 Market Trends |
            │                  T6 Battery & Range | T7 Price vs Usage)
            └─ Main content  (driven by active nav item + selected state)
                 ├─ Sub-tab: Analytics   (interactive Plotly charts)
                 └─ Sub-tab: Statistics  (stat charts + narratives)
```

---

## State Filter Logic

- A `dcc.Dropdown` in the header with options: `["All States", "Andhra Pradesh", ...]`
- **Single-select only** — user picks one state OR "All States" (no multi-select)
- Default: `"All States"` (no filter applied)
- All charts use a `@callback` that filters `df[df['state'] == selected]` before plotting
- When `"All States"` is selected, full `df` is used
- State list is derived at startup from `df['state'].unique()`

---

## Data Narrative Design

Each chart card has:
1. **Chart title** (bold)
2. **Interactive Plotly chart**
3. **Narrative box** (light blue background, 📊 icon) — 2–3 sentences a non-technical
   reader can understand, e.g.:
   > *"2-Wheelers make up more than half of all EV sales. This tells us that most
   > people buying electric vehicles in India are using them for daily commuting on
   > a budget, not for long-distance family travel."*

For **Statistics tab** charts, an additional **"What does this mean?"** callout box
(light green background, 🔬 icon) explains:
- What the test checked
- What the result (p-value / H / rho) means in plain English
- Whether the finding is statistically significant
- Real-world implication

Example for a Kruskal-Wallis result:
> *"🔬 We tested whether buyer satisfaction scores are truly different between
> Tier 1, Tier 2, and Tier 3 cities. The result (p < 0.05 ★) means YES — the
> difference is statistically real, not just random chance. Tier 1 city buyers
> tend to be more satisfied, likely because of better charging infrastructure."*

---

## Sub-Tasks

---

### Sub-Task 1 — Setup: Install packages, app skeleton, state filter

**Intent:** Create the app file, add new packages to Requirements.txt, build the
header + navigation shell with the state dropdown wired up.

**Expected Outcomes:**
- `plotly`, `dash`, `dash-bootstrap-components` added to `Requirements.txt`
- `task8_dashboard.py` created with app skeleton that runs without error
- Header shows title + state dropdown
- Navigation tabs (T2–T7) render, each showing placeholder content

**Todo List:**
1. Add `plotly>=5.22.0`, `dash>=2.17.0`, `dash-bootstrap-components>=1.6.0` to `Requirements.txt`
2. Install them: `pip install plotly dash dash-bootstrap-components`
3. Create `task8_dashboard.py`:
   - Load `dataset/ev_adoption_cleaned.csv` once at startup into `df`
   - Build header with app title + `dcc.Dropdown` for state selection
   - Build `dcc.Tabs` with tabs for T2–T7 (page labels match task titles)
   - Implement shared `@callback` that stores selected state in `dcc.Store`
   - Run with `app.run(debug=True)` on port 8050
4. Verify app starts and renders at `http://127.0.0.1:8050`

**Relevant Context:** `dataset/ev_adoption_cleaned.csv`, Dash docs pattern for multi-tab layouts

**Status:** `[ ] pending`

---

### Sub-Task 2 — Page T2: Target Audience (Analytics + Statistics tabs)

**Intent:** Build all interactive Target Audience charts with state filtering, plus
the 5 statistics charts, each with data narratives.

**Output folder reference (for narrative text):** `charts/page1_target_audience/statistics/`

**Analytics tab charts (Plotly interactive versions):**

| Chart | Plotly type | Description |
|---|---|---|
| Sales by City Tier | `px.bar` + `px.pie` | Bar + donut, colour per tier |
| Sales by Age Group | `px.bar` | Horizontal bars, colour per group |
| Sales by Income Bracket | `px.bar` | Ordered bars + % labels |
| Sales by Primary Usage | `px.bar` + `px.pie` | Bar + donut |
| KPI badges | `go.Indicator` | Dominant segment, weighted median |

**Statistics tab charts:**

| Chart | Plotly type | Test shown |
|---|---|---|
| Satisfaction × City Tier | `px.box` | Kruskal-Wallis H, p, η² |
| Satisfaction × Age Group | `px.box` | Kruskal-Wallis H, p, η² |
| CO2 Saved × Income | `px.box` | Kruskal-Wallis H, p, η² |
| Pairwise p-value grid | `px.imshow` heatmap | Mann-Whitney U + Bonferroni |
| City Tier × Usage | `px.imshow` heatmap (std residuals) | Chi-Square + Cramér's V |

**Todo List:**
1. Define `build_t2_analytics(filtered_df)` → returns list of chart cards
2. Define `build_t2_statistics(filtered_df)` → returns list of stat cards with narratives
3. Each stat card: `[plotly_chart, narrative_box, what_does_it_mean_box]`
4. Wire both into the T2 tab via `dcc.Tabs([dcc.Tab('Analytics'), dcc.Tab('Statistics')])`
5. Register `@callback` for T2 that takes `selected_state` and returns updated figures

**Status:** `[ ] pending`

---

### Sub-Task 3 — Page T3: Motivation to Buy (Analytics + Statistics tabs)

**Analytics tab charts:**

| Chart | Plotly type |
|---|---|
| Sales by Home Charging | `px.bar` + `px.pie` |
| Sales by Adoption Driver | `px.bar` horizontal |
| Petrol Price distribution | `px.histogram` |
| Fast Charge Time distribution | `px.histogram` |
| Bubble chart: battery × range × satisfaction | `px.scatter` (size=satisfaction) |

**Statistics tab charts:**

| Chart | Test |
|---|---|
| Scatter: Petrol Price vs Battery | Spearman ρ annotated |
| Scatter: Fast Charge vs Satisfaction | Spearman ρ annotated |
| Violin: Satisfaction by Home Charging | Mann-Whitney U |
| Box: Satisfaction by Adoption Driver | Kruskal-Wallis |
| Pairwise heatmap: Adoption Drivers | Mann-Whitney + Bonferroni |
| Heatmap: Home Charging × Driver | Chi-Square + Cramér's V |

**Todo List:**
1. Define `build_t3_analytics(filtered_df)` → chart cards
2. Define `build_t3_statistics(filtered_df)` → stat cards with narratives
3. Wire into T3 tab with Analytics/Statistics sub-tabs
4. Register `@callback` for T3

**Status:** `[ ] pending`

---

### Sub-Task 4 — Page T4: Vehicle Analysis (Analytics + Statistics tabs)

**Analytics tab charts:**

| Chart | Plotly type |
|---|---|
| Sales by Manufacturer | `px.bar` horizontal + `px.pie` |
| Sales by Model Name | `px.bar` horizontal |
| Sales by Vehicle Category | `px.bar` + `px.pie` |
| Treemap: Manufacturer × Model | `px.treemap` |

**Statistics tab charts:**

| Chart | Test |
|---|---|
| Box: Price × Category | Kruskal-Wallis |
| Box: Range × Category | Kruskal-Wallis |
| Box: Price × Manufacturer | Kruskal-Wallis |
| Bar: Price Variance per Category | Levene F-test |
| Heatmap: Pairwise price (6×6) | Mann-Whitney + Bonferroni |
| Heatmap: Manufacturer × Category | Chi-Square + Cramér's V |

**Todo List:**
1. Define `build_t4_analytics(filtered_df)`
2. Define `build_t4_statistics(filtered_df)` with narratives
3. Wire into T4 tab; register `@callback`

**Status:** `[ ] pending`

---

### Sub-Task 5 — Page T5: Market Trends (Analytics + Statistics tabs)

**Analytics tab charts:**

| Chart | Plotly type |
|---|---|
| Year × Sales + Avg Price | `px.bar` + dual-axis `go.Scatter` |
| State × Sales + Avg Price | Side-by-side `px.bar` |
| City Tier × Year (grouped + stacked) | `px.bar` grouped + 100% stacked |
| Price distribution | `px.histogram` + box |
| Faceted yearly price by category | `px.line` faceted |
| Bubble: State × Tier × Volume × Price | `px.scatter` bubble |

**Statistics tab charts:**

| Chart | Test |
|---|---|
| Scatter: Year vs Sales | Spearman ρ |
| Scatter + OLS line: Year vs Price | Linear regression |
| Histogram + reference line | One-sample T-test |
| Box: Price × State | Kruskal-Wallis |
| Box: Price × City Tier | Kruskal-Wallis |
| Heatmap: Tier pairwise | Mann-Whitney + Bonferroni |

**Todo List:**
1. Define `build_t5_analytics(filtered_df)`
2. Define `build_t5_statistics(filtered_df)` with narratives
3. Wire into T5 tab; register `@callback`

**Status:** `[ ] pending`

---

### Sub-Task 6 — Page T6: Battery & Range vs. Sales (Analytics + Statistics tabs)

**Analytics tab charts:**

| Chart | Plotly type |
|---|---|
| Battery capacity distribution | `px.histogram` |
| Stacked bar: Sales by battery bin | `px.bar` stacked by category |
| Driving range distribution | `px.histogram` |
| Stacked bar: Sales by range bin | `px.bar` stacked by category |
| Heatmap: battery × range → sales | `px.imshow` |
| Bubble matrix: battery × range × volume | `px.scatter` |
| Category panel: Sales / Battery / Range | 3-panel `px.bar` |

**Statistics tab charts:**

| Chart | Test |
|---|---|
| Scatter: Battery vs Range | Pearson r + Spearman ρ |
| Bar + trend: Battery bin vs sales | Spearman ρ |
| Bar + trend: Range bin vs sales | Spearman ρ |
| Box: Range × Category | Kruskal-Wallis |
| Box: Battery × Category | Kruskal-Wallis |
| Heatmap: Battery bin × Category | Chi-Square + Cramér's V |
| Violin: High vs Low sales battery | Mann-Whitney U |

**Todo List:**
1. Define `build_t6_analytics(filtered_df)`
2. Define `build_t6_statistics(filtered_df)` with narratives
3. Wire into T6 tab; register `@callback`

**Status:** `[ ] pending`

---

### Sub-Task 7 — Page T7: Price vs. Primary Usage (Analytics + Statistics tabs)

**Analytics tab charts:**

| Chart | Plotly type |
|---|---|
| Price distribution histogram | `px.histogram` |
| Sales by price bin | `px.bar` |
| Sales by primary usage | `px.bar` + `px.pie` |
| 100% stacked: price mix per usage | `px.bar` 100% stacked |
| Grouped: absolute counts | `px.bar` grouped |
| Box: price spread per usage | `px.box` |
| KPI cards: dominant range per usage | `go.Indicator` |

**Statistics tab charts:**

| Chart | Test |
|---|---|
| Bar + error bars: ANOVA means | One-way ANOVA F-test |
| Box + significance stars | Kruskal-Wallis H, p, η² |
| Heatmap: pairwise p-values (4×4) | Mann-Whitney + Bonferroni |
| Heatmap: std residuals (price bin × usage) | Chi-Square + Cramér's V |
| Horizontal bar: effect sizes | η² + Cramér's V summary |

**Todo List:**
1. Define `build_t7_analytics(filtered_df)`
2. Define `build_t7_statistics(filtered_df)` with narratives
3. Wire into T7 tab; register `@callback`

**Status:** `[ ] pending`

---

### Sub-Task 8 — Data Narrative Text Registry

**Intent:** Define all narrative strings in a single `NARRATIVES` dict so they are
easy to review, translate, or update without touching chart code.

**Structure:**
```python
NARRATIVES = {
  "t2_analytics_city_tier": {
    "title": "...",
    "narrative": "Plain-English 2-3 sentence explanation ...",
  },
  "t2_stat_satisfaction_city_tier": {
    "title": "...",
    "narrative": "...",
    "what_it_means": "Plain-English explanation of the stat result ...",
  },
  ...
}
```

**Rules for narrative text:**
- No jargon (p-value, H-statistic etc. only appear in "what_it_means", explained in simple terms)
- Max 3 sentences per field
- Always end with a real-world implication for the EV market
- Stat narratives always state: (1) what was compared, (2) result in plain English, (3) what it means for EV buyers/sellers

**Todo List:**
1. Write all 60+ narrative strings covering every chart in T2–T7 analytics and stats tabs
2. Place `NARRATIVES` dict at the top of `task8_dashboard.py`
3. Each chart-building function reads from `NARRATIVES[key]` for its text

**Status:** `[ ] pending`

---

### Sub-Task 9 — Styling & Polish

**Intent:** Apply consistent visual styling so the dashboard looks professional.

**Expected Outcomes:**
- Dark header bar with white text, EV-themed colour palette
- Analytics tab: white background, card shadows
- Statistics tab: subtle light-grey background to distinguish from analytics
- Narrative boxes: `📊` prefix, light-blue `#EFF6FF` background
- "What it means" boxes: `🔬` prefix, light-green `#F0FDF4` background
- Significance star badges: `***` = red, `**` = orange, `*` = yellow, `ns` = grey
- Responsive layout (works on 1280px+ wide screens)
- Footer: dataset source + methodology note

**Todo List:**
1. Define `COLORS` and `STYLES` dict at top of `task8_dashboard.py`
2. Apply `dbc.Card` with `dbc.CardBody` for every chart
3. Style narrative divs with inline CSS
4. Add significance colour helpers
5. Add footer component

**Status:** `[ ] pending`

---

## Final File Structure

```
d:\bob project\
  task8_dashboard.py          ← run this: python task8_dashboard.py
  Requirements.txt            ← updated with plotly, dash, dbc
  dataset/
    ev_adoption_cleaned.csv   ← loaded once at startup
```

## Running the App

```bash
pip install plotly dash dash-bootstrap-components
python task8_dashboard.py
# Open: http://127.0.0.1:8050
```

## Page / Tab Layout (visual)

```
┌─────────────────────────────────────────────────────┐
│  🔋 EV Adoption Dashboard          State: [All ▼]   │
├──────┬──────┬──────┬──────┬──────┬──────────────────┤
│  T2  │  T3  │  T4  │  T5  │  T6  │  T7              │
│Target│Motiv.│Vehic.│Market│Batt. │Price             │
├──────┴──────┴──────┴──────┴──────┴──────────────────┤
│  [ Analytics ]  [ Statistics ]                       │
├──────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐           │
│  │  Chart 1        │  │  Chart 2        │           │
│  │  [Plotly fig]   │  │  [Plotly fig]   │           │
│  │ 📊 Narrative... │  │ 📊 Narrative... │           │
│  └─────────────────┘  └─────────────────┘           │
│                                                      │
│  (Statistics tab also shows 🔬 What it means boxes) │
└──────────────────────────────────────────────────────┘
```
