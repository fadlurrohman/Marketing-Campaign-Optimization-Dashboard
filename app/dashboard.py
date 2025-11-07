import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH_DEFAULT = Path("data/campaign_performance.csv")


@st.cache_data
def load_data(path: Path):
    if not path.exists():
        return None
    return pd.read_csv(path)


def compute_kpis(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ctr"] = df["clicks"] / df["impressions"].replace(0, np.nan)
    df["cvr"] = df["conversions"] / df["clicks"].replace(0, np.nan)
    df["cpc"] = df["cost"] / df["clicks"].replace(0, np.nan)
    df["cpa"] = df["cost"] / df["conversions"].replace(0, np.nan)
    df["roi"] = (df["revenue"] - df["cost"]) / df["cost"].replace(0, np.nan)
    return df


def main():
    st.title("Marketing Campaign Optimization Dashboard")
    st.write(
        """
        This dashboard visualizes synthetic campaign performance data and provides:

        - CTR, CVR, CPC, CPA, ROI metrics
        - Campaign & variant breakdown
        - A/B comparison for a selected campaign
        """
    )

    data_path_str = st.sidebar.text_input("Data path", str(DATA_PATH_DEFAULT))
    data_path = Path(data_path_str)
    df = load_data(data_path)

    if df is None:
        st.error(f"No data found at {data_path}. Run the data generator first.")
        st.stop()

    df_kpi = compute_kpis(df)

    st.subheader("Global Summary (All Campaigns)")
    
    global_sum = df_kpi[["impressions", "clicks", "conversions", "cost", "revenue"]].sum()

    impressions = float(global_sum["impressions"])
    clicks = float(global_sum["clicks"])
    conversions = float(global_sum["conversions"])
    cost = float(global_sum["cost"])
    revenue = float(global_sum["revenue"])

    global_ctr = (clicks / impressions) if impressions > 0 else 0.0
    global_cvr = (conversions / clicks) if clicks > 0 else 0.0
    global_roi = ((revenue - cost) / cost) if cost > 0 else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Impressions", f"{int(impressions):,}")
    c2.metric("Clicks", f"{int(clicks):,}")
    c3.metric("CTR", f"{global_ctr*100:.2f}%")
    c4.metric("ROI", f"{global_roi*100:.2f}%")


    st.subheader("Campaign-level KPIs")
    campaign_summary = (
        df_kpi.groupby(["campaign", "variant"])
        .agg(
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            conversions=("conversions", "sum"),
            cost=("cost", "sum"),
            revenue=("revenue", "sum"),
            ctr=("ctr", "mean"),
            cvr=("cvr", "mean"),
            roi=("roi", "mean"),
        )
        .reset_index()
    )
    st.dataframe(campaign_summary)

    st.subheader("A/B Test for a Selected Campaign")
    campaigns = sorted(df_kpi["campaign"].unique())
    selected_campaign = st.selectbox("Select campaign", campaigns)
    df_camp = df_kpi[df_kpi["campaign"] == selected_campaign].copy()

    df_camp_daily = (
        df_camp.groupby(["date", "variant"])
        .agg(
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            conversions=("conversions", "sum"),
            cost=("cost", "sum"),
            revenue=("revenue", "sum"),
        )
        .reset_index()
    )
    df_camp_daily = compute_kpis(df_camp_daily)

    st.write(f"Daily metrics for: **{selected_campaign}**")
    st.dataframe(df_camp_daily.head())

    import scipy.stats as stats

    a_cvr = df_camp_daily.loc[df_camp_daily["variant"] == "A", "cvr"].dropna()
    b_cvr = df_camp_daily.loc[df_camp_daily["variant"] == "B", "cvr"].dropna()

    if len(a_cvr) > 1 and len(b_cvr) > 1:
        t_stat, p_val = stats.ttest_ind(b_cvr, a_cvr, equal_var=False)
        st.write("**A/B Comparison (CVR)**")
        c1, c2, c3 = st.columns(3)
        c1.metric("A mean CVR", f"{a_cvr.mean()*100:.2f}%")
        c2.metric("B mean CVR", f"{b_cvr.mean()*100:.2f}%")
        c3.metric("B - A uplift", f"{(b_cvr.mean()-a_cvr.mean())*100:.2f}%")

        st.write(f"T-statistic: {t_stat:.3f}, p-value: {p_val:.4f}")
    else:
        st.info("Not enough data points per variant for A/B test.")


if __name__ == "__main__":
    main()
