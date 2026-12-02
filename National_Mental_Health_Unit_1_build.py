import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Is Our Mental Health System Ready for the Covid-19 Aftermath?

    **2019 National Mental Health Services Survey (N-MHSS) — Cleaned & Verified Time-Capsule Notebook**

    - **Author:** José Manuel Ureña
    - **Original Analysis:** August 2020 (DS Unit 1 Build)
    - **Revision:** November 2026 — Removed deprecated Chart Studio credentials, fixed the veteran per-100k denominator (`19.5M` instead of `195M`), corrected the FL vs. PA two-sample t-test interpretation (`p < 0.05` = statistically different, `66/125 = 52.8%`), and added explicit ETL/sanity-check assertions.

    > **Data Note:** The original SAMHSA direct `.zip` link from 2020 now returns HTTP 403. To run this notebook locally, download the 2019 N-MHSS Public-Use File (`nmhss-puf-2019-csv.csv`) from the [SAMHSA N-MHSS archive](https://www.samhsa.gov/data/data-we-collect/n-mhss-national-mental-health-services-survey) and set `NMHSS_CSV_PATH` below (or place it in `g:\DataScience\datasets\nmhss-puf-2019-csv.csv`).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Libraries & Configuration
    """)


@app.cell
def _():
    from pathlib import Path
    import os

    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    from scipy.stats import ttest_ind
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler

    pd.set_option("display.max_rows", 100)
    pd.set_option("display.max_columns", 150)

    # Named constants (preventing order-of-magnitude typos)
    VETERAN_POP_2019 = 19_500_000   # VA / U.S. Census 2019 projection
    VETERAN_POP_2018 = 18_000_000   # U.S. Census 2018 estimate
    ALPHA = 0.05
    return (
        ALPHA,
        PCA,
        Path,
        StandardScaler,
        VETERAN_POP_2018,
        VETERAN_POP_2019,
        go,
        np,
        os,
        pd,
        px,
        ttest_ind,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. ETL: Load Survey & Population Data

    We combine two datasets:
    1. **SAMHSA N-MHSS 2019** (`12,472` eligible mental health treatment facilities out of `14,936` surveyed, across `140` columns).
    2. **U.S. Census 2019 State Population Projections** (`USApopestimate2019.csv`, covering 50 states, DC, and Puerto Rico).
    """)


@app.cell
def _(Path, os, pd):
    DEFAULT_LOCAL_PATH = Path(r"g:\DataScience\datasets\nmhss-puf-2019-csv.csv")
    NMHSS_CSV_PATH = Path(os.environ.get("NMHSS_CSV_PATH", str(DEFAULT_LOCAL_PATH)))

    if not NMHSS_CSV_PATH.exists():
        raise FileNotFoundError(
            f"N-MHSS 2019 CSV not found at {NMHSS_CSV_PATH}. "
            "Download nmhss-puf-2019-csv.csv from SAMHSA and set NMHSS_CSV_PATH."
        )

    df = pd.read_csv(NMHSS_CSV_PATH)
    pop_url = "https://raw.githubusercontent.com/urenajose/Mental-Health-Covid-19-aftermath/master/USApopestimate2019.csv"
    df_states = pd.read_csv(pop_url)

    n_facilities = len(df["CASEID"])
    pop_usa = int(df_states["Projection 2019"].sum())

    print(f"N-MHSS shape: {df.shape}")
    print(f"State population table shape: {df_states.shape}")
    print(f"Total eligible facilities: {n_facilities:,}")
    print(f"2019 U.S. + DC + PR projected population: {pop_usa:,}")
    assert df.shape == (12472, 140)
    return df, df_states, n_facilities, pop_usa


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Facilities by State & Per-Capita Capacity (per 100,000 Residents)

    Raw facility counts can mislead because populous states naturally have more facilities. Below we:
    1. Count eligible facilities per state/territory (`LST`).
    2. Exclude the 9 facilities coded `ZZ` (other U.S. territories not in `USApopestimate2019.csv`), leaving `12,463` facilities across 52 jurisdictions (50 states + DC + Puerto Rico).
    3. Compute **facilities per 100,000 residents** to compare capacity fairly across states.
    """)


@app.cell(expand_output=True)
def _(df, df_states, mo, n_facilities, pd, pop_usa):
    df_vcounts = df["LST"].value_counts().rename_axis("LST").reset_index(name="Facilities")
    n_zz = int(df_vcounts.loc[df_vcounts["LST"] == "ZZ", "Facilities"].sum())
    df_vcounts_52 = df_vcounts[df_vcounts["LST"] != "ZZ"].copy()

    df_mh_statepop = (
        pd.merge(df_vcounts_52, df_states, left_on="LST", right_on="value")
        .drop(["value", "index", "denominator per 100k"], axis=1)
        .rename(columns={
            "Label": "State",
            "Projection 2019": "Pop_2019",
            "2010 Census": "Pop_2010",
        })
    )
    df_mh_statepop["Per_100k_raw"] = df_mh_statepop["Facilities"] / (df_mh_statepop["Pop_2019"] / 100_000)
    df_mh_statepop["Per_100k"] = df_mh_statepop["Per_100k_raw"].round(2)
    df_mh_statepop["Rank_Total"] = df_mh_statepop["Facilities"].rank(ascending=False, method="min").astype(int)
    df_mh_statepop["Rank_Per_100k"] = df_mh_statepop["Per_100k"].rank(ascending=False, method="min").astype(int)

    sorted_100k = df_mh_statepop.sort_values("Per_100k", ascending=False, ignore_index=True)

    nat_per_100k = n_facilities / (pop_usa / 100_000)
    mean_state_per_100k = sorted_100k["Per_100k_raw"].mean()
    median_state_per_100k = sorted_100k["Per_100k_raw"].median()

    print(f"Excluded 'ZZ' territory facilities: {n_zz}")
    print(f"52-jurisdiction facility total: {df_mh_statepop['Facilities'].sum():,}")
    print(f"State average (mean) across 52 jurisdictions: {mean_state_per_100k:.2f} per 100,000")
    print(f"State median across 52 jurisdictions: {median_state_per_100k:.2f} per 100,000")
    print(f"Nationwide total ratio (reference): {nat_per_100k:.2f} per 100,000")

    print("\nTop 10 states by total facilities:")
    mo.output.append(df_mh_statepop.sort_values("Facilities", ascending=False)[["Rank_Total", "LST", "State", "Facilities", "Per_100k"]].head(10))

    print("\nFocus states (CA, NY, TX, FL, PA) per 100,000:")
    mo.output.append(sorted_100k[sorted_100k["LST"].isin(["CA", "NY", "TX", "FL", "PA"])][["Rank_Per_100k", "Rank_Total", "LST", "State", "Facilities", "Pop_2019", "Per_100k"]])
    return df_mh_statepop, mean_state_per_100k, median_state_per_100k, nat_per_100k, sorted_100k


@app.cell
def _(df_mh_statepop, go):
    fig_map = go.Figure(data=go.Choropleth(
        locations=df_mh_statepop["LST"],
        z=df_mh_statepop["Facilities"],
        locationmode="USA-states",
        colorscale="Blues",
        colorbar_title="Facilities",
        text=df_mh_statepop["State"],
    ))
    fig_map.update_layout(
        title_text="2019 Eligible Mental Health Facilities by State (PR: 79, DC: 39, Other Territories 'ZZ': 9)",
        geo_scope="usa",
    )
    fig_map.show()


@app.cell
def _(mean_state_per_100k, median_state_per_100k, px, sorted_100k):
    fig_100k = px.bar(
        sorted_100k,
        x="State",
        y="Per_100k",
        text="Per_100k",
        hover_data=["Pop_2019", "Facilities", "Rank_Per_100k"],
        labels={"Per_100k": "Facilities per 100,000 residents", "State": "Jurisdiction"},
        title="2019 Mental Health Facilities per 100,000 Residents (50 States, DC & PR)",
        height=600,
    )
    fig_100k.add_hline(
        y=round(mean_state_per_100k, 2),
        line_dash="dash",
        annotation_text=f"State Average: {mean_state_per_100k:.2f}",
        annotation_position="top right",
    )
    fig_100k.add_hline(
        y=round(median_state_per_100k, 2),
        line_dash="dot",
        line_color="#009E73",
        annotation_text=f"State Median: {median_state_per_100k:.2f}",
        annotation_position="bottom right",
    )
    fig_100k.update_traces(textposition="outside")
    fig_100k.update_layout(xaxis_tickangle=-45)
    fig_100k.show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. PCA on Standardized State Service Totals

    To visualize how states compare across the full set of service offerings:
    1. Drop `CASEID`, `LST`, and the 6 multi-category columns (`FACILITYTYPE`, `FOCUS`, `OWNERSHP`, `PUBLICAGENCY`, `LANGPROV`, `SMOKINGPOLICY`), leaving `132` questionnaire columns.
    2. Convert each column to a binary `1` (facility offers the service) vs. `0` indicator and sum by state (`groupby("LST").sum()`).
    3. Exclude `ZZ` and standardize features (`StandardScaler`) before running PCA.

    Because we aggregate **state sums** rather than per-facility proportions, **PC1 (72.6% variance)** primarily captures overall facility/service volume per state, while PC2 and PC3 capture secondary differences in service mix.
    """)


@app.cell
def _(PCA, StandardScaler, df, mo, np, pd):
    drop_multi = ["CASEID", "LST", "FACILITYTYPE", "FOCUS", "OWNERSHP", "PUBLICAGENCY", "LANGPROV", "SMOKINGPOLICY"]
    df_main_services = (df.drop(drop_multi, axis=1) == 1).astype(int)
    df_main_services = pd.concat([df[["LST"]], df_main_services], axis=1)

    df_state_sums = df_main_services.groupby("LST").sum().reset_index()
    df_state_sums = df_state_sums[df_state_sums["LST"] != "ZZ"].reset_index(drop=True)

    x_scaled = StandardScaler().fit_transform(df_state_sums.iloc[:, 1:].values)
    pca3 = PCA(n_components=3)
    pca_coords = pca3.fit_transform(x_scaled)

    df_pca = pd.DataFrame(pca_coords, columns=["PC1", "PC2", "PC3"])
    df_pca["LST"] = df_state_sums["LST"].values

    print("Explained variance ratio (PC1, PC2, PC3):", np.round(pca3.explained_variance_ratio_, 4))
    print(f"2-component cumulative variance: {pca3.explained_variance_ratio_[:2].sum():.1%}")
    print(f"3-component cumulative variance: {pca3.explained_variance_ratio_.sum():.1%}")
    mo.output.append(df_pca.sort_values("PC1", ascending=False).head(8))
    return df_pca, drop_multi


@app.cell
def _(df_pca, px):
    fig_pca3d = px.scatter_3d(
        df_pca,
        x="PC1",
        y="PC2",
        z="PC3",
        color="LST",
        text="LST",
        title="3D PCA of Standardized State Service Totals (83.1% Variance Explained)",
        height=650,
    )
    fig_pca3d.show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Florida vs. Pennsylvania: 125-Feature Comparison

    In the PCA projection, Florida (`FL`, 520 facilities) and Pennsylvania (`PA`, 585 facilities) sit close together. To examine how similar or different their service mixes actually are:
    1. Drop the 8 ID/multi-category columns plus 7 language columns (`LANG1`, `LANG2`, `LANG3`, `LANG4`, `LANG5`, `LANG11`, `LANG21`) that lacked FL/PA data, leaving **125 binary features**.
    2. Filter to valid `0`/`1` responses (`isin([1, 0])`), converting survey skip codes (`-1`, `-2`) to `NaN` so non-applicable questions are omitted cleanly.
    3. Run independent two-sample t-tests (`ttest_ind(..., nan_policy="omit")`) on each of the 125 features.
    """)


@app.cell
def _(ALPHA, df, drop_multi, pd, ttest_ind):
    drop_125 = drop_multi + ["LANG1", "LANG2", "LANG3", "LANG4", "LANG5", "LANG11", "LANG21"]
    df_125 = df.drop(drop_125, axis=1)
    df_125 = df_125[df_125.isin([1, 0])]
    df_125 = pd.concat([df[["LST"]], df_125], axis=1)

    cols_125 = list(df_125.columns[1:])
    assert len(cols_125) == 125

    fl_df = df_125[df_125["LST"] == "FL"]
    pa_df = df_125[df_125["LST"] == "PA"]


    def is_statistically_different(col_name: str, df1: pd.DataFrame, df2: pd.DataFrame, alpha: float = ALPHA) -> bool:
        """Return True when two states differ significantly (p < alpha) on a binary feature."""
        _, p_val = ttest_ind(df1[col_name], df2[col_name], nan_policy="omit")
        return bool(p_val < alpha)


    diff_flags = [is_statistically_different(c, fl_df, pa_df) for c in cols_125]
    n_diff = sum(diff_flags)
    n_nodiff = len(diff_flags) - n_diff
    assert n_diff + n_nodiff == 125

    print(f"Statistically different features (p < {ALPHA}): {n_diff}/125 ({n_diff / 125:.1%})")
    print(f"No significant difference (p >= {ALPHA}):      {n_nodiff}/125 ({n_nodiff / 125:.1%})")
    return cols_125, df_125, fl_df, pa_df


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Spotlight Features: National vs. Florida vs. Pennsylvania
    Note: `LANG16` (Spanish) and `LANG26` (Hindi) are conditional survey items asked only of facilities that already reported non-English/other-language staff, so their denominators (`n`) are smaller than `12,472`.
    """)


@app.cell
def _(cols_125, df_125, fl_df, mo, pa_df, pd, ttest_ind):
    spotlight = [
        ("CHILDAD", "Accepts children (<=12)"),
        ("SRVC113", "Dedicated veteran program"),
        ("LANG", "Any non-English service"),
        ("LANG16", "Staff Spanish (conditional)"),
        ("LANG26", "Staff Hindi (conditional)"),
        ("REVCHK8", "Accepts Medicare"),
    ]

    rows = []
    for code_name, desc in spotlight:
        idx = cols_125.index(code_name)
        _, p_val = ttest_ind(fl_df[code_name], pa_df[code_name], nan_policy="omit")
        rows.append({
            "Index": idx,
            "Feature": code_name,
            "Description": desc,
            "National_Mean": round(df_125[code_name].mean() * 100, 1),
            "National_n": int(df_125[code_name].notna().sum()),
            "FL_Mean": round(fl_df[code_name].mean() * 100, 1),
            "PA_Mean": round(pa_df[code_name].mean() * 100, 1),
            "p_value": round(float(p_val), 6),
        })

    spotlight_df = pd.DataFrame(rows).sort_values("Index")
    mo.output.append(spotlight_df)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Dedicated Veteran Mental Health Capacity (`SRVC113`)

    Using the VA/U.S. Census 2019 projection of **19.5 million** veterans (and 2018 Census figure of **18 million**), we compute how many facilities offer a dedicated mental health program for veterans per 100,000 veterans.
    """)


@app.cell
def _(VETERAN_POP_2018, VETERAN_POP_2019, df_125, n_facilities):
    vet_facilities = int(df_125["SRVC113"].sum())
    vet_share = vet_facilities / n_facilities
    vet_per_100k_2019 = vet_facilities / (VETERAN_POP_2019 / 100_000)
    vet_per_100k_2018 = vet_facilities / (VETERAN_POP_2018 / 100_000)

    assert 10 < vet_per_100k_2019 < 12, f"Unexpected veteran rate: {vet_per_100k_2019}"

    print(f"Facilities with dedicated veteran program (SRVC113=1): {vet_facilities:,} ({vet_share:.1%} of {n_facilities:,})")
    print(f"Per 100,000 veterans (2019 projection, 19.5M): {vet_per_100k_2019:.2f}")
    print(f"Per 100,000 veterans (2018 Census, 18.0M):     {vet_per_100k_2018:.2f}")


if __name__ == "__main__":
    app.run()
