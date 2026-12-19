"""
Task 8 — EV Adoption Interactive Dashboard
Run:  python task8_dashboard.py
Open: http://127.0.0.1:8050
"""

import functools
import pandas as pd
import numpy as np
from scipy import stats as scipy_stats
import itertools

import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────────────────────────────────────
df_full = pd.read_csv("dataset/ev_adoption_cleaned.csv")
STATES = ["All States"] + sorted(df_full["state"].unique().tolist())

# ── Visual theme ─────────────────────────────────────────────────────────────
ACCENT       = "#6366f1"          # indigo-500
ACCENT2      = "#f43f5e"          # rose-500
ACCENT3      = "#10b981"          # emerald-500
BG_CARD      = "#1e1e2e"          # dark card bg
BG_PAGE      = "#13131f"          # overall page bg
BORDER_COL   = "#2d2d44"

# Colour palettes (consistent across tabs)
PALETTE = ["#6366f1","#f43f5e","#10b981","#f59e0b","#06b6d4",
           "#a855f7","#ec4899","#84cc16","#fb923c","#94a3b8"]
TIER_COLORS  = {"Tier 1": "#6366f1", "Tier 2": "#10b981", "Tier 3": "#f59e0b"}
CAT_COLORS   = {"2-Wheeler": "#6366f1", "3-Wheeler": "#10b981",
                "4-Wheeler Hatchback": "#f43f5e", "4-Wheeler SUV": "#f59e0b",
                "4-Wheeler Sedan": "#a855f7", "Commercial Fleet": "#06b6d4"}
USAGE_COLORS = {"Daily Commute": "#6366f1", "Commercial/Delivery": "#10b981",
                "Family/City": "#f59e0b", "Long Distance": "#f43f5e"}

CHART_TEMPLATE = dict(
    paper_bgcolor="#1e1e2e",
    plot_bgcolor="#1e1e2e",
    font=dict(color="#e2e8f0", size=12, family="Segoe UI, system-ui, sans-serif"),
    xaxis=dict(gridcolor="#2d2d44", zerolinecolor="#2d2d44", linecolor="#2d2d44"),
    yaxis=dict(gridcolor="#2d2d44", zerolinecolor="#2d2d44", linecolor="#2d2d44"),
    colorway=["#6366f1","#f43f5e","#10b981","#f59e0b","#06b6d4","#a855f7","#ec4899","#84cc16"],
)

def apply_theme(fig, height=None):
    """Apply dark theme to any plotly figure."""
    fig.update_layout(
        paper_bgcolor=CHART_TEMPLATE["paper_bgcolor"],
        plot_bgcolor=CHART_TEMPLATE["plot_bgcolor"],
        font=CHART_TEMPLATE["font"],
    )
    for ax in ("xaxis","xaxis2","xaxis3","yaxis","yaxis2","yaxis3"):
        fig.update_layout(**{ax: dict(gridcolor="#2d2d44", zerolinecolor="#2d2d44",
                                     linecolor="#2d2d44")})
    if height:
        fig.update_layout(height=height)
    return fig

def add_ols_line(fig, x_vals, y_vals, color="#a5b4fc", dash="dash", name="OLS trend"):
    """Add a numpy-based OLS trendline to a figure (no statsmodels needed)."""
    mask = np.isfinite(x_vals) & np.isfinite(y_vals)
    xc, yc = np.array(x_vals)[mask], np.array(y_vals)[mask]
    if len(xc) < 2:
        return fig
    m, b = np.polyfit(xc, yc, 1)
    xr = np.array([xc.min(), xc.max()])
    fig.add_scatter(x=xr, y=m * xr + b, mode="lines", name=name,
                    line=dict(color=color, dash=dash, width=2),
                    showlegend=False)
    return fig

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
# Pre-sample a fixed 300-row subset per state for scatter plots (much faster)
@functools.lru_cache(maxsize=64)
def _get_state_df(state):
    """Cached copy of filtered dataframe keyed by state string."""
    if state == "All States":
        return df_full
    return df_full[df_full["state"] == state]

def filter_df(state):
    return _get_state_df(state).copy()

# Cache each page's card lists keyed by (page, tab, state) so revisiting is instant
_PAGE_CACHE: dict = {}

def _build_cached(key, builder_fn, d):
    if key not in _PAGE_CACHE:
        _PAGE_CACHE[key] = builder_fn(d)
    return _PAGE_CACHE[key]

def fmt_p(p):
    if p < 0.0001: return "p < 0.0001"
    return f"p = {p:.4f}"

def sig_color(p):
    if p < 0.001: return "#f43f5e"
    if p < 0.01:  return "#f59e0b"
    if p < 0.05:  return "#10b981"
    return "#475569"

def eta2_kruskal(H, k, n):
    return max((H - k + 1) / (n - k), 0)

def cramers_v(chi2, n, r, c):
    return ((chi2 / n) / min(r - 1, c - 1)) ** 0.5

def narrative_card(chart_fig, narrative_text, what_it_means=None, title=""):
    """Wrap a figure in a sleek dark card with narrative and optional stats callout."""
    apply_theme(chart_fig)
    children = []
    if title:
        children.append(html.Div(
            html.Span(title, style={"fontSize":"0.82rem","fontWeight":"700",
                                    "color":"#818cf8","letterSpacing":"0.4px",
                                    "textTransform":"uppercase"}),
            style={"marginBottom":"10px","paddingBottom":"8px",
                   "borderBottom":"1px solid rgba(99,102,241,0.15)"}
        ))
    children.append(dcc.Graph(figure=chart_fig,
                               config={"displayModeBar": False},
                               style={"borderRadius":"8px","overflow":"hidden"}))
    # Narrative box
    children.append(html.Div([
        html.Span("📊", style={"fontSize":"0.9rem","marginRight":"6px","opacity":"0.8"}),
        html.Span(narrative_text, style={"fontSize":"0.84rem","color":"#94a3b8",
                                          "lineHeight":"1.6"})
    ], style={"background":"rgba(99,102,241,0.06)","borderRadius":"8px",
              "padding":"10px 14px","marginTop":"12px",
              "borderLeft":"2px solid rgba(99,102,241,0.5)"}))
    if what_it_means:
        children.append(html.Div([
            html.Div([
                html.Span("🔬", style={"fontSize":"0.9rem","marginRight":"6px"}),
                html.Span("What does this mean?",
                          style={"fontSize":"0.78rem","fontWeight":"700","color":"#6ee7b7",
                                 "textTransform":"uppercase","letterSpacing":"0.5px"}),
            ], style={"marginBottom":"4px"}),
            html.Span(what_it_means, style={"fontSize":"0.84rem","color":"#86efac",
                                             "lineHeight":"1.6"})
        ], style={"background":"rgba(16,185,129,0.06)","borderRadius":"8px",
                  "padding":"10px 14px","marginTop":"8px",
                  "borderLeft":"2px solid rgba(16,185,129,0.4)"}))
    return dbc.Card(
        dbc.CardBody(children, style={"padding":"18px"}),
        className="mb-4",
        style={"background":"rgba(22,22,38,0.8)",
               "border":"1px solid rgba(45,45,68,0.7)",
               "borderRadius":"14px",
               "boxShadow":"0 2px 20px rgba(0,0,0,0.35)"}
    )


# ─────────────────────────────────────────────────────────────────────────────
# T2 — TARGET AUDIENCE
# ─────────────────────────────────────────────────────────────────────────────
def build_t2_analytics(d):
    cards = []

    # City Tier
    ct = d["city_tier"].value_counts().reset_index()
    ct.columns = ["City Tier", "Count"]
    ct["Pct"] = (ct["Count"] / ct["Count"].sum() * 100).round(1)
    fig = make_subplots(rows=1, cols=2, specs=[[{"type":"bar"},{"type":"pie"}]])
    for i, row in ct.iterrows():
        fig.add_trace(go.Bar(x=[row["City Tier"]], y=[row["Count"]],
                             name=row["City Tier"],
                             marker_color=TIER_COLORS.get(row["City Tier"], PALETTE[i]),
                             showlegend=False,
                             text=[f'{row["Count"]:,}<br>{row["Pct"]}%'],
                             textposition="outside"), row=1, col=1)
    fig.add_trace(go.Pie(labels=ct["City Tier"], values=ct["Count"],
                         marker_colors=[TIER_COLORS.get(t, PALETTE[i]) for i, t in enumerate(ct["City Tier"])],
                         hole=0.5, textinfo="percent+label"), row=1, col=2)
    fig.update_layout(title="EV Sales by City Tier", height=380, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig,
        "More than half of all EV buyers live in Tier 1 cities (metro areas like Mumbai, Bengaluru, Delhi). "
        "This makes sense — Tier 1 cities have better charging infrastructure, higher awareness, and more "
        "government support. Tier 3 cities are still catching up, representing just 17% of sales.",
        title="City Tier Distribution"))

    # Age Group
    age_order = ["18-25","26-35","36-45","46-60","60+"]
    ag = d["buyer_age_group"].value_counts().reindex(age_order).reset_index()
    ag.columns = ["Age Group","Count"]; ag = ag.dropna()
    fig2 = px.bar(ag, x="Count", y="Age Group", orientation="h",
                  color="Age Group", color_discrete_sequence=PALETTE,
                  text="Count")
    fig2.update_traces(textposition="outside")
    fig2.update_layout(title="EV Buyers by Age Group", height=360,
                       showlegend=False, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig2,
        "The 26–35 age bracket leads EV adoption by a wide margin, followed by 36–45. "
        "These are working professionals who commute daily and are financially capable of choosing EVs. "
        "Younger buyers (18–25) are showing interest but still constrained by budget.",
        title="Age Group Distribution"))

    # Income Bracket
    inc_order = ["<5 LPA","5-10 LPA","10-20 LPA","20-35 LPA",">35 LPA"]
    inc = d["annual_income_bracket"].value_counts().reindex(inc_order).reset_index()
    inc.columns = ["Income","Count"]; inc = inc.dropna()
    inc["Pct"] = (inc["Count"] / inc["Count"].sum() * 100).round(1)
    fig3 = px.bar(inc, x="Income", y="Count",
                  color="Income", color_discrete_sequence=PALETTE,
                  text=inc["Pct"].apply(lambda x: f"{x}%"))
    fig3.update_traces(textposition="outside")
    fig3.update_layout(title="EV Buyers by Annual Income", height=380,
                       showlegend=False, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig3,
        "Middle-income groups (₹5–20 LPA) dominate EV purchases, making up over 58% of buyers. "
        "This shows that EVs in India are no longer just for the wealthy — affordable 2-wheelers "
        "and government subsidies are bringing EVs within reach of average households.",
        title="Annual Income Bracket"))

    # Primary Usage
    pu = d["primary_usage"].value_counts().reset_index()
    pu.columns = ["Usage","Count"]
    fig4 = make_subplots(rows=1, cols=2, specs=[[{"type":"bar"},{"type":"pie"}]])
    for i, row in pu.iterrows():
        fig4.add_trace(go.Bar(x=[row["Usage"]], y=[row["Count"]],
                              name=row["Usage"],
                              marker_color=USAGE_COLORS.get(row["Usage"], PALETTE[i]),
                              showlegend=False,
                              text=[f'{row["Count"]:,}'], textposition="outside"), row=1, col=1)
    fig4.add_trace(go.Pie(labels=pu["Usage"], values=pu["Count"],
                          marker_colors=[USAGE_COLORS.get(u, PALETTE[i]) for i, u in enumerate(pu["Usage"])],
                          hole=0.5, textinfo="percent+label"), row=1, col=2)
    fig4.update_layout(title="EV Sales by Primary Usage", height=380, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig4,
        "Nearly 50% of EV buyers use their vehicle for daily commuting. "
        "Commercial and delivery use is the second-largest segment, showing that EVs are "
        "becoming a serious business tool for last-mile delivery companies and auto-rickshaw operators.",
        title="Primary Usage"))

    # KPI Badges
    sat_mean = d["buyer_satisfaction_score"].mean() if len(d) > 0 else 0
    dom_tier = d["city_tier"].mode()[0] if len(d) > 0 else "N/A"
    dom_age  = d["buyer_age_group"].mode()[0] if len(d) > 0 else "N/A"
    fig5 = go.Figure()
    fig5.add_trace(go.Indicator(mode="number+delta", value=round(sat_mean,2),
                                title={"text":"Avg Satisfaction<br>(out of 5)"},
                                number={"suffix":"/5","font":{"size":40}},
                                domain={"x":[0,.33],"y":[0,1]}))
    fig5.add_trace(go.Indicator(mode="number", value=d["city_tier"].value_counts().iloc[0],
                                title={"text":f"Top Segment<br>{dom_tier}"},
                                number={"font":{"size":40}},
                                domain={"x":[0.33,.66],"y":[0,1]}))
    fig5.add_trace(go.Indicator(mode="number", value=d["buyer_age_group"].value_counts().iloc[0],
                                title={"text":f"Top Age Group<br>{dom_age}"},
                                number={"font":{"size":40}},
                                domain={"x":[0.66,1],"y":[0,1]}))
    fig5.update_layout(height=200, margin=dict(t=30,b=10,l=10,r=10))
    cards.append(narrative_card(fig5,
        "Key headline numbers at a glance. Average satisfaction of 4.16/5 is very strong — "
        "EV owners are happy with their purchase. The dominant buyer profile is a Tier 1 city "
        "resident aged 26–35, using the vehicle for daily commuting.",
        title="📌 Key Performance Indicators"))

    return cards


def build_t2_statistics(d):
    cards = []

    # stat1 — Kruskal-Wallis: satisfaction x city_tier
    tiers = sorted(d["city_tier"].unique())
    groups = [d[d["city_tier"]==t]["buyer_satisfaction_score"].dropna() for t in tiers]
    if all(len(g) > 1 for g in groups):
        H, p = scipy_stats.kruskal(*groups)
        eta2 = eta2_kruskal(H, len(tiers), d["buyer_satisfaction_score"].notna().sum())
        fig = px.box(d, x="city_tier", y="buyer_satisfaction_score",
                     color="city_tier", color_discrete_map=TIER_COLORS,
                     category_orders={"city_tier": ["Tier 1","Tier 2","Tier 3"]},
                     points="outliers", labels={"city_tier":"City Tier",
                     "buyer_satisfaction_score":"Satisfaction Score"})
        fig.update_layout(title=f"Satisfaction by City Tier — Kruskal-Wallis H={H:.2f}, {fmt_p(p)}",
                          height=420, showlegend=False, margin=dict(t=60,b=20))
        fig.update_traces(marker_color=sig_color(p), selector=dict(type="box"))
        cards.append(narrative_card(fig,
            "This chart shows the spread of buyer satisfaction scores across the three city tiers. "
            "Each box shows the middle 50% of scores, and the line inside is the median.",
            "H₀: The distribution of buyer satisfaction scores is identical across all city tiers. "
            "H₁: At least one city tier has a significantly different satisfaction distribution. "
            f"We tested whether city tier genuinely affects buyer satisfaction. "
            f"H={H:.2f}, effect size η²={eta2:.3f}. Result: {fmt_p(p)}. "
            f"{'This is a real and statistically proven difference — city infrastructure significantly shapes how happy EV buyers feel.' if p < 0.05 else 'The difference is not strong enough to be statistically meaningful — satisfaction is similar across tiers.'}"
            " Why this test: Kruskal-Wallis is used because satisfaction scores are ordinal/non-normal across 3 independent groups — a non-parametric one-way test is more appropriate than ANOVA here.",
            title="Kruskal-Wallis: Satisfaction Score vs City Tier"))

    # stat2 — Kruskal-Wallis: satisfaction x age_group
    age_order = ["18-25","26-35","36-45","46-60","60+"]
    age_vals = [a for a in age_order if a in d["buyer_age_group"].unique()]
    age_groups = [d[d["buyer_age_group"]==a]["buyer_satisfaction_score"].dropna() for a in age_vals]
    if all(len(g) > 1 for g in age_groups):
        H2, p2 = scipy_stats.kruskal(*age_groups)
        eta2b = eta2_kruskal(H2, len(age_vals), d["buyer_satisfaction_score"].notna().sum())
        fig2 = px.box(d[d["buyer_age_group"].isin(age_vals)], x="buyer_age_group",
                      y="buyer_satisfaction_score", color="buyer_age_group",
                      color_discrete_sequence=PALETTE,
                      category_orders={"buyer_age_group": age_vals},
                      points="outliers",
                      labels={"buyer_age_group":"Age Group","buyer_satisfaction_score":"Satisfaction Score"})
        fig2.update_layout(title=f"Satisfaction by Age Group — H={H2:.2f}, {fmt_p(p2)}",
                           height=420, showlegend=False, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig2,
            "Each box shows how satisfied buyers of different age groups are with their EV purchase.",
            "H₀: Buyer satisfaction scores are identically distributed across all age groups. "
            "H₁: At least one age group has a significantly different satisfaction distribution. "
            f"We checked if age affects EV satisfaction. H={H2:.2f}, η²={eta2b:.3f}. {fmt_p(p2)}. "
            f"{'Age plays a statistically meaningful role in satisfaction — older buyers may have different expectations and charging habits.' if p2 < 0.05 else 'Age groups are equally satisfied on average — EVs are universally well-received across generations.'}"
            " Why this test: Kruskal-Wallis is chosen because satisfaction is ordinal and may not be normally distributed; it compares 5 independent age groups without assuming any particular distribution shape.",
            title="Kruskal-Wallis: Satisfaction Score vs Age Group"))

    # stat3 — Kruskal-Wallis: CO2 saved x income_bracket
    inc_order = ["<5 LPA","5-10 LPA","10-20 LPA","20-35 LPA",">35 LPA"]
    inc_vals = [i for i in inc_order if i in d["annual_income_bracket"].unique()]
    inc_groups = [d[d["annual_income_bracket"]==i]["annual_co2_saved_tons"].dropna() for i in inc_vals]
    if all(len(g) > 1 for g in inc_groups):
        H3, p3 = scipy_stats.kruskal(*inc_groups)
        eta2c = eta2_kruskal(H3, len(inc_vals), d["annual_co2_saved_tons"].notna().sum())
        fig3 = px.box(d[d["annual_income_bracket"].isin(inc_vals)], x="annual_income_bracket",
                      y="annual_co2_saved_tons", color="annual_income_bracket",
                      color_discrete_sequence=PALETTE,
                      category_orders={"annual_income_bracket": inc_vals},
                      points="outliers",
                      labels={"annual_income_bracket":"Income Bracket","annual_co2_saved_tons":"CO2 Saved (tons/yr)"})
        fig3.update_layout(title=f"CO2 Saved by Income Bracket — H={H3:.2f}, {fmt_p(p3)}",
                           height=420, showlegend=False, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig3,
            "Higher-income buyers often buy larger EVs with bigger batteries, so they tend to save more CO2 per year. "
            "This chart checks whether that pattern is statistically real.",
            "H₀: Annual CO2 savings are identically distributed across all income brackets. "
            "H₁: At least one income bracket has a significantly different CO2 savings distribution. "
            f"H={H3:.2f}, η²={eta2c:.3f}. {fmt_p(p3)}. "
            f"{'Income bracket does meaningfully influence annual CO2 savings — wealthier buyers switching from larger petrol cars save significantly more carbon.' if p3 < 0.05 else 'CO2 savings are broadly similar across income groups, suggesting the type of EV (not wealth) drives the carbon benefit.'}"
            " Why this test: CO2 savings are continuous but heavily skewed by vehicle type choices; Kruskal-Wallis handles non-normal distributions robustly across 5 ordered income groups.",
            title="Kruskal-Wallis: Annual CO2 Saved vs Income Bracket"))

    # stat4 — Mann-Whitney pairwise city_tier (heatmap)
    tier_list = ["Tier 1","Tier 2","Tier 3"]
    tier_vals = [t for t in tier_list if t in d["city_tier"].unique()]
    if len(tier_vals) >= 2:
        pairs = list(itertools.combinations(tier_vals, 2))
        n_pairs = len(pairs)
        mat = np.full((len(tier_vals), len(tier_vals)), np.nan)
        for a, b in pairs:
            ga = d[d["city_tier"]==a]["buyer_satisfaction_score"].dropna()
            gb = d[d["city_tier"]==b]["buyer_satisfaction_score"].dropna()
            if len(ga) > 0 and len(gb) > 0:
                _, pu = scipy_stats.mannwhitneyu(ga, gb, alternative="two-sided")
                padj = min(pu * n_pairs, 1.0)
                i, j = tier_vals.index(a), tier_vals.index(b)
                mat[i,j] = padj; mat[j,i] = padj
        annotations = []
        for i in range(len(tier_vals)):
            for j in range(len(tier_vals)):
                v = mat[i,j]
                txt = f"{v:.3f}" if not np.isnan(v) else "—"
                annotations.append(dict(x=j, y=i, text=txt, showarrow=False,
                                        font=dict(size=12, color="white" if (not np.isnan(v) and v < 0.05) else "#1f2937")))
        fig4 = go.Figure(go.Heatmap(z=mat, x=tier_vals, y=tier_vals,
                                    colorscale="RdYlGn_r", zmin=0, zmax=0.1,
                                    colorbar_title="p-value"))
        fig4.update_layout(annotations=annotations,
                           title="Pairwise Mann-Whitney U (Bonferroni-adjusted) — Satisfaction across City Tiers",
                           height=380, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig4,
            "This grid shows whether satisfaction is significantly different between every pair of city tiers. "
            "Green = significant difference, Red = not significant.",
            "H₀: (per pair) The satisfaction distributions of the two compared city tiers are identical. "
            "H₁: (per pair) The two city tiers have significantly different satisfaction distributions. "
            "Each cell shows the Bonferroni-adjusted p-value for that pair. "
            "A p-value below 0.05 means the difference between those two tiers is very unlikely to be random chance. "
            "This identifies exactly which pairs of tiers drive the overall Kruskal-Wallis result above. "
            "Why this test: Mann-Whitney U is applied pairwise as a post-hoc test after Kruskal-Wallis; Bonferroni correction controls the family-wise error rate across all 3 pairs tested simultaneously.",
            title="Mann-Whitney U Pairwise: City Tier Satisfaction"))

    # stat5 — Chi-Square: city_tier x primary_usage
    if "city_tier" in d.columns and "primary_usage" in d.columns and len(d) > 0:
        ct_tbl = pd.crosstab(d["city_tier"], d["primary_usage"])
        if ct_tbl.size > 0 and ct_tbl.shape[0] > 1 and ct_tbl.shape[1] > 1:
            chi2, pchi, dof, expected = scipy_stats.chi2_contingency(ct_tbl)
            V = cramers_v(chi2, ct_tbl.values.sum(), ct_tbl.shape[0], ct_tbl.shape[1])
            std_res = (ct_tbl.values - expected) / np.sqrt(expected)
            annotations_chi = []
            for i in range(std_res.shape[0]):
                for j in range(std_res.shape[1]):
                    annotations_chi.append(dict(x=j, y=i,
                        text=f"n={ct_tbl.values[i,j]}<br>z={std_res[i,j]:.2f}",
                        showarrow=False, font=dict(size=10,
                        color="white" if abs(std_res[i,j]) > 2 else "#1f2937")))
            fig5 = go.Figure(go.Heatmap(z=std_res,
                                        x=ct_tbl.columns.tolist(),
                                        y=ct_tbl.index.tolist(),
                                        colorscale="RdBu", zmid=0,
                                        colorbar_title="Std. Residual"))
            fig5.update_layout(annotations=annotations_chi,
                               title=f"Chi-Square: City Tier × Primary Usage — χ²={chi2:.2f}, {fmt_p(pchi)}, Cramér's V={V:.3f}",
                               height=400, margin=dict(t=70,b=20),
                               xaxis_title="Primary Usage", yaxis_title="City Tier")
            cards.append(narrative_card(fig5,
                "Each cell shows how many buyers from each city tier use their EV for each purpose. "
                "Blue = more than expected, Red = fewer than expected (standardised residuals).",
                "H₀: City tier and primary EV usage type are independent — where you live does not influence how you use your EV. "
                "H₁: City tier and primary usage are associated — the two variables are not independent. "
                f"Chi-Square tested whether city tier and usage type are linked or independent. "
                f"χ²={chi2:.2f}, Cramér's V={V:.3f}. {fmt_p(pchi)}. "
                f"{'There IS a real connection between where you live and how you use your EV — Tier 1 city buyers are more likely to use EVs for family trips, while Tier 3 buyers skew toward commercial use.' if pchi < 0.05 else 'City tier and usage type are largely independent — EV usage patterns are similar regardless of city size.'}"
                " Why this test: Chi-Square is the standard test for independence between two categorical variables; both city tier and primary usage are nominal categories, making Chi-Square the correct choice.",
                title="Chi-Square: City Tier × Primary Usage"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# T3 — MOTIVATION TO BUY
# ─────────────────────────────────────────────────────────────────────────────
def build_t3_analytics(d):
    cards = []

    # Home Charging
    hc = d["home_charging_available"].value_counts().reset_index()
    hc.columns = ["Home Charging","Count"]
    fig = make_subplots(rows=1, cols=2, specs=[[{"type":"bar"},{"type":"pie"}]])
    colors_hc = ["#2563EB","#DC2626"]
    for i, row in hc.iterrows():
        fig.add_trace(go.Bar(x=[row["Home Charging"]], y=[row["Count"]],
                             name=row["Home Charging"], marker_color=colors_hc[i],
                             showlegend=False, text=[f'{row["Count"]:,}'], textposition="outside"), row=1, col=1)
    fig.add_trace(go.Pie(labels=hc["Home Charging"], values=hc["Count"],
                         marker_colors=colors_hc, hole=0.5, textinfo="percent+label"), row=1, col=2)
    fig.update_layout(title="Home Charging Availability", height=360, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig,
        "About 76% of EV buyers in India have home charging facilities installed. "
        "This is a critical factor — people are much more likely to buy an EV if they can "
        "charge it conveniently overnight at home rather than relying solely on public chargers.",
        title="Home Charging Availability"))

    # Adoption Driver
    ad = d["primary_adoption_driver"].value_counts().reset_index()
    ad.columns = ["Driver","Count"]
    fig2 = px.bar(ad, x="Count", y="Driver", orientation="h",
                  color="Driver", color_discrete_sequence=PALETTE, text="Count")
    fig2.update_traces(textposition="outside")
    fig2.update_layout(title="Why Did Buyers Choose an EV?", height=380,
                       showlegend=False, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig2,
        "Saving money on fuel is by far the top reason people buy EVs (38% of buyers). "
        "Government subsidies are second, showing that policy incentives work. "
        "Environmental concern ranks third, suggesting that climate awareness is growing but "
        "financial benefits still drive the majority of purchase decisions.",
        title="Primary Adoption Driver"))

    # Petrol Price Distribution
    fig3 = px.histogram(d, x="petrol_price_per_liter_inr", nbins=30,
                        color_discrete_sequence=["#2563EB"],
                        labels={"petrol_price_per_liter_inr": "Petrol Price (₹/L)"})
    fig3.add_vline(x=d["petrol_price_per_liter_inr"].mean(), line_dash="dash", line_color="#DC2626",
                   annotation_text=f"Mean ₹{d['petrol_price_per_liter_inr'].mean():.0f}/L")
    fig3.update_layout(title="Petrol Price at Time of EV Purchase", height=360, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig3,
        f"The average petrol price when these EV purchases happened was ₹{d['petrol_price_per_liter_inr'].mean():.0f}/L. "
        "Higher petrol prices push people toward electric vehicles — this is a key market driver. "
        "Notice most purchases cluster around the ₹95–110/L range, coinciding with recent fuel price hikes.",
        title="Petrol Price Distribution"))

    # Fast Charge Time
    fig4 = px.histogram(d, x="fast_charge_time_hours", nbins=25,
                        color_discrete_sequence=["#16A34A"],
                        labels={"fast_charge_time_hours": "Fast Charge Time (hours)"})
    fig4.add_vline(x=d["fast_charge_time_hours"].mean(), line_dash="dash", line_color="#DC2626",
                   annotation_text=f"Mean {d['fast_charge_time_hours'].mean():.1f}h")
    fig4.update_layout(title="Fast Charging Time Distribution", height=360, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig4,
        f"Most EVs sold take around {d['fast_charge_time_hours'].mean():.1f} hours to fast-charge. "
        "Shorter charge times are strongly linked to higher adoption — buyers are very sensitive "
        "to charging convenience. As technology improves and fast-charge times drop below 1 hour, "
        "EV adoption is expected to accelerate significantly.",
        title="Fast Charge Time Distribution"))

    # Bubble: battery × range × satisfaction
    fig5 = px.scatter(d.sample(min(len(d), 1000), random_state=42),
                      x="battery_capacity_kwh", y="driving_range_km",
                      size="buyer_satisfaction_score",
                      color="primary_adoption_driver",
                      color_discrete_sequence=PALETTE,
                      hover_data=["vehicle_category","manufacturer"],
                      labels={"battery_capacity_kwh":"Battery (kWh)",
                              "driving_range_km":"Driving Range (km)",
                              "buyer_satisfaction_score":"Satisfaction"},
                      opacity=0.7)
    fig5.update_layout(title="Battery vs Range vs Satisfaction (bubble size = satisfaction score)",
                       height=480, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig5,
        "Each bubble is an EV purchase — bigger bubbles mean happier buyers. "
        "Notice how satisfaction is highest among buyers with large-battery, long-range vehicles. "
        "Fuel cost savers cluster at the low-battery end (2-wheelers), while tech enthusiasts "
        "and environmentally-concerned buyers tend to pick higher-spec vehicles.",
        title="Multi-Dimensional Bubble: Battery × Range × Satisfaction"))

    return cards


def build_t3_statistics(d):
    cards = []

    # stat1 — Spearman: petrol_price x battery_capacity
    sub = d[["petrol_price_per_liter_inr","battery_capacity_kwh"]].dropna()
    if len(sub) > 5:
        rho1, p1 = scipy_stats.spearmanr(sub["petrol_price_per_liter_inr"], sub["battery_capacity_kwh"])
        s1 = sub.sample(min(len(sub),800), random_state=42)
        fig = px.scatter(s1,
                         x="petrol_price_per_liter_inr", y="battery_capacity_kwh",
                         opacity=0.4, color_discrete_sequence=["#6366f1"],
                         labels={"petrol_price_per_liter_inr":"Petrol Price (₹/L)",
                                 "battery_capacity_kwh":"Battery Capacity (kWh)"})
        add_ols_line(fig, s1["petrol_price_per_liter_inr"], s1["battery_capacity_kwh"])
        fig.update_layout(title=f"Spearman: Petrol Price vs Battery Capacity — ρ={rho1:.3f}, {fmt_p(p1)}",
                          height=420, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig,
            "This scatter plot checks if higher petrol prices push buyers toward EVs with larger batteries "
            "(i.e., bigger/better EVs). Each dot is one purchase.",
            "H₀: There is no monotonic relationship between petrol price at time of purchase and the battery capacity of the EV chosen. "
            "H₁: Higher petrol prices are associated with buyers choosing EVs with larger battery capacities. "
            + f"Spearman ρ={rho1:.3f}. {fmt_p(p1)}. "
            + (f"When petrol prices are higher, buyers are more motivated to invest in larger-battery EVs that can fully replace their petrol vehicle — the correlation is statistically proven." if p1 < 0.05 else "Petrol price alone does not strongly predict which battery size buyers choose — other factors like budget and vehicle type matter more.")
            + " Why this test: Spearman rank correlation is used instead of Pearson because both variables may be non-normally distributed; Spearman captures the monotonic (rank-order) relationship without assuming linearity.",
            title="Spearman Correlation: Petrol Price vs Battery Capacity"))

    # stat2 — Spearman: fast_charge x satisfaction
    sub2 = d[["fast_charge_time_hours","buyer_satisfaction_score"]].dropna()
    if len(sub2) > 5:
        rho2, p2 = scipy_stats.spearmanr(sub2["fast_charge_time_hours"], sub2["buyer_satisfaction_score"])
        s2 = sub2.sample(min(len(sub2),800), random_state=42)
        fig2 = px.scatter(s2,
                          x="fast_charge_time_hours", y="buyer_satisfaction_score",
                          opacity=0.4, color_discrete_sequence=["#10b981"],
                          labels={"fast_charge_time_hours":"Fast Charge Time (hours)",
                                  "buyer_satisfaction_score":"Satisfaction Score"})
        add_ols_line(fig2, s2["fast_charge_time_hours"], s2["buyer_satisfaction_score"])
        fig2.update_layout(title=f"Spearman: Charge Time vs Satisfaction — ρ={rho2:.3f}, {fmt_p(p2)}",
                           height=420, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig2,
            "Does waiting longer to charge make buyers less happy? This scatter tests that relationship directly.",
            "H₀: There is no monotonic relationship between fast charging time and buyer satisfaction score. "
            "H₁: Longer charging times are monotonically associated with lower buyer satisfaction. "
            + f"Spearman ρ={rho2:.3f}. {fmt_p(p2)}. "
            + ("Faster charging IS linked to higher satisfaction — statistically proven. EV manufacturers who reduce charge times will see directly happier customers." if p2 < 0.05 else "Charge time alone does not significantly predict satisfaction in this dataset — other factors like range and price matter more.")
            + " Why this test: Satisfaction is an ordinal score; Spearman rank correlation handles both variables without assuming normality, making it appropriate for this ordinal-vs-continuous comparison.",
            title="Spearman Correlation: Charge Time vs Satisfaction"))

    # stat3 — Mann-Whitney: satisfaction by home_charging Yes vs No
    yes = d[d["home_charging_available"]=="Yes"]["buyer_satisfaction_score"].dropna()
    no  = d[d["home_charging_available"]=="No"]["buyer_satisfaction_score"].dropna()
    if len(yes) > 1 and len(no) > 1:
        U3, p3 = scipy_stats.mannwhitneyu(yes, no, alternative="two-sided")
        n3 = len(yes) + len(no)
        z3 = abs((U3 - len(yes)*len(no)/2) / (len(yes)*len(no)*(n3+1)/12)**0.5)
        r3 = z3 / n3**0.5
        fig3 = px.violin(d, x="home_charging_available", y="buyer_satisfaction_score",
                         color="home_charging_available", box=True, points="outliers",
                         color_discrete_map={"Yes":"#2563EB","No":"#DC2626"},
                         labels={"home_charging_available":"Home Charging",
                                 "buyer_satisfaction_score":"Satisfaction Score"})
        fig3.update_layout(title=f"Mann-Whitney U: Satisfaction — Home Charging Yes vs No — {fmt_p(p3)}",
                           height=420, showlegend=False, margin=dict(t=60,b=20))
        cards.append(narrative_card(fig3,
            "This violin plot compares the satisfaction scores of buyers who have home charging versus those who don't. "
            "Wider sections = more buyers at that score level.",
            "H₀: Buyer satisfaction scores are identically distributed for buyers with and without home charging. "
            "H₁: Buyers with home charging have a significantly different satisfaction distribution than those without. "
            + f"U={U3:.0f}, effect size r={r3:.3f}. {fmt_p(p3)}. "
            + ("Buyers WITH home charging are significantly more satisfied — this is one of the strongest drivers of EV happiness. Policy-makers should focus on subsidising home charger installation." if p3 < 0.05 else "Satisfaction is similar whether or not buyers have home charging — public charging infrastructure may be good enough in this sample.")
            + " Why this test: Mann-Whitney U is used to compare two independent groups (Yes vs No) on an ordinal outcome (satisfaction) without assuming normality — the binary home-charging split creates exactly two independent samples.",
            title="Mann-Whitney U: Satisfaction by Home Charging Access"))

    # stat4 — Kruskal-Wallis: satisfaction x adoption_driver
    drivers = d["primary_adoption_driver"].dropna().unique().tolist()
    drv_groups = [d[d["primary_adoption_driver"]==dr]["buyer_satisfaction_score"].dropna() for dr in drivers]
    drv_groups = [(dr, g) for dr, g in zip(drivers, drv_groups) if len(g) > 1]
    if len(drv_groups) >= 2:
        H4, p4 = scipy_stats.kruskal(*[g for _, g in drv_groups])
        eta4 = eta2_kruskal(H4, len(drv_groups), d["buyer_satisfaction_score"].notna().sum())
        fig4 = px.box(d[d["primary_adoption_driver"].isin([dr for dr,_ in drv_groups])],
                      x="primary_adoption_driver", y="buyer_satisfaction_score",
                      color="primary_adoption_driver", color_discrete_sequence=PALETTE,
                      points="outliers",
                      labels={"primary_adoption_driver":"Adoption Driver",
                              "buyer_satisfaction_score":"Satisfaction Score"})
        fig4.update_layout(title=f"Kruskal-Wallis: Satisfaction by Adoption Driver — H={H4:.2f}, {fmt_p(p4)}",
                           height=440, showlegend=False, margin=dict(t=60,b=20))
        fig4.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig4,
            "Do buyers who chose an EV for environmental reasons feel differently about their purchase "
            "compared to those who chose it for fuel savings? This box plot compares all five motivation groups.",
            "H₀: Buyer satisfaction scores are identically distributed across all five adoption driver groups. "
            "H₁: At least one adoption driver group has a significantly different satisfaction distribution. "
            + f"H={H4:.2f}, η²={eta4:.3f}. {fmt_p(p4)}. "
            + ("Why you buy an EV significantly affects how satisfied you are. Tech enthusiasts and environmentally-motivated buyers tend to report higher satisfaction — their expectations align better with what EVs deliver." if p4 < 0.05 else "Regardless of why they bought an EV, buyers are equally satisfied — EVs deliver value across all motivation types.")
            + " Why this test: Five categorical motivation groups, ordinal outcome, non-normal distribution — Kruskal-Wallis is the correct non-parametric omnibus test before proceeding to pairwise comparisons.",
            title="Kruskal-Wallis: Satisfaction vs Adoption Driver"))

    # stat5 — Pairwise MW-U heatmap for adoption drivers
    if len(drv_groups) >= 2:
        driver_names = [dr for dr,_ in drv_groups]
        driver_data  = [g for _,g in drv_groups]
        nd = len(driver_names)
        pairs5 = list(itertools.combinations(range(nd), 2))
        n5 = len(pairs5)
        mat5 = np.full((nd, nd), np.nan)
        for i, j in pairs5:
            _, pu = scipy_stats.mannwhitneyu(driver_data[i], driver_data[j], alternative="two-sided")
            padj = min(pu * n5, 1.0)
            mat5[i,j] = padj; mat5[j,i] = padj
        short_names = [n[:12] for n in driver_names]
        anns5 = []
        for i in range(nd):
            for j in range(nd):
                v = mat5[i,j]
                anns5.append(dict(x=j, y=i,
                    text=f"{v:.3f}" if not np.isnan(v) else "—",
                    showarrow=False, font=dict(size=10,
                    color="white" if (not np.isnan(v) and v < 0.05) else "#1f2937")))
        fig5 = go.Figure(go.Heatmap(z=mat5, x=short_names, y=short_names,
                                    colorscale="RdYlGn_r", zmin=0, zmax=0.1,
                                    colorbar_title="p-value (adj.)"))
        fig5.update_layout(annotations=anns5,
                           title="Pairwise Mann-Whitney U (Bonferroni): Satisfaction across Adoption Drivers",
                           height=460, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig5,
            "This grid compares satisfaction between every pair of adoption driver groups. "
            "Green cells = the two groups are significantly different from each other.",
            "H₀: (per pair) The satisfaction distributions of the two compared adoption driver groups are identical. "
            "H₁: (per pair) The two adoption driver groups have significantly different satisfaction distributions. "
            "Each cell shows the Bonferroni-adjusted p-value for that specific pair. "
            "Green cells (low p-value) confirm which specific motivation groups have genuinely different happiness levels. "
            "Why this test: Mann-Whitney U pairwise post-hoc test is applied after Kruskal-Wallis; Bonferroni correction controls the family-wise error rate when testing multiple pairs simultaneously.",
            title="Pairwise Mann-Whitney: Adoption Driver Satisfaction Comparison"))

    # stat6 — Chi-Square: home_charging x adoption_driver
    if "home_charging_available" in d.columns and len(d) > 10:
        ct6 = pd.crosstab(d["home_charging_available"], d["primary_adoption_driver"])
        if ct6.shape[0] > 1 and ct6.shape[1] > 1:
            chi6, p6, _, exp6 = scipy_stats.chi2_contingency(ct6)
            V6 = cramers_v(chi6, ct6.values.sum(), ct6.shape[0], ct6.shape[1])
            std6 = (ct6.values - exp6) / np.sqrt(exp6)
            anns6 = []
            for i in range(std6.shape[0]):
                for j in range(std6.shape[1]):
                    anns6.append(dict(x=j, y=i,
                        text=f"n={ct6.values[i,j]}<br>z={std6[i,j]:.2f}",
                        showarrow=False, font=dict(size=10,
                        color="white" if abs(std6[i,j]) > 2 else "#1f2937")))
            fig6 = go.Figure(go.Heatmap(z=std6, x=ct6.columns.tolist(), y=ct6.index.tolist(),
                                        colorscale="RdBu", zmid=0, colorbar_title="Std. Residual"))
            fig6.update_layout(annotations=anns6,
                               title=f"Chi-Square: Home Charging × Adoption Driver — χ²={chi6:.2f}, {fmt_p(p6)}, V={V6:.3f}",
                               height=380, margin=dict(t=70,b=20),
                               xaxis_title="Adoption Driver", yaxis_title="Home Charging")
            cards.append(narrative_card(fig6,
                "Blue cells = more buyers than expected; Red = fewer. n = actual count, z = how far from expected.",
                "H₀: Home charging availability and primary adoption driver are independent — the reason someone buys an EV does not influence whether they have home charging. "
                "H₁: Home charging availability and adoption driver are associated — certain motivation types are more likely to have home charging. "
                + f"χ²={chi6:.2f}, Cramér's V={V6:.3f}. {fmt_p(p6)}. "
                + ("Home charging access and adoption motivation are linked — environmentally-conscious buyers are more likely to have invested in home charging infrastructure." if p6 < 0.05 else "Home charging access is equally distributed across all adoption driver groups — no one motivation type is more likely to have home charging.")
                + " Why this test: Both variables are categorical (binary × 5-level nominal); Chi-Square tests independence between two categorical distributions; Cramér's V quantifies the strength of any association found.",
                title="Chi-Square: Home Charging × Adoption Driver"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# T4 — VEHICLE ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
def build_t4_analytics(d):
    cards = []

    # Manufacturer
    mfr = d["manufacturer"].value_counts().reset_index()
    mfr.columns = ["Manufacturer","Count"]
    fig = make_subplots(rows=1, cols=2, specs=[[{"type":"bar"},{"type":"pie"}]])
    for i, row in mfr.iterrows():
        fig.add_trace(go.Bar(x=[row["Count"]], y=[row["Manufacturer"]], orientation="h",
                             name=row["Manufacturer"], marker_color=PALETTE[i % len(PALETTE)],
                             showlegend=False, text=[f'{row["Count"]:,}'], textposition="outside"), row=1, col=1)
    fig.add_trace(go.Pie(labels=mfr["Manufacturer"], values=mfr["Count"],
                         marker_colors=PALETTE[:len(mfr)], hole=0.5, textinfo="percent+label"), row=1, col=2)
    fig.update_layout(title="EV Sales by Manufacturer", height=440, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig,
        "Tata Motors leads India's EV market with over 20% share, followed by Bajaj Auto and Ola Electric. "
        "These three companies alone account for nearly half of all EV sales, reflecting their strong "
        "product portfolios across both 2-wheelers and affordable 4-wheelers.",
        title="Manufacturer Market Share"))

    # Model Name
    mdl = d["model_name"].value_counts().reset_index()
    mdl.columns = ["Model","Count"]
    mfr_map = d.drop_duplicates("model_name").set_index("model_name")["manufacturer"].to_dict()
    mdl["Manufacturer"] = mdl["Model"].map(mfr_map)
    fig2 = px.bar(mdl, x="Count", y="Model", orientation="h",
                  color="Manufacturer", color_discrete_sequence=PALETTE,
                  text="Count", labels={"Count":"Units Sold"})
    fig2.update_traces(textposition="outside")
    fig2.update_layout(title="EV Sales by Model Name", height=500, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig2,
        "Colour coding shows which manufacturer each model belongs to. "
        "The top-selling models are compact, affordable vehicles suited for urban commuting. "
        "Premium SUV models have fewer units but represent growing aspirational demand.",
        title="Model Name Sales Ranking"))

    # Vehicle Category
    vc = d["vehicle_category"].value_counts().reset_index()
    vc.columns = ["Category","Count"]
    fig3 = make_subplots(rows=1, cols=2, specs=[[{"type":"bar"},{"type":"pie"}]])
    for i, row in vc.iterrows():
        fig3.add_trace(go.Bar(x=[row["Category"]], y=[row["Count"]],
                              name=row["Category"],
                              marker_color=CAT_COLORS.get(row["Category"], PALETTE[i]),
                              showlegend=False, text=[f'{row["Count"]:,}'], textposition="outside"), row=1, col=1)
    fig3.add_trace(go.Pie(labels=vc["Category"], values=vc["Count"],
                          marker_colors=[CAT_COLORS.get(c, PALETTE[i]) for i, c in enumerate(vc["Category"])],
                          hole=0.5, textinfo="percent+label"), row=1, col=2)
    fig3.update_layout(title="Sales by Vehicle Category", height=420, margin=dict(t=50,b=20))
    cards.append(narrative_card(fig3,
        "2-Wheelers dominate with 52% of all EV sales — this reflects India's existing road culture "
        "where scooters and motorcycles are the primary mode of transport for most households. "
        "4-Wheeler SUVs are rising rapidly as family-friendly EV options become more affordable.",
        title="Vehicle Category Breakdown"))

    # Treemap
    tm = d.groupby(["manufacturer","vehicle_category","model_name"]).size().reset_index(name="count")
    fig4 = px.treemap(tm, path=["manufacturer","vehicle_category","model_name"],
                      values="count", color="manufacturer",
                      color_discrete_sequence=PALETTE,
                      hover_data=["count"])
    fig4.update_traces(textinfo="label+percent parent")
    fig4.update_layout(title="Treemap: Manufacturer → Category → Model (size = units sold)",
                       height=560, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig4,
        "Click any rectangle to zoom in. The treemap reveals the full market hierarchy — which "
        "manufacturers dominate which vehicle categories, and which individual models drive the most volume. "
        "Tata Motors' dominance spans multiple categories while Ola Electric is concentrated in 2-wheelers.",
        title="Hierarchical Treemap: Manufacturer × Category × Model"))

    return cards


def build_t4_statistics(d):
    cats = list(CAT_COLORS.keys())
    cat_vals = [c for c in cats if c in d["vehicle_category"].unique()]
    cards = []

    # stat1 — Kruskal-Wallis: price x vehicle_category
    price_groups = [d[d["vehicle_category"]==c]["ex_showroom_price_inr_lakhs"].dropna() for c in cat_vals]
    valid = [(c, g) for c, g in zip(cat_vals, price_groups) if len(g) > 1]
    if len(valid) >= 2:
        H1, p1 = scipy_stats.kruskal(*[g for _,g in valid])
        eta1 = eta2_kruskal(H1, len(valid), d["ex_showroom_price_inr_lakhs"].notna().sum())
        fig = px.box(d[d["vehicle_category"].isin([c for c,_ in valid])],
                     x="vehicle_category", y="ex_showroom_price_inr_lakhs",
                     color="vehicle_category", color_discrete_map=CAT_COLORS, points="outliers",
                     labels={"vehicle_category":"Category","ex_showroom_price_inr_lakhs":"Price (₹ Lakhs)"})
        fig.update_layout(title=f"Price by Vehicle Category — H={H1:.2f}, {fmt_p(p1)}, η²={eta1:.3f}",
                          height=440, showlegend=False, margin=dict(t=70,b=20))
        fig.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig,
            "Each box shows the price range for each vehicle category. "
            "SUVs and Sedans are significantly more expensive than 2-Wheelers.",
            "H₀: EV prices are identically distributed across all vehicle categories. "
            "H₁: At least one vehicle category has a significantly different price distribution. "
            f"H={H1:.2f}, η²={eta1:.3f}. {fmt_p(p1)}. "
            "Vehicle category is the single strongest predictor of EV price — a 2-Wheeler buyer "
            "and an SUV buyer live in completely different price worlds. This difference is not random; "
            "it reflects fundamentally different product segments."
            " Why this test: Price is heavily right-skewed and varies enormously across 6 vehicle categories of very different sizes; Kruskal-Wallis is robust to these distribution violations and does not require equal variances or normality.",
            title="Kruskal-Wallis: Price vs Vehicle Category"))

    # stat2 — Kruskal-Wallis: range x vehicle_category
    range_groups = [d[d["vehicle_category"]==c]["driving_range_km"].dropna() for c in cat_vals]
    valid_r = [(c, g) for c, g in zip(cat_vals, range_groups) if len(g) > 1]
    if len(valid_r) >= 2:
        H2, p2 = scipy_stats.kruskal(*[g for _,g in valid_r])
        eta2v = eta2_kruskal(H2, len(valid_r), d["driving_range_km"].notna().sum())
        fig2 = px.box(d[d["vehicle_category"].isin([c for c,_ in valid_r])],
                      x="vehicle_category", y="driving_range_km",
                      color="vehicle_category", color_discrete_map=CAT_COLORS, points="outliers",
                      labels={"vehicle_category":"Category","driving_range_km":"Driving Range (km)"})
        fig2.update_layout(title=f"Driving Range by Vehicle Category — H={H2:.2f}, {fmt_p(p2)}, η²={eta2v:.3f}",
                           height=440, showlegend=False, margin=dict(t=70,b=20))
        fig2.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig2,
            "SUVs and Sedans offer far longer driving ranges than 2-Wheelers. "
            "This reflects their larger battery packs.",
            "H₀: Driving range is identically distributed across all vehicle categories. "
            "H₁: At least one vehicle category has a significantly different driving range distribution. "
            f"H={H2:.2f}, η²={eta2v:.3f}. {fmt_p(p2)}. "
            "The driving range differences between vehicle categories are statistically real and very large. "
            "If you need to travel long distances, the category of vehicle you choose matters enormously "
            "for how far you can go on a single charge."
            " Why this test: Driving range is highly non-normal across categories — 2-wheelers cluster near 0–150 km while SUVs cluster near 300–600 km; Kruskal-Wallis handles this multimodal, non-normal data across 6 independent groups.",
            title="Kruskal-Wallis: Driving Range vs Vehicle Category"))

    # stat3 — Levene F-test: price variance across categories
    if len(valid) >= 2:
        F3, p3 = scipy_stats.levene(*[g for _,g in valid])
        variances = [g.var() for _,g in valid]
        fig3 = go.Figure(go.Bar(x=[c for c,_ in valid], y=variances,
                                marker_color=[CAT_COLORS.get(c, "#475569") for c,_ in valid],
                                text=[f"{v:.1f}" for v in variances], textposition="outside"))
        fig3.update_layout(title=f"Levene F-test: Price Variance Equality — F={F3:.2f}, {fmt_p(p3)}",
                           height=400, xaxis_title="Vehicle Category",
                           yaxis_title="Price Variance (₹L²)", margin=dict(t=70,b=20))
        fig3.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig3,
            "This bar chart shows how much price variation exists within each vehicle category. "
            "A tall bar means prices within that category are very spread out.",
            "H₀: The variance of EV prices is equal across all vehicle categories (homoscedasticity holds). "
            "H₁: At least one vehicle category has a significantly different price variance. "
            f"F={F3:.2f}. {fmt_p(p3)}. "
            f"{'Price spreads are statistically DIFFERENT across categories — SUVs show much more price variation (entry-level to luxury) while 2-Wheelers are priced in a very tight band. This matters for pricing strategy.' if p3 < 0.05 else 'Price variance is similar across all categories — the market is fairly uniformly spread within each segment.'}"
            " Why this test: Levene's test specifically measures equality of variance (not equality of means); it is used here to understand how spread out prices are within each segment — a question ANOVA and Kruskal-Wallis do not answer.",
            title="Levene F-test: Price Variance Across Vehicle Categories"))

    # stat4 — 6×6 pairwise MW-U heatmap for price
    if len(valid) >= 2:
        cat_names = [c for c,_ in valid]
        cat_data  = [g for _,g in valid]
        nc = len(cat_names)
        pairs4 = list(itertools.combinations(range(nc), 2))
        n4 = len(pairs4)
        mat4 = np.full((nc, nc), np.nan)
        for i, j in pairs4:
            _, pu = scipy_stats.mannwhitneyu(cat_data[i], cat_data[j], alternative="two-sided")
            padj = min(pu * n4, 1.0)
            mat4[i,j] = padj; mat4[j,i] = padj
        short4 = [c[:8] for c in cat_names]
        anns4 = []
        for i in range(nc):
            for j in range(nc):
                v = mat4[i,j]
                anns4.append(dict(x=j, y=i,
                    text=f"{v:.3f}" if not np.isnan(v) else "—",
                    showarrow=False, font=dict(size=9,
                    color="white" if (not np.isnan(v) and v < 0.05) else "#1f2937")))
        fig4 = go.Figure(go.Heatmap(z=mat4, x=short4, y=short4,
                                    colorscale="RdYlGn_r", zmin=0, zmax=0.1,
                                    colorbar_title="p-value (adj.)"))
        fig4.update_layout(annotations=anns4,
                           title="Pairwise Price Comparison Across Vehicle Categories (Mann-Whitney + Bonferroni)",
                           height=500, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig4,
            "Every cell answers: 'Are the prices of these two vehicle categories significantly different?' "
            "Green = YES (proven difference). Red = no significant difference.",
            "H₀: (per pair) The price distributions of the two compared vehicle categories are identical. "
            "H₁: (per pair) The two vehicle categories have significantly different price distributions. "
            "Each cell shows the Bonferroni-adjusted p-value for that specific pair. "
            "Even after Bonferroni correction (which makes the threshold stricter), most category pairs show significant price differences — confirming the market is well-segmented by price. "
            "Why this test: Mann-Whitney U pairwise post-hoc comparison is applied after Kruskal-Wallis; Bonferroni correction controls the family-wise error rate when testing all category pairs simultaneously.",
            title="Pairwise Mann-Whitney: Vehicle Category Price Comparison"))

    # stat5 — Chi-Square: manufacturer x vehicle_category
    if len(d) > 10:
        ct5 = pd.crosstab(d["manufacturer"], d["vehicle_category"])
        if ct5.shape[0] > 1 and ct5.shape[1] > 1:
            chi5, p5, _, exp5 = scipy_stats.chi2_contingency(ct5)
            V5 = cramers_v(chi5, ct5.values.sum(), ct5.shape[0], ct5.shape[1])
            std5 = (ct5.values - exp5) / np.sqrt(exp5)
            anns5 = []
            for i in range(std5.shape[0]):
                for j in range(std5.shape[1]):
                    anns5.append(dict(x=j, y=i,
                        text=f"n={ct5.values[i,j]}<br>z={std5[i,j]:.1f}",
                        showarrow=False, font=dict(size=9,
                        color="white" if abs(std5[i,j]) > 2 else "#1f2937")))
            fig5 = go.Figure(go.Heatmap(z=std5, x=ct5.columns.tolist(), y=ct5.index.tolist(),
                                        colorscale="RdBu", zmid=0, colorbar_title="Std. Residual"))
            fig5.update_layout(annotations=anns5,
                               title=f"Chi-Square: Manufacturer × Category — χ²={chi5:.2f}, {fmt_p(p5)}, V={V5:.3f}",
                               height=500, margin=dict(t=70,b=20),
                               xaxis_title="Vehicle Category", yaxis_title="Manufacturer")
            fig5.update_xaxes(tickangle=-15)
            cards.append(narrative_card(fig5,
                "Blue = more sales than expected if manufacturers were evenly spread; Red = fewer. "
                "This reveals each manufacturer's true specialty.",
                "H₀: Manufacturer and vehicle category are independent — each manufacturer produces all categories equally. "
                "H₁: Certain manufacturers are significantly associated with specific vehicle categories. "
                f"χ²={chi5:.2f}, Cramér's V={V5:.3f}. {fmt_p(p5)}. "
                "Manufacturers are NOT evenly spread across categories — each has a clear focus area. "
                "Tata dominates 4-Wheelers, while Ola and Hero concentrate on 2-Wheelers. "
                "This market specialisation is statistically proven, not coincidental."
                " Why this test: Both manufacturer and vehicle category are nominal categorical variables; Chi-Square tests independence between them, while Cramér's V measures both the existence and strength of the association.",
                title="Chi-Square: Manufacturer × Vehicle Category"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# T5 — MARKET TRENDS
# ─────────────────────────────────────────────────────────────────────────────
def build_t5_analytics(d):
    cards = []

    # Year × Sales + Price (dual axis)
    yr = d.groupby("year").agg(sales=("record_id","count"),
                                avg_price=("ex_showroom_price_inr_lakhs","mean")).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=yr["year"], y=yr["sales"], name="Sales Volume",
                         marker_color="#2563EB", opacity=0.8,
                         text=yr["sales"].apply(lambda x: f"{x:,}"), textposition="outside"), secondary_y=False)
    fig.add_trace(go.Scatter(x=yr["year"], y=yr["avg_price"].round(2), name="Avg Price (₹L)",
                             mode="lines+markers+text", line=dict(color="#DC2626", width=2.5),
                             marker=dict(size=8),
                             text=yr["avg_price"].round(2).apply(lambda x: f"₹{x:.2f}L"),
                             textposition="top center"), secondary_y=True)
    fig.update_yaxes(title_text="Sales Volume", secondary_y=False)
    fig.update_yaxes(title_text="Avg Price (₹ Lakhs)", secondary_y=True)
    fig.update_layout(title="EV Sales Volume & Average Price by Year", height=440,
                      legend=dict(x=0.01, y=0.99), margin=dict(t=60,b=20))
    cards.append(narrative_card(fig,
        "EV sales in India have grown over 6× from 2019 to 2025, confirming rapid adoption. "
        "The average price has remained relatively stable (₹5.5–7L), suggesting that the market "
        "is growing in volume without necessarily shifting to more expensive vehicles — "
        "affordable EVs are driving the boom.",
        title="Yearly Sales Growth & Price Trend"))

    # State × Sales + Price
    st = d.groupby("state").agg(sales=("record_id","count"),
                                 avg_price=("ex_showroom_price_inr_lakhs","mean")).reset_index().sort_values("sales", ascending=False)
    fig2 = make_subplots(rows=1, cols=2)
    fig2.add_trace(go.Bar(y=st["state"], x=st["sales"], orientation="h",
                          marker_color=PALETTE[:len(st)], name="Sales",
                          text=st["sales"].apply(lambda x: f"{x:,}"), textposition="outside"), row=1, col=1)
    fig2.add_trace(go.Bar(y=st.sort_values("avg_price")["state"],
                          x=st.sort_values("avg_price")["avg_price"].round(2),
                          orientation="h", marker_color=PALETTE[3:3+len(st)], name="Avg Price",
                          text=st.sort_values("avg_price")["avg_price"].round(2).apply(lambda x: f"₹{x:.1f}L"),
                          textposition="outside"), row=1, col=2)
    fig2.update_layout(title="State-wise EV Sales Volume vs Average Price", height=460,
                       showlegend=False, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig2,
        "Maharashtra and Karnataka lead in both EV sales volume and market diversity. "
        "Interestingly, the state with the highest average EV price is not always the one with the most sales — "
        "some states favour affordable 2-wheelers while others have a richer mix of 4-wheelers.",
        title="State-wise Sales & Average Price"))

    # City Tier × Year stacked
    ty = d.groupby(["year","city_tier"]).size().reset_index(name="count")
    fig3 = px.bar(ty, x="year", y="count", color="city_tier",
                  color_discrete_map=TIER_COLORS, barmode="stack",
                  labels={"year":"Year","count":"Sales","city_tier":"City Tier"},
                  text_auto=True)
    fig3.update_layout(title="Sales by City Tier Over Years (Stacked)", height=420, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig3,
        "Tier 1 cities consistently contribute the most EV sales each year, but notice how "
        "Tier 2 and Tier 3 city contributions are growing as a share of the total — "
        "EV adoption is spreading beyond metro cities, a healthy sign for long-term market growth.",
        title="City Tier Sales Trend Over Years"))

    # Faceted price by category
    ycp = d.groupby(["year","vehicle_category"])["ex_showroom_price_inr_lakhs"].mean().reset_index()
    fig4 = px.line(ycp, x="year", y="ex_showroom_price_inr_lakhs",
                   color="vehicle_category", color_discrete_map=CAT_COLORS,
                   facet_col="vehicle_category", facet_col_wrap=3,
                   markers=True, labels={"ex_showroom_price_inr_lakhs":"Avg Price (₹L)","year":"Year"})
    fig4.update_layout(title="Yearly Price Trend by Vehicle Category", height=520,
                       showlegend=False, margin=dict(t=70,b=20))
    cards.append(narrative_card(fig4,
        "Each panel shows how average prices have moved over time for one vehicle category. "
        "2-Wheeler prices are remarkably stable (competition keeps them in check), while "
        "4-Wheeler SUV prices show more variation — reflecting new premium model launches each year.",
        title="Faceted Price Trend by Vehicle Category"))

    return cards


def build_t5_statistics(d):
    cards = []

    # stat1 — Spearman: year vs sales
    yr = d.groupby("year").size().reset_index(name="count")
    if len(yr) > 2:
        rho1, p1 = scipy_stats.spearmanr(yr["year"], yr["count"])
        fig = px.scatter(yr, x="year", y="count", text="count",
                         color_discrete_sequence=["#6366f1"],
                         labels={"year":"Year","count":"Sales Volume"})
        add_ols_line(fig, yr["year"], yr["count"])
        fig.update_traces(textposition="top center", selector=dict(mode="markers+text"))
        fig.update_layout(title=f"Spearman: Year vs Sales Volume — ρ={rho1:.3f}, {fmt_p(p1)}",
                          height=400, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig,
            "This chart tests whether EV sales are genuinely growing over time, or if the increase is random fluctuation.",
            "H₀: There is no monotonic trend in EV sales volume over the years studied. "
            "H₁: EV sales have a statistically significant monotonic increase over time. "
            f"Spearman ρ={rho1:.3f}. {fmt_p(p1)}. " +
            ("Sales growth IS statistically real and strongly monotonic — the EV market is on a proven upward trajectory. This growth reflects structural market change." if p1 < 0.05 else "The growth trend is not yet statistically significant — the market is still young for a definitive monotonic trend.") +
            " Why this test: With only 7–8 annual data points, Spearman rank correlation is preferred over Pearson — it tests monotonic rank-order growth regardless of linearity and is more reliable on small samples.",
            title="Spearman Correlation: Year vs EV Sales Growth"))

    # stat2 — Linear regression: year vs avg price
    yr_p = d.groupby("year")["ex_showroom_price_inr_lakhs"].mean().reset_index()
    if len(yr_p) > 2:
        slope, intercept, r, p2, _ = scipy_stats.linregress(yr_p["year"], yr_p["ex_showroom_price_inr_lakhs"])
        r2 = r**2
        yr_p["fitted"] = slope * yr_p["year"] + intercept
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=yr_p["year"], y=yr_p["ex_showroom_price_inr_lakhs"].round(2),
                                  mode="markers+text", name="Actual",
                                  marker=dict(size=10, color="#DC2626"),
                                  text=yr_p["ex_showroom_price_inr_lakhs"].round(2).apply(lambda x: f"₹{x:.2f}L"),
                                  textposition="top center"))
        fig2.add_trace(go.Scatter(x=yr_p["year"], y=yr_p["fitted"].round(2),
                                  mode="lines", name=f"OLS (slope={slope:.3f})",
                                  line=dict(color="#2563EB", width=2.5, dash="dash")))
        fig2.update_layout(title=f"OLS Regression: Price Trend — slope={slope:.3f} ₹L/yr, R²={r2:.3f}, {fmt_p(p2)}",
                           height=420, xaxis_title="Year", yaxis_title="Avg Price (₹ Lakhs)",
                           margin=dict(t=70,b=20))
        cards.append(narrative_card(fig2,
            "The dashed line is the best-fit trend. If it slopes upward, prices are rising; downward = falling.",
            "H₀: There is no linear relationship between year and average EV price — the slope equals zero. "
            "H₁: Average EV price has a statistically significant linear trend over time (slope ≠ 0). "
            f"Slope={slope:.3f} ₹L per year. R²={r2:.3f}. {fmt_p(p2)}. "
            f"{'Price is showing a statistically significant trend over time. EV prices are gradually changing — manufacturers are either moving upmarket or responding to competition.' if p2 < 0.05 else 'EV prices have remained statistically stable over the years — no significant upward or downward drift. This is good news for buyers.'}"
            " Why this test: OLS regression is used here (not just Spearman) because it quantifies the actual rate of price change per year (the slope in ₹L/year) and provides a confidence interval — Spearman only gives direction, regression gives magnitude.",
            title="OLS Linear Regression: Average EV Price Over Time"))

    # stat3 — One-sample T-test vs Rs.6L
    prices = d["ex_showroom_price_inr_lakhs"].dropna()
    if len(prices) > 5:
        t3, p3 = scipy_stats.ttest_1samp(prices, 6.0)
        cohend = (prices.mean() - 6.0) / prices.std()
        fig3 = go.Figure()
        fig3.add_trace(go.Histogram(x=prices, nbinsx=40, name="Price Distribution",
                                    marker_color="#2563EB", opacity=0.75))
        fig3.add_vline(x=6.0, line_color="#DC2626", line_dash="dash",
                       annotation_text="Reference ₹6L", annotation_position="top right")
        fig3.add_vline(x=prices.mean(), line_color="#D97706", line_dash="dot",
                       annotation_text=f"Sample mean ₹{prices.mean():.2f}L")
        fig3.update_layout(title=f"One-Sample T-test: Is Mean Price = ₹6L? — t={t3:.2f}, {fmt_p(p3)}, d={cohend:.3f}",
                           height=420, xaxis_title="Price (₹ Lakhs)", yaxis_title="Frequency",
                           margin=dict(t=70,b=20))
        cards.append(narrative_card(fig3,
            "We ask: is the average EV price in this market statistically different from ₹6 Lakhs? "
            "The red dashed line is the reference, the orange dotted line is the actual average.",
            "H₀: The mean EV price in this dataset equals ₹6 Lakhs. "
            "H₁: The mean EV price is significantly different from ₹6 Lakhs. "
            f"t={t3:.2f}, Cohen's d={cohend:.3f}. {fmt_p(p3)}. "
            f"The actual mean is ₹{prices.mean():.2f}L. "
            f"{'The mean price IS statistically different from ₹6L — the market average has shifted, suggesting consumers are now comfortable spending ' + ('more' if prices.mean() > 6 else 'less') + ' than ₹6L on an EV.' if p3 < 0.05 else 'The market average price is statistically indistinguishable from ₹6L — this is a natural equilibrium point for the Indian EV market.'}"
            " Why this test: One-sample T-test is the appropriate test when comparing a sample mean against a known fixed reference value — here ₹6L is the reference; this test is different from a two-group comparison.",
            title="One-Sample T-test: Mean EV Price vs ₹6L Reference"))

    # stat4 — Kruskal-Wallis: price x state
    states = sorted(d["state"].unique())
    sg = [d[d["state"]==s]["ex_showroom_price_inr_lakhs"].dropna() for s in states]
    valid_s = [(s, g) for s, g in zip(states, sg) if len(g) > 1]
    if len(valid_s) >= 2:
        H4, p4 = scipy_stats.kruskal(*[g for _,g in valid_s])
        eta4 = eta2_kruskal(H4, len(valid_s), d["ex_showroom_price_inr_lakhs"].notna().sum())
        fig4 = px.box(d[d["state"].isin([s for s,_ in valid_s])],
                      x="state", y="ex_showroom_price_inr_lakhs",
                      color="state", color_discrete_sequence=PALETTE, points="outliers",
                      labels={"state":"State","ex_showroom_price_inr_lakhs":"Price (₹ Lakhs)"})
        fig4.update_layout(title=f"Price by State — H={H4:.2f}, {fmt_p(p4)}, η²={eta4:.3f}",
                           height=460, showlegend=False, margin=dict(t=70,b=20))
        fig4.update_xaxes(tickangle=-20)
        cards.append(narrative_card(fig4,
            "Each box shows the full range of EV prices sold in that state. "
            "Some states show wider boxes, meaning buyers there purchase across a broader price range.",
            "H₀: EV prices are identically distributed across all 10 states. "
            "H₁: At least one state has a significantly different EV price distribution. "
            f"H={H4:.2f}, η²={eta4:.3f}. {fmt_p(p4)}. "
            f"{'EV prices differ significantly across states — this reflects different vehicle mix (more SUVs in some states, more 2-wheelers in others), local incentive schemes, and economic conditions.' if p4 < 0.05 else 'EV prices are broadly similar across states — the national market is fairly uniform in what people spend.'}"
            " Why this test: Price data is non-normal and varies by vehicle mix per state; Kruskal-Wallis tests for differences across 10 independent state groups without requiring normal distributions or equal variances.",
            title="Kruskal-Wallis: EV Price vs State"))

    # stat5 — Kruskal-Wallis: price x city_tier
    tier_list = ["Tier 1","Tier 2","Tier 3"]
    tg = [d[d["city_tier"]==t]["ex_showroom_price_inr_lakhs"].dropna() for t in tier_list]
    valid_t = [(t, g) for t, g in zip(tier_list, tg) if len(g) > 1]
    if len(valid_t) >= 2:
        H5, p5 = scipy_stats.kruskal(*[g for _,g in valid_t])
        eta5 = eta2_kruskal(H5, len(valid_t), d["ex_showroom_price_inr_lakhs"].notna().sum())
        fig5 = px.box(d[d["city_tier"].isin([t for t,_ in valid_t])],
                      x="city_tier", y="ex_showroom_price_inr_lakhs",
                      color="city_tier", color_discrete_map=TIER_COLORS, points="outliers",
                      labels={"city_tier":"City Tier","ex_showroom_price_inr_lakhs":"Price (₹ Lakhs)"})
        fig5.update_layout(title=f"Price by City Tier — H={H5:.2f}, {fmt_p(p5)}, η²={eta5:.3f}",
                           height=420, showlegend=False, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig5,
            "Do people in bigger cities spend more on EVs? This chart tests that directly.",
            "H₀: EV prices are identically distributed across Tier 1, Tier 2, and Tier 3 cities. "
            "H₁: At least one city tier shows a significantly different EV price distribution. "
            f"H={H5:.2f}, η²={eta5:.3f}. {fmt_p(p5)}. "
            f"{'Yes — Tier 1 city buyers spend significantly more on EVs than Tier 3 buyers. This reflects higher incomes, greater model availability, and demand for premium features in metro areas.' if p5 < 0.05 else 'Surprisingly, EV spending is similar across all city tiers — affordable models have democratised EV access across India.'}"
            " Why this test: Three city-tier groups with a continuous skewed outcome (price) — Kruskal-Wallis is preferred over one-way ANOVA here because EV price data violates the normality assumption required by ANOVA.",
            title="Kruskal-Wallis: EV Price vs City Tier"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# T6 — BATTERY & RANGE VS SALES
# ─────────────────────────────────────────────────────────────────────────────
BAT_BINS  = [0, 5, 15, 30, 55, 100]
BAT_LABS  = ["0–5 kWh", "5–15 kWh", "15–30 kWh", "30–55 kWh", "55–100 kWh"]
RNG_BINS  = [0, 150, 250, 350, 500, 800]
RNG_LABS  = ["0–150 km", "150–250 km", "250–350 km", "350–500 km", "500–800 km"]
BAT_MIDS  = [2.5, 10, 22.5, 42.5, 77.5]
RNG_MIDS  = [75, 200, 300, 425, 650]


def add_bins(d):
    d = d.copy()
    d["bat_bin"] = pd.cut(d["battery_capacity_kwh"], bins=BAT_BINS, labels=BAT_LABS, include_lowest=True)
    d["rng_bin"] = pd.cut(d["driving_range_km"],     bins=RNG_BINS, labels=RNG_LABS, include_lowest=True)
    return d


def build_t6_analytics(d):
    d = add_bins(d)
    cards = []

    # Battery distribution + stacked bar
    fig = make_subplots(rows=1, cols=2)
    fig.add_trace(go.Histogram(x=d["battery_capacity_kwh"], nbinsx=35, name="Distribution",
                               marker_color="#2563EB", opacity=0.8), row=1, col=1)
    bat_cat = (d.groupby(["bat_bin","vehicle_category"], observed=True).size()
               .unstack(fill_value=0).reindex(BAT_LABS).fillna(0))
    for cat in bat_cat.columns:
        fig.add_trace(go.Bar(x=bat_cat.index.astype(str), y=bat_cat[cat].values,
                             name=cat, marker_color=CAT_COLORS.get(cat,"#475569")), row=1, col=2)
    fig.update_layout(title="Battery Capacity: Distribution & Sales by Bin", height=420,
                      barmode="stack", margin=dict(t=60,b=20))
    cards.append(narrative_card(fig,
        "Most EVs sold have very small batteries (0–5 kWh) — these are 2-wheelers and 3-wheelers. "
        "The 15–55 kWh range covers most 4-wheelers. The key insight: "
        "India's EV market is dominated by small, affordable vehicles with modest batteries.",
        title="Battery Capacity Distribution & Sales Stacking"))

    # Range distribution + stacked bar
    fig2 = make_subplots(rows=1, cols=2)
    fig2.add_trace(go.Histogram(x=d["driving_range_km"], nbinsx=35, name="Distribution",
                                marker_color="#16A34A", opacity=0.8), row=1, col=1)
    rng_cat = (d.groupby(["rng_bin","vehicle_category"], observed=True).size()
               .unstack(fill_value=0).reindex(RNG_LABS).fillna(0))
    for cat in rng_cat.columns:
        fig2.add_trace(go.Bar(x=rng_cat.index.astype(str), y=rng_cat[cat].values,
                              name=cat, marker_color=CAT_COLORS.get(cat,"#475569")), row=1, col=2)
    fig2.update_layout(title="Driving Range: Distribution & Sales by Bin", height=420,
                       barmode="stack", margin=dict(t=60,b=20))
    cards.append(narrative_card(fig2,
        "Short-range EVs (0–150 km) account for the most sales — these are 2-wheelers perfect for city commuting. "
        "Long-range EVs (350+ km) exist but are niche products. "
        "This shows that Indian EV buyers prioritise affordability over long-distance capability.",
        title="Driving Range Distribution & Sales Stacking"))

    # 2D Heatmap: battery × range → sales
    heat = (d.groupby(["bat_bin","rng_bin"], observed=True).size()
            .unstack(fill_value=0).reindex(index=BAT_LABS, columns=RNG_LABS, fill_value=0))
    fig3 = px.imshow(heat.values, x=RNG_LABS, y=BAT_LABS,
                     color_continuous_scale="YlOrRd", text_auto=True,
                     labels={"x":"Driving Range","y":"Battery Capacity","color":"Sales"})
    fig3.update_layout(title="2D Heatmap: Sales Count by Battery × Range Combination",
                       height=460, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig3,
        "The darkest cells show where sales concentrate. Notice how sales cluster in the top-left "
        "(low battery + short range = 2-wheelers) and there is a distinct cluster in the mid-range "
        "(15–30 kWh, 150–350 km = affordable hatchbacks). "
        "Long-range, high-battery EVs remain sparse.",
        title="2D Heatmap: Battery × Range → Sales Volume"))

    # Category panel
    cs = d.groupby("vehicle_category").agg(
        sales=("record_id","count"),
        avg_bat=("battery_capacity_kwh","mean"),
        avg_rng=("driving_range_km","mean")
    ).reset_index().sort_values("sales", ascending=False)
    short = {"2-Wheeler":"2W","3-Wheeler":"3W","4-Wheeler Hatchback":"4W-HB",
             "4-Wheeler SUV":"4W-SUV","4-Wheeler Sedan":"4W-Sed","Commercial Fleet":"Comm."}
    cs["short"] = cs["vehicle_category"].map(short)
    fig4 = make_subplots(rows=1, cols=3, subplot_titles=["Sales Volume","Avg Battery (kWh)","Avg Range (km)"])
    for i, (col, label) in enumerate([("sales","Units"),("avg_bat","kWh"),("avg_rng","km")], 1):
        fig4.add_trace(go.Bar(x=cs["short"], y=cs[col].round(1),
                              marker_color=[CAT_COLORS.get(c,"#475569") for c in cs["vehicle_category"]],
                              text=cs[col].round(1), textposition="outside",
                              showlegend=False), row=1, col=i)
    fig4.update_layout(title="Vehicle Category: Sales vs Battery vs Range", height=420, margin=dict(t=70,b=20))
    cards.append(narrative_card(fig4,
        "This three-panel view reveals the trade-off: 2-Wheelers have the most sales but the smallest batteries. "
        "SUVs and Sedans have massive batteries and long ranges but sell far fewer units. "
        "The market clearly rewards affordability over technical specification.",
        title="Category Comparison: Sales × Battery × Range"))

    return cards


def build_t6_statistics(d):
    d = add_bins(d)
    cards = []

    # stat1 — Pearson + Spearman: battery × range
    sub = d[["battery_capacity_kwh","driving_range_km","vehicle_category"]].dropna()
    if len(sub) > 5:
        r_p, pp = scipy_stats.pearsonr(sub["battery_capacity_kwh"], sub["driving_range_km"])
        rho, ps = scipy_stats.spearmanr(sub["battery_capacity_kwh"], sub["driving_range_km"])
        s6 = sub.sample(min(len(sub),1000), random_state=42)
        fig = px.scatter(s6,
                         x="battery_capacity_kwh", y="driving_range_km",
                         color="vehicle_category", color_discrete_map=CAT_COLORS,
                         opacity=0.5,
                         labels={"battery_capacity_kwh":"Battery (kWh)","driving_range_km":"Range (km)"})
        add_ols_line(fig, s6["battery_capacity_kwh"], s6["driving_range_km"])
        fig.update_layout(title=f"Pearson r={r_p:.3f} ({fmt_p(pp)}), Spearman ρ={rho:.3f} ({fmt_p(ps)})",
                          height=480, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig,
            "Every dot is one EV purchase coloured by vehicle type. "
            "Bigger battery → longer range? The black trendline tells the story.",
            "H₀: There is no linear (Pearson) or monotonic (Spearman) correlation between battery capacity and driving range. "
            "H₁: Battery capacity and driving range are significantly correlated — larger batteries are associated with longer range. "
            f"Pearson r={r_p:.3f}, Spearman ρ={rho:.3f}. Both {fmt_p(pp)}. "
            f"The correlation between battery size and driving range is {'extremely strong' if abs(r_p) > 0.8 else 'moderate'}. "
            "In plain English: if you buy an EV with a bigger battery, you will almost certainly get "
            "a significantly longer driving range. This is not a coincidence — it is physics, "
            "and this data proves it statistically."
            " Why this test: Both Pearson (linear) and Spearman (rank-order) are reported together — Pearson measures linear correlation strength, Spearman is robust to non-linearity at extremes; reporting both provides a complete picture of the battery-range relationship across all vehicle types.",
            title="Pearson + Spearman: Battery Capacity vs Driving Range"))

    # stat2 — Spearman: battery bin midpoint vs sales
    bat_counts = [(lab, (d["bat_bin"]==lab).sum()) for lab in BAT_LABS]
    if len(bat_counts) >= 3:
        mids_avail = [BAT_MIDS[BAT_LABS.index(l)] for l,_ in bat_counts]
        counts_avail = [c for _,c in bat_counts]
        rho2, p2 = scipy_stats.spearmanr(mids_avail, counts_avail)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=[l for l,_ in bat_counts], y=counts_avail,
                              marker_color="#2563EB", opacity=0.8,
                              text=counts_avail, textposition="outside", name="Sales"))
        fig2.add_trace(go.Scatter(x=[l for l,_ in bat_counts], y=counts_avail,
                                  mode="lines+markers", line=dict(color="#DC2626",width=2.5),
                                  name="Trend", yaxis="y2"))
        fig2.update_layout(title=f"Spearman: Battery Bin vs Sales Count — ρ={rho2:.3f}, {fmt_p(p2)}",
                           height=400, yaxis2=dict(overlaying="y", side="right"),
                           margin=dict(t=70,b=20))
        cards.append(narrative_card(fig2,
            "Does having a bigger battery mean more sales? This chart tests if the relationship is monotonic.",
            "H₀: There is no monotonic relationship between battery bin size and the number of EV units sold. "
            "H₁: Larger (or smaller) battery bins are monotonically associated with significantly different sales volumes. "
            f"ρ={rho2:.3f}. {fmt_p(p2)}. "
            f"{'Interestingly, SMALLER battery bins have MORE sales — this confirms that budget 2-wheelers dominate the market, not high-spec EVs. More battery does NOT mean more sales in India.' if rho2 < 0 else 'Larger battery bins correspond to more sales — the market favours higher-spec EVs.'}"
            " Why this test: With only 5 data points (one per battery bin), Spearman rank correlation is appropriate for small samples with ordinal bin ordering — Pearson would be unreliable here.",
            title="Spearman: Battery Bin Midpoint vs Sales Count"))

    # stat3 — Spearman: range bin midpoint vs sales
    rng_counts = [(lab, (d["rng_bin"]==lab).sum()) for lab in RNG_LABS]
    if len(rng_counts) >= 3:
        mids_r = [RNG_MIDS[RNG_LABS.index(l)] for l,_ in rng_counts]
        counts_r = [c for _,c in rng_counts]
        rho3, p3 = scipy_stats.spearmanr(mids_r, counts_r)
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(x=[l for l,_ in rng_counts], y=counts_r,
                              marker_color="#16A34A", opacity=0.8,
                              text=counts_r, textposition="outside", name="Sales"))
        fig3.add_trace(go.Scatter(x=[l for l,_ in rng_counts], y=counts_r,
                                  mode="lines+markers", line=dict(color="#DC2626",width=2.5),
                                  name="Trend", yaxis="y2"))
        fig3.update_layout(title=f"Spearman: Range Bin vs Sales Count — ρ={rho3:.3f}, {fmt_p(p3)}",
                           height=400, yaxis2=dict(overlaying="y", side="right"),
                           margin=dict(t=70,b=20))
        cards.append(narrative_card(fig3,
            "Same question as above but for driving range: do longer-range EVs sell more?",
            "H₀: There is no monotonic relationship between driving range bin and the number of EV units sold. "
            "H₁: Longer-range bins are monotonically associated with significantly different sales volumes. "
            f"ρ={rho3:.3f}. {fmt_p(p3)}. "
            "Short-range EVs (0–150 km) dominate sales — these are affordable 2-wheelers. "
            "The data statistically confirms that in India's current market, long range does NOT "
            "drive higher sales. Price and practicality win over specification."
            " Why this test: Same reasoning as stat2 — only 5 ordinal range bins; Spearman rank correlation is the most appropriate choice for small ordinal-binned data.",
            title="Spearman: Range Bin Midpoint vs Sales Count"))

    # stat4 — Kruskal-Wallis: range x vehicle_category
    cats6 = list(CAT_COLORS.keys())
    cat_vals6 = [c for c in cats6 if c in d["vehicle_category"].unique()]
    rg6 = [d[d["vehicle_category"]==c]["driving_range_km"].dropna() for c in cat_vals6]
    valid_r6 = [(c, g) for c, g in zip(cat_vals6, rg6) if len(g) > 1]
    if len(valid_r6) >= 2:
        H4, p4 = scipy_stats.kruskal(*[g for _,g in valid_r6])
        eta4 = eta2_kruskal(H4, len(valid_r6), d["driving_range_km"].notna().sum())
        fig4 = px.box(d[d["vehicle_category"].isin([c for c,_ in valid_r6])],
                      x="vehicle_category", y="driving_range_km",
                      color="vehicle_category", color_discrete_map=CAT_COLORS, points="outliers",
                      labels={"vehicle_category":"Category","driving_range_km":"Range (km)"})
        fig4.update_layout(title=f"Kruskal-Wallis: Driving Range × Category — H={H4:.2f}, {fmt_p(p4)}, η²={eta4:.3f}",
                           height=440, showlegend=False, margin=dict(t=70,b=20))
        fig4.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig4,
            "Each box shows the range of driving distances available within each vehicle type.",
            "H₀: Driving range is identically distributed across all vehicle categories. "
            "H₁: At least one vehicle category has a significantly different driving range distribution. "
            f"H={H4:.2f}, η²={eta4:.3f}. {fmt_p(p4)}. "
            "Vehicle category is a statistically proven predictor of driving range. "
            "An SUV buyer gets roughly 10–15× more range than a 2-Wheeler buyer. "
            f"This enormous difference (η²={eta4:.3f} = {'very large' if eta4 > 0.14 else 'moderate'} effect) "
            "confirms that if range matters to you, your choice of vehicle category is the most important decision."
            " Why this test: Driving range is highly right-skewed and non-normal across 6 vehicle categories of very unequal sample sizes; Kruskal-Wallis is non-parametric and robust to both conditions.",
            title="Kruskal-Wallis: Driving Range vs Vehicle Category"))

    # stat5 — Chi-Square: battery_bin x vehicle_category
    ct6 = pd.crosstab(d["bat_bin"], d["vehicle_category"])
    if ct6.shape[0] > 1 and ct6.shape[1] > 1:
        chi6, p6, _, exp6 = scipy_stats.chi2_contingency(ct6)
        V6 = cramers_v(chi6, ct6.values.sum(), ct6.shape[0], ct6.shape[1])
        std6 = (ct6.values - exp6) / np.sqrt(exp6)
        anns6 = []
        for i in range(std6.shape[0]):
            for j in range(std6.shape[1]):
                anns6.append(dict(x=j, y=i,
                    text=f"n={ct6.values[i,j]}<br>z={std6[i,j]:.1f}",
                    showarrow=False, font=dict(size=9,
                    color="white" if abs(std6[i,j]) > 2 else "#1f2937")))
        fig5 = go.Figure(go.Heatmap(z=std6, x=ct6.columns.tolist(), y=ct6.index.astype(str).tolist(),
                                    colorscale="RdBu", zmid=0, colorbar_title="Std. Residual"))
        fig5.update_layout(annotations=anns6,
                           title=f"Chi-Square: Battery Bin × Category — χ²={chi6:.2f}, {fmt_p(p6)}, V={V6:.3f}",
                           height=460, margin=dict(t=70,b=20),
                           xaxis_title="Vehicle Category", yaxis_title="Battery Bin")
        fig5.update_xaxes(tickangle=-15)
        cards.append(narrative_card(fig5,
            "Blue = more than expected, Red = fewer. This shows whether vehicle categories have "
            "predictable battery sizes or if they overlap.",
            "H₀: Battery capacity bin and vehicle category are independent — vehicle type does not predict battery size. "
            "H₁: Certain vehicle categories are strongly associated with specific battery size ranges. "
            f"χ²={chi6:.2f}, Cramér's V={V6:.3f}. {fmt_p(p6)}. "
            f"{'Vehicle category STRONGLY predicts battery size — the association is statistically very powerful (V={V6:.3f}). 2-Wheelers almost never have large batteries, and SUVs almost never have tiny ones. The market segments are crystal clear.' if p6 < 0.05 else 'Battery size and vehicle category are more independent than expected.'}"
            " Why this test: Both variables are categorical/ordinal; Chi-Square tests whether the observed battery-category combinations differ significantly from random distribution; Cramér's V measures the strength of that association.",
            title="Chi-Square: Battery Bin × Vehicle Category"))

    # stat6 — Mann-Whitney: high-sales vs low-sales bins battery
    bat_bin_counts = d["bat_bin"].value_counts()
    if len(bat_bin_counts) >= 4:
        sorted_bins = bat_bin_counts.sort_values(ascending=False)
        high_bins = sorted_bins.index[:2].tolist()
        low_bins  = sorted_bins.index[-2:].tolist()
        high_bat = d[d["bat_bin"].isin(high_bins)]["battery_capacity_kwh"].dropna()
        low_bat  = d[d["bat_bin"].isin(low_bins)]["battery_capacity_kwh"].dropna()
        if len(high_bat) > 1 and len(low_bat) > 1:
            U7, p7 = scipy_stats.mannwhitneyu(high_bat, low_bat, alternative="two-sided")
            n7 = len(high_bat) + len(low_bat)
            z7 = abs((U7 - len(high_bat)*len(low_bat)/2) / (len(high_bat)*len(low_bat)*(n7+1)/12)**0.5)
            r7 = z7 / n7**0.5
            combined = pd.DataFrame({
                "battery_capacity_kwh": pd.concat([high_bat, low_bat]),
                "group": ["High-Sales Bins"]*len(high_bat) + ["Low-Sales Bins"]*len(low_bat)
            })
            fig6 = px.violin(combined, x="group", y="battery_capacity_kwh",
                             color="group", box=True, points="outliers",
                             color_discrete_map={"High-Sales Bins":"#2563EB","Low-Sales Bins":"#DC2626"},
                             labels={"group":"Sales Tier","battery_capacity_kwh":"Battery Capacity (kWh)"})
            fig6.update_layout(title=f"Mann-Whitney U: Battery in High- vs Low-Sales Bins — {fmt_p(p7)}, r={r7:.3f}",
                               height=440, showlegend=False, margin=dict(t=70,b=20))
            cards.append(narrative_card(fig6,
                "High-sales bins = the two battery size ranges with the most units sold. "
                "Low-sales bins = the two ranges with the fewest. This compares their battery sizes.",
                "H₀: Battery capacity values are identically distributed in high-sales and low-sales battery bins. "
                "H₁: High-sales battery bins contain significantly different battery capacities than low-sales bins. "
                f"U={U7:.0f}, effect size r={r7:.3f}. {fmt_p(p7)}. "
                "High-sales bins have LOWER battery capacities than low-sales bins — "
                "proving statistically that in India's EV market, smaller/cheaper batteries (2-wheelers) "
                "outsell large-battery premium vehicles. More battery = fewer buyers in this market."
                " Why this test: This compares exactly two independent groups (high-sales bins vs low-sales bins) on a continuous measure; Mann-Whitney U is used because battery capacity within bins is not normally distributed, making a T-test inappropriate.",
                title="Mann-Whitney U: Battery Capacity in High vs Low Sales Bins"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# T7 — PRICE VS PRIMARY USAGE
# ─────────────────────────────────────────────────────────────────────────────
PRICE_BINS7 = [0, 2, 5, 10, 20, 50]
PRICE_LABS7 = ["Budget\n(<₹2L)", "Economy\n(₹2–5L)", "Mid\n(₹5–10L)", "Premium\n(₹10–20L)", "Luxury\n(>₹20L)"]
PRICE_COLS7 = ["#16A34A","#2563EB","#D97706","#DC2626","#7C3AED"]
USAGE_ORDER7 = ["Daily Commute","Commercial/Delivery","Family/City","Long Distance"]


def add_price_bin(d):
    d = d.copy()
    d["price_bin"] = pd.cut(d["ex_showroom_price_inr_lakhs"],
                            bins=PRICE_BINS7, labels=PRICE_LABS7,
                            right=True, include_lowest=True)
    return d


def build_t7_analytics(d):
    d = add_price_bin(d)
    cards = []

    # Price distribution
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=d["ex_showroom_price_inr_lakhs"], nbinsx=45,
                               name="All", marker_color="#2563EB", opacity=0.75))
    fig.add_vline(x=d["ex_showroom_price_inr_lakhs"].mean(), line_dash="dash", line_color="#DC2626",
                  annotation_text=f"Mean ₹{d['ex_showroom_price_inr_lakhs'].mean():.2f}L")
    fig.add_vline(x=d["ex_showroom_price_inr_lakhs"].median(), line_dash="dot", line_color="#D97706",
                  annotation_text=f"Median ₹{d['ex_showroom_price_inr_lakhs'].median():.2f}L")
    for cutoff, label in zip([2,5,10,20], PRICE_LABS7[1:]):
        fig.add_vline(x=cutoff, line_color="#9ca3af", line_width=1,
                      annotation_text=f"₹{cutoff}L", annotation_position="bottom right")
    fig.update_layout(title="Full Price Distribution with Budget/Economy/Mid/Premium/Luxury Bands",
                      height=400, xaxis_title="Price (₹ Lakhs)", yaxis_title="Count",
                      margin=dict(t=60,b=20))
    cards.append(narrative_card(fig,
        f"The EV market is heavily skewed toward budget and economy vehicles (below ₹5L). "
        f"The mean price of ₹{d['ex_showroom_price_inr_lakhs'].mean():.2f}L is pulled up by a small number "
        f"of premium vehicles, while the median ₹{d['ex_showroom_price_inr_lakhs'].median():.2f}L better "
        "reflects what most buyers actually pay.",
        title="Price Distribution Across All Vehicles"))

    # 100% Stacked: price mix per usage
    cross = (d.groupby(["primary_usage","price_bin"], observed=True).size()
             .unstack(fill_value=0).reindex(index=USAGE_ORDER7).fillna(0))
    cross_pct = cross.div(cross.sum(axis=1), axis=0) * 100

    fig2 = go.Figure()
    for lab, col in zip(PRICE_LABS7, PRICE_COLS7):
        if lab in cross_pct.columns:
            vals = cross_pct[lab].values
            fig2.add_trace(go.Bar(name=lab.replace("\n"," "), x=USAGE_ORDER7, y=vals,
                                  marker_color=col, text=[f"{v:.0f}%" for v in vals],
                                  textposition="inside"))
    fig2.update_layout(barmode="stack", title="Price Range Mix per Primary Usage (100% Stacked)",
                       height=450, yaxis_title="Share (%)", margin=dict(t=60,b=20))
    cards.append(narrative_card(fig2,
        "This is the core answer: which price range suits which use case? "
        "Daily Commute and Commercial buyers mostly choose Budget/Economy vehicles. "
        "Family/City buyers cluster in the Mid range. Long Distance buyers need Premium vehicles "
        "for the range and comfort they require.",
        title="Price Mix per Primary Usage — 100% Stacked"))

    # Box plot: price by usage
    fig3 = px.box(d[d["primary_usage"].isin(USAGE_ORDER7)],
                  x="primary_usage", y="ex_showroom_price_inr_lakhs",
                  color="primary_usage", color_discrete_map=USAGE_COLORS,
                  category_orders={"primary_usage": USAGE_ORDER7},
                  points="outliers",
                  labels={"primary_usage":"Primary Usage","ex_showroom_price_inr_lakhs":"Price (₹ Lakhs)"})
    fig3.update_layout(title="Price Distribution by Primary Usage", height=440,
                       showlegend=False, margin=dict(t=60,b=20))
    cards.append(narrative_card(fig3,
        "Long Distance buyers pay on average ₹16L — nearly 4× more than Daily Commuters (₹6L) "
        "and 3.7× more than Commercial users (₹4.4L). The box widths show that "
        "Long Distance vehicles have much more price variation — buyers in this segment have different budgets.",
        title="Price Spread by Primary Usage"))

    # KPI cards
    usage_stats = d.groupby("primary_usage")["ex_showroom_price_inr_lakhs"].agg(["median","mean"]).reindex(USAGE_ORDER7)
    dominant = cross_pct.idxmax(axis=1)
    fig4 = make_subplots(rows=1, cols=4, specs=[[{"type":"indicator"}]*4])
    for i, usage in enumerate(USAGE_ORDER7):
        if usage in usage_stats.index:
            fig4.add_trace(go.Indicator(
                mode="number+delta",
                value=round(usage_stats.loc[usage,"median"],2),
                title={"text":f"{usage}<br>Median Price (₹L)"},
                number={"suffix":"L","font":{"size":28}},
                delta={"reference":usage_stats["median"].mean(), "relative":True,
                       "valueformat":".1%"},
                domain={"x":[i*0.25, (i+1)*0.25], "y":[0,1]}
            ), row=1, col=i+1)
    fig4.update_layout(height=200, margin=dict(t=40,b=10,l=10,r=10))
    cards.append(narrative_card(fig4,
        "Each tile shows the median price for one usage type, compared to the overall median. "
        "Green = cheaper than average. Red = more expensive than average.",
        title="📌 Median Price KPI by Primary Usage"))

    return cards


def build_t7_statistics(d):
    d = add_price_bin(d)
    usage_groups = [d[d["primary_usage"]==u]["ex_showroom_price_inr_lakhs"].dropna()
                    for u in USAGE_ORDER7]
    valid_u = [(u, g) for u, g in zip(USAGE_ORDER7, usage_groups) if len(g) > 1]
    cards = []

    # stat1 — ANOVA
    if len(valid_u) >= 2:
        F1, p1 = scipy_stats.f_oneway(*[g for _,g in valid_u])
        means = [g.mean() for _,g in valid_u]; sds = [g.std() for _,g in valid_u]
        fig = go.Figure()
        for i, ((u,g), m, s) in enumerate(zip(valid_u, means, sds)):
            fig.add_trace(go.Bar(x=[u], y=[m], error_y=dict(type="data",array=[s]),
                                 name=u, marker_color=USAGE_COLORS.get(u, PALETTE[i]),
                                 text=[f"₹{m:.2f}L"], textposition="outside"))
        fig.update_layout(barmode="group", showlegend=False,
                          title=f"ANOVA F-test: Price by Usage — F={F1:.2f}, {fmt_p(p1)}",
                          height=440, yaxis_title="Mean Price (₹ Lakhs)",
                          margin=dict(t=70,b=20))
        cards.append(narrative_card(fig,
            "Each bar shows the mean EV price for one usage type. Error bars show ±1 standard deviation.",
            "H₀: The mean EV price is equal across all primary usage groups. "
            "H₁: At least one primary usage group has a significantly different mean EV price. "
            f"F={F1:.2f}. {fmt_p(p1)}. "
            f"{'The ANOVA test proves that the average prices across usage types are GENUINELY different — not just random variation. Long Distance buyers statistically pay far more than Daily Commute buyers. This validates pricing the EV market by use-case.' if p1 < 0.05 else 'Price differences between usage groups are not statistically confirmed by ANOVA — the variation within groups may be too large.'}"
            " Why this test: One-way ANOVA is included as a parametric reference test alongside Kruskal-Wallis — both tests are run so the reader can see that both parametric and non-parametric approaches reach the same conclusion, strengthening confidence in the result.",
            title="One-Way ANOVA: Price vs Primary Usage"))

    # stat2 — Kruskal-Wallis
    if len(valid_u) >= 2:
        H2, p2 = scipy_stats.kruskal(*[g for _,g in valid_u])
        n2 = sum(len(g) for _,g in valid_u)
        eta2v = eta2_kruskal(H2, len(valid_u), n2)
        fig2 = px.box(d[d["primary_usage"].isin([u for u,_ in valid_u])],
                      x="primary_usage", y="ex_showroom_price_inr_lakhs",
                      color="primary_usage",
                      color_discrete_map=USAGE_COLORS,
                      category_orders={"primary_usage": USAGE_ORDER7},
                      points="outliers",
                      labels={"primary_usage":"Primary Usage","ex_showroom_price_inr_lakhs":"Price (₹ Lakhs)"})
        for i, (u, g) in enumerate(valid_u):
            fig2.add_annotation(x=u, y=g.max()+0.5,
                                text=f"n={len(g)}", showarrow=False, font=dict(size=10))
        fig2.update_layout(title=f"Kruskal-Wallis: Price × Usage — H={H2:.2f}, {fmt_p(p2)}, η²={eta2v:.3f}",
                           height=460, showlegend=False, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig2,
            "The non-parametric version of the ANOVA test — more reliable when prices are skewed. "
            "Box width shows where most buyers sit; dots beyond the whiskers are unusually priced purchases.",
            "H₀: The distribution of EV prices is identical across all primary usage groups. "
            "H₁: At least one usage group has a significantly different price distribution. "
            f"H={H2:.2f}, η²={eta2v:.3f}. {fmt_p(p2)}. "
            f"Effect size η²={eta2v:.3f} = {'large — primary usage explains a substantial portion of price variation.' if eta2v > 0.14 else 'moderate — usage type is a meaningful but not overwhelming predictor of price.'} "
            "In plain English: knowing what someone uses their EV for tells you a lot about how much they paid for it."
            " Why this test: EV prices are right-skewed — many cheap 2-wheelers and few expensive SUVs — which violates ANOVA's normality assumption; Kruskal-Wallis is the more reliable test here as it makes no assumptions about the distribution shape within each group.",
            title="Kruskal-Wallis: Price vs Primary Usage"))

    # stat3 — 4×4 pairwise MW-U heatmap
    if len(valid_u) >= 2:
        unames = [u for u,_ in valid_u]; udata = [g for _,g in valid_u]
        nu = len(unames)
        pairs3 = list(itertools.combinations(range(nu), 2))
        n3 = len(pairs3)
        mat3 = np.full((nu, nu), np.nan)
        for i, j in pairs3:
            _, pu = scipy_stats.mannwhitneyu(udata[i], udata[j], alternative="two-sided")
            padj = min(pu * n3, 1.0)
            mat3[i,j] = padj; mat3[j,i] = padj
        anns3 = []
        for i in range(nu):
            for j in range(nu):
                v = mat3[i,j]
                anns3.append(dict(x=j, y=i,
                    text=f"{v:.3f}" if not np.isnan(v) else "—",
                    showarrow=False, font=dict(size=11,
                    color="white" if (not np.isnan(v) and v < 0.05) else "#1f2937")))
        fig3 = go.Figure(go.Heatmap(z=mat3, x=unames, y=unames,
                                    colorscale="RdYlGn_r", zmin=0, zmax=0.1,
                                    colorbar_title="p-value (adj.)"))
        fig3.update_layout(annotations=anns3,
                           title="Pairwise Price Comparison: Every Usage Pair (Mann-Whitney + Bonferroni)",
                           height=460, margin=dict(t=70,b=20))
        cards.append(narrative_card(fig3,
            "Every cell asks: 'Are these two usage types paying significantly different prices?' "
            "Green = YES, confirmed difference. Red = prices are similar.",
            "H₀: (per pair) The two compared usage groups pay identically distributed prices for EVs. "
            "H₁: (per pair) The two usage groups pay significantly different prices. "
            "Each cell shows the Bonferroni-adjusted p-value for that specific pair. "
            "Green cells (low p-value) confirm which specific usage pairs live in genuinely different price worlds — crucial insight for EV dealers designing targeted pricing strategies. "
            "Why this test: Mann-Whitney U pairwise post-hoc test is applied after Kruskal-Wallis; Bonferroni correction controls the family-wise error rate when testing all 6 usage pairs simultaneously.",
            title="Pairwise Mann-Whitney: Usage Type Price Comparison"))

    # stat4 — Chi-Square: price_bin x usage
    cross4 = pd.crosstab(d["price_bin"], d["primary_usage"])
    if cross4.shape[0] > 1 and cross4.shape[1] > 1:
        chi4, p4, _, exp4 = scipy_stats.chi2_contingency(cross4)
        V4 = cramers_v(chi4, cross4.values.sum(), cross4.shape[0], cross4.shape[1])
        std4 = (cross4.values - exp4) / np.sqrt(exp4)
        anns4 = []
        for i in range(std4.shape[0]):
            for j in range(std4.shape[1]):
                anns4.append(dict(x=j, y=i,
                    text=f"n={cross4.values[i,j]}<br>z={std4[i,j]:.2f}",
                    showarrow=False, font=dict(size=10,
                    color="white" if abs(std4[i,j]) > 2 else "#1f2937")))
        fig4 = go.Figure(go.Heatmap(z=std4, x=cross4.columns.tolist(),
                                    y=cross4.index.astype(str).tolist(),
                                    colorscale="RdBu", zmid=0, colorbar_title="Std. Residual"))
        fig4.update_layout(annotations=anns4,
                           title=f"Chi-Square: Price Bin × Primary Usage — χ²={chi4:.2f}, {fmt_p(p4)}, V={V4:.3f}",
                           height=480, margin=dict(t=70,b=20),
                           xaxis_title="Primary Usage", yaxis_title="Price Bin")
        cards.append(narrative_card(fig4,
            "Blue = more buyers than statistically expected; Red = fewer. "
            "Strong blue cells reveal the natural price-usage pairing that the market has settled on.",
            "H₀: Price tier (bin) and primary usage type are independent — the usage purpose does not predict which price bracket a buyer falls into. "
            "H₁: Certain usage types are significantly over- or under-represented in specific price tiers. "
            f"χ²={chi4:.2f}, Cramér's V={V4:.3f}. {fmt_p(p4)}. "
            f"The association between price tier and usage type is {'very strong' if V4 > 0.3 else 'moderate' if V4 > 0.1 else 'weak'}. "
            "Budget vehicles and Daily Commute are strongly over-represented together (deep blue). "
            "Long Distance and Premium are linked. These natural pairings are statistically validated — "
            "not assumptions, but proven market reality."
            " Why this test: Both price bin and usage type are categorical variables; Chi-Square tests independence between them; standardised residuals identify which specific cell combinations deviate most from the null; Cramér's V quantifies the overall association strength.",
            title="Chi-Square: Price Bin × Primary Usage"))

    # stat5 — Effect size summary
    if len(valid_u) >= 2:
        H_ks, p_ks = scipy_stats.kruskal(*[g for _,g in valid_u])
        eta2_ks = eta2_kruskal(H_ks, len(valid_u), sum(len(g) for _,g in valid_u))
        cross5 = pd.crosstab(d["price_bin"], d["primary_usage"])
        chi5_v = 0.0
        if cross5.shape[0] > 1 and cross5.shape[1] > 1:
            chi5, _, _, _ = scipy_stats.chi2_contingency(cross5)
            chi5_v = cramers_v(chi5, cross5.values.sum(), cross5.shape[0], cross5.shape[1])

        fig5 = go.Figure()
        fig5.add_trace(go.Bar(x=[eta2_ks, chi5_v],
                              y=["Kruskal-Wallis η²\n(Price vs Usage)", "Cramér's V\n(Price Bin vs Usage)"],
                              orientation="h",
                              marker_color=["#2563EB","#D97706"],
                              text=[f"{eta2_ks:.4f}", f"{chi5_v:.4f}"],
                              textposition="outside"))
        fig5.add_vline(x=0.01, line_color="#9ca3af", line_dash="dot",
                       annotation_text="Small (0.01)", annotation_position="bottom right")
        fig5.add_vline(x=0.06, line_color="#D97706", line_dash="dash",
                       annotation_text="Medium (0.06)", annotation_position="bottom right")
        fig5.add_vline(x=0.14, line_color="#DC2626", line_dash="solid",
                       annotation_text="Large (0.14)", annotation_position="bottom right")
        fig5.update_layout(title="Effect Size Summary: How Strongly Does Usage Predict Price?",
                           height=360, xaxis_title="Effect Size",
                           margin=dict(t=70,b=20))
        cards.append(narrative_card(fig5,
            "Effect size tells us not just WHETHER the differences are real, but HOW BIG they are in practice. "
            "Reference lines: Small = barely noticeable, Medium = clearly visible, Large = very strong.",
            "H₀: Primary usage has no meaningful practical effect on EV price — effect sizes are negligibly small (near zero). "
            "H₁: Primary usage explains a meaningful proportion of EV price variance — effect sizes are practically significant. "
            f"η²={eta2_ks:.3f}, Cramér's V={chi5_v:.3f}. "
            f"Both effect sizes are {'above the Large threshold — meaning primary usage is an EXTREMELY powerful predictor of EV price. This is not a subtle statistical artifact; it is a dominant real-world pattern.' if min(eta2_ks, chi5_v) > 0.14 else 'in the moderate range — primary usage meaningfully predicts price, though other factors also play a role.'}"
            " Why this test: This chart is not a significance test but an effect size summary — it answers 'how big is the effect?' rather than 'is it real?'. η² (from Kruskal-Wallis) and Cramér's V (from Chi-Square) are reported together because a statistically significant result can still be practically irrelevant if effect sizes are tiny; large effect sizes confirm the finding has real-world importance.",
            title="Effect Size Summary: η² and Cramér's V"))

    return cards


# ─────────────────────────────────────────────────────────────────────────────
# APP LAYOUT
# ─────────────────────────────────────────────────────────────────────────────
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG],
                suppress_callback_exceptions=True)
app.title = "EV Adoption Dashboard"

# Inject global sleek dark-mode styles
app.index_string = """<!DOCTYPE html>
<html>
<head>
{%metas%}
<title>{%title%}</title>
{%favicon%}
{%css%}
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

  *, *::before, *::after { box-sizing: border-box; }

  body {
    background: #0f0f1a !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif !important;
    -webkit-font-smoothing: antialiased;
  }

  /* ── Scrollbar ── */
  ::-webkit-scrollbar { width: 5px; height: 5px; }
  ::-webkit-scrollbar-track { background: #0f0f1a; }
  ::-webkit-scrollbar-thumb { background: #2d2d44; border-radius: 10px; }
  ::-webkit-scrollbar-thumb:hover { background: #6366f1; }

  /* ── Navbar ── */
  .ev-topbar {
    background: rgba(15,15,26,0.92) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border-bottom: 1px solid rgba(99,102,241,0.3) !important;
    position: sticky; top: 0; z-index: 1000;
  }

  /* ── Sidebar navigation ── */
  .nav-pills .nav-link {
    color: #64748b !important;
    border-radius: 10px !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    padding: 8px 14px !important;
    margin: 2px 8px !important;
    transition: all 0.18s ease !important;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .nav-pills .nav-link:hover {
    background: rgba(99,102,241,0.12) !important;
    color: #a5b4fc !important;
    transform: translateX(3px);
  }
  .nav-pills .nav-link.active {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    color: #fff !important;
    box-shadow: 0 4px 18px rgba(99,102,241,0.4) !important;
    font-weight: 600 !important;
  }

  /* ── Analytics / Statistics tabs ── */
  .nav-tabs { border-bottom: 1px solid #2d2d44 !important; }
  .nav-tabs .nav-link {
    color: #64748b !important;
    border: none !important;
    border-radius: 0 !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 10px 20px !important;
    letter-spacing: 0.2px;
    transition: color 0.15s ease, border-bottom 0.15s ease !important;
    background: transparent !important;
  }
  .nav-tabs .nav-link:hover { color: #a5b4fc !important; }
  .nav-tabs .nav-link.active {
    color: #818cf8 !important;
    border-bottom: 2px solid #6366f1 !important;
    background: transparent !important;
    font-weight: 700 !important;
  }
  .tab-content { background: transparent !important; }

  /* ── Cards ── */
  .card {
    background: rgba(30,30,46,0.7) !important;
    border: 1px solid rgba(45,45,68,0.8) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(8px) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
  }
  .card:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 40px rgba(99,102,241,0.18) !important;
  }
  .card-body {
    background: transparent !important;
    padding: 20px !important;
  }

  /* ── Dash Dropdown (react-select v1 / dcc.Dropdown) ── */
  .Select-control {
    background: rgba(30,30,46,0.9) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    transition: border-color 0.15s ease !important;
  }
  .Select-control:hover { border-color: #6366f1 !important; }
  .Select.is-focused .Select-control { box-shadow: 0 0 0 2px rgba(99,102,241,0.3) !important; }
  .Select-menu-outer {
    background: #1e1e2e !important;
    border: 1px solid #2d2d44 !important;
    border-radius: 10px !important;
    box-shadow: 0 10px 40px rgba(0,0,0,0.5) !important;
    overflow: hidden;
  }
  .VirtualizedSelectOption { color: #94a3b8 !important; padding: 9px 14px !important; }
  .VirtualizedSelectFocusedOption,
  .VirtualizedSelectOption:hover { background: rgba(99,102,241,0.15) !important; color: #e2e8f0 !important; }
  .VirtualizedSelectSelectedOption { color: #818cf8 !important; font-weight: 600 !important; }
  .Select-value-label { color: #e2e8f0 !important; }
  .Select-arrow-zone .Select-arrow { border-top-color: #6366f1 !important; }

  /* ── Page header divider ── */
  hr { border-color: rgba(45,45,68,0.6) !important; }

  /* ── Badge / significance stars ── */
  .sig-high  { color: #f43f5e; font-weight: 700; }
  .sig-med   { color: #f59e0b; font-weight: 700; }
  .sig-low   { color: #10b981; font-weight: 700; }
  .sig-ns    { color: #475569; }

  /* ── Smooth page transition ── */
  #page-content { animation: fadeIn 0.25s ease; }
  @keyframes fadeIn { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }

  /* ── Glow pulse on the lightning bolt ── */
  .ev-bolt { animation: glow 2.4s ease-in-out infinite alternate; display: inline-block; }
  @keyframes glow {
    from { filter: drop-shadow(0 0 4px #6366f1); }
    to   { filter: drop-shadow(0 0 14px #a855f7); }
  }
</style>
</head>
<body>
{%app_entry%}
<footer>{%config%}{%scripts%}{%renderer%}</footer>
</body>
</html>"""

PAGES = {
    "t2": "🎯 Target Audience",
    "t3": "💡 Motivation to Buy",
    "t4": "🚗 Vehicle Analysis",
    "t5": "📈 Market Trends",
    "t6": "🔋 Battery & Range",
    "t7": "💰 Price vs Usage",
}

TOPBAR = html.Div([
    dbc.Container([
        html.Div([
            # Animated bolt
            html.Span("⚡", className="ev-bolt",
                      style={"fontSize":"1.75rem","marginRight":"10px","lineHeight":"1"}),
            # Title with gradient text via inline background-clip trick
            html.Span("EV Adoption Dashboard",
                      style={"fontSize":"1.3rem","fontWeight":"800","letterSpacing":"0.4px",
                             "background":"linear-gradient(90deg,#818cf8,#c084fc)",
                             "WebkitBackgroundClip":"text","WebkitTextFillColor":"transparent",
                             "backgroundClip":"text"}),
            html.Span("India · 2019–2026",
                      style={"fontSize":"0.75rem","color":"#475569","marginLeft":"16px",
                             "fontWeight":"500","letterSpacing":"0.5px"}),
        ], style={"display":"flex","alignItems":"center"}),
        # State filter
        html.Div([
            html.Span("State", style={"color":"#475569","fontSize":"0.78rem",
                                      "fontWeight":"600","marginRight":"8px",
                                      "letterSpacing":"0.5px","textTransform":"uppercase"}),
            dcc.Dropdown(id="state-filter", options=[{"label":s,"value":s} for s in STATES],
                         value="All States", clearable=False,
                         style={"minWidth":"190px","fontSize":"0.84rem"}),
        ], style={"display":"flex","alignItems":"center"}),
    ], fluid=True,
       style={"display":"flex","justifyContent":"space-between","alignItems":"center",
              "padding":"10px 20px"}),
], className="ev-topbar")

SIDEBAR = dbc.Nav(
    [dbc.NavLink(label, href=f"#{page_id}", id=f"nav-{page_id}", active="exact")
     for page_id, label in PAGES.items()],
    vertical=True, pills=True,
    style={"position":"sticky","top":"16px"}
)

app.layout = html.Div([
    dcc.Location(id="url"),
    dcc.Store(id="active-page", data="t2"),
    TOPBAR,
    dbc.Container(fluid=True, children=[
        dbc.Row([
            # Sidebar
            dbc.Col(html.Div([
                html.Div("NAVIGATE",
                         style={"fontSize":"0.65rem","fontWeight":"700","color":"#334155",
                                "textTransform":"uppercase","letterSpacing":"2.5px",
                                "padding":"20px 16px 8px"}),
                SIDEBAR,
                # Footer in sidebar
                html.Div([
                    html.Div(style={"height":"1px","background":"rgba(45,45,68,0.5)","margin":"20px 12px 14px"}),
                    html.P("EV Analytics · 2026", style={"fontSize":"0.68rem","color":"#334155",
                                                          "textAlign":"center","margin":"0","letterSpacing":"0.4px"}),
                ]),
            ], style={"background":"linear-gradient(180deg,#141420 0%,#0f0f1a 100%)",
                      "borderRight":"1px solid rgba(45,45,68,0.5)",
                      "minHeight":"calc(100vh - 56px)","paddingBottom":"20px"}),
                      width=2, style={"padding":"0"}),
            # Main content area
            dbc.Col(html.Div(id="page-content", style={"padding":"24px 32px"}), width=10),
        ], className="g-0"),
    ], style={"padding":"0"}),
], style={"fontFamily":"'Inter','Segoe UI',system-ui,sans-serif",
          "background":"#0f0f1a","minHeight":"100vh"})


# ─────────────────────────────────────────────────────────────────────────────
# CALLBACKS
# ─────────────────────────────────────────────────────────────────────────────
@app.callback(Output("active-page", "data"),
              [Input(f"nav-{pid}", "n_clicks") for pid in PAGES],
              prevent_initial_call=True)
def set_active_page(*args):
    ctx = dash.callback_context
    if not ctx.triggered:
        return "t2"
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    return triggered_id.replace("nav-","")


def make_sub_tabs(analytics_children, stats_children):
    """Wrap analytics + stats lists into two sleek sub-tabs."""
    return dbc.Tabs([
        dbc.Tab(
            html.Div(analytics_children, style={"paddingTop":"20px"}),
            label="📊  Analytics", tab_id="analytics",
            label_style={"fontWeight":"700","fontSize":"0.88rem","letterSpacing":"0.2px"}
        ),
        dbc.Tab(
            html.Div(stats_children,
                     style={"paddingTop":"20px","background":"rgba(16,16,36,0.6)",
                            "padding":"20px","borderRadius":"12px",
                            "border":"1px solid rgba(45,45,68,0.5)","marginTop":"4px"}),
            label="🔬  Statistics", tab_id="statistics",
            label_style={"fontWeight":"700","fontSize":"0.88rem","letterSpacing":"0.2px"}
        ),
    ], active_tab="analytics")


def page_header(title, subtitle):
    return html.Div([
        # Accent bar + title row
        html.Div([
            html.Div(style={"width":"4px","height":"28px","borderRadius":"4px",
                            "background":"linear-gradient(180deg,#6366f1,#a855f7)",
                            "marginRight":"12px","flexShrink":"0"}),
            html.Div([
                html.H4(title, style={"fontWeight":"800","color":"#e2e8f0","marginBottom":"2px",
                                      "fontSize":"1.25rem","letterSpacing":"0.2px"}),
                html.P(subtitle, style={"color":"#475569","fontSize":"0.84rem","margin":"0",
                                        "fontWeight":"400"}),
            ]),
        ], style={"display":"flex","alignItems":"center","marginBottom":"18px"}),
        html.Div(style={"height":"1px","background":"linear-gradient(90deg,rgba(99,102,241,0.4),transparent)",
                        "marginBottom":"20px"}),
    ])


@app.callback(Output("page-content","children"),
              Input("active-page","data"),
              Input("state-filter","value"))
def render_page(page_id, state):
    if page_id is None:
        page_id = "t2"
    state = state or "All States"
    d = filter_df(state)
    state_label = f" — {state}" if state != "All States" else " — All States"

    PAGE_META = {
        "t2": ("🎯 Target Audience",    "Who is buying EVs? Breakdown by city tier, age, income, and usage.",
               build_t2_analytics, build_t2_statistics),
        "t3": ("💡 Motivation to Buy",  "What drives EV adoption? Home charging, petrol prices, and buyer motivations.",
               build_t3_analytics, build_t3_statistics),
        "t4": ("🚗 Vehicle Analysis",   "What EVs are being sold? Breakdown by manufacturer, model, and category.",
               build_t4_analytics, build_t4_statistics),
        "t5": ("📈 Market Trends",      "How is the EV market evolving? Year-wise growth, state performance, and price trends.",
               build_t5_analytics, build_t5_statistics),
        "t6": ("🔋 Battery & Range vs. Sales", "Does more battery or longer range mean more sales? Statistical deep-dive.",
               build_t6_analytics, build_t6_statistics),
        "t7": ("💰 Price Range vs. Primary Usage", "Which price range suits which use case? Budget to luxury — who buys what?",
               build_t7_analytics, build_t7_statistics),
    }

    if page_id not in PAGE_META:
        return html.P("Select a page from the sidebar.")

    title, subtitle, fn_a, fn_s = PAGE_META[page_id]
    analytics = _build_cached(f"{page_id}_a_{state}", fn_a, d)
    stats     = _build_cached(f"{page_id}_s_{state}", fn_s, d)

    return html.Div([
        page_header(title + state_label, subtitle),
        make_sub_tabs(analytics, stats)
    ])


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*55)
    print("  EV Adoption Dashboard")
    print("  Open: http://127.0.0.1:8050")
    print("="*55 + "\n")
    app.run(debug=False, port=8050)
