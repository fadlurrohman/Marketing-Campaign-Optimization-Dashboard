import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def compute_kpis(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ctr"] = df["clicks"] / df["impressions"].replace(0, np.nan)
    df["cvr"] = df["conversions"] / df["clicks"].replace(0, np.nan)
    df["cpc"] = df["cost"] / df["clicks"].replace(0, np.nan)
    df["cpa"] = df["cost"] / df["conversions"].replace(0, np.nan)
    df["roi"] = (df["revenue"] - df["cost"]) / df["cost"].replace(0, np.nan)
    return df


def summarize_by_campaign(df: pd.DataFrame) -> pd.DataFrame:
    agg = (
        df.groupby(["campaign", "variant"])
        .agg(
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            conversions=("conversions", "sum"),
            cost=("cost", "sum"),
            revenue=("revenue", "sum"),
        )
        .reset_index()
    )
    agg = compute_kpis(agg)
    return agg


def ab_test_for_campaign(df: pd.DataFrame, campaign_name: str):
    df_camp = df[df["campaign"] == campaign_name].copy()
    df_camp = compute_kpis(df_camp)

    result = {"campaign": campaign_name}

    for metric in ["ctr", "cvr", "roi"]:
        a_vals = df_camp.loc[df_camp["variant"] == "A", metric].dropna()
        b_vals = df_camp.loc[df_camp["variant"] == "B", metric].dropna()
        if len(a_vals) > 1 and len(b_vals) > 1:
            t_stat, p_val = stats.ttest_ind(b_vals, a_vals, equal_var=False)
        else:
            t_stat, p_val = None, None

        result[metric] = {
            "A_mean": float(a_vals.mean()) if len(a_vals) else None,
            "B_mean": float(b_vals.mean()) if len(b_vals) else None,
            "uplift": float(b_vals.mean() - a_vals.mean()) if len(a_vals) and len(b_vals) else None,
            "t_stat": float(t_stat) if t_stat is not None else None,
            "p_value": float(p_val) if p_val is not None else None,
        }

    return result


def main():
    parser = argparse.ArgumentParser(description="Analyze campaign performance data")
    parser.add_argument("--data", type=str, required=True)
    parser.add_argument("--summary", type=str, default="outputs/summary.csv")
    parser.add_argument("--ab_report", type=str, default="outputs/ab_report.json")
    parser.add_argument("--campaign", type=str, default=None, help="Campaign to run A/B test on")
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    df_kpi = compute_kpis(df)
    summary = summarize_by_campaign(df)

    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(summary_path, index=False)
    print(f"Saved campaign summary to {summary_path}")

    if args.campaign is None:
        args.campaign = df["campaign"].unique()[0]

    ab_result = ab_test_for_campaign(df_kpi, args.campaign)
    ab_path = Path(args.ab_report)
    ab_path.parent.mkdir(parents=True, exist_ok=True)
    with open(ab_path, "w", encoding="utf-8") as f:
        json.dump(ab_result, f, indent=2)
    print(f"Saved A/B test report for campaign '{args.campaign}' to {ab_path}")


if __name__ == "__main__":
    main()
