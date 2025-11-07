import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

CAMPAIGNS = ["APP_INSTALL", "RETARGETING", "BRANDING", "PERFORMANCE", "LOOKALIKE"]
CHANNELS = ["facebook", "google", "tiktok", "line", "programmatic"]
COUNTRIES = ["TW", "JP", "US", "SG", "ID"]


def generate_data(days: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    start_date = datetime.today().date() - timedelta(days=days)

    for day_idx in range(days):
        date = start_date + timedelta(days=day_idx)
        for campaign in CAMPAIGNS:
            for country in COUNTRIES:
                channel = rng.choice(CHANNELS)
                for variant in ["A", "B"]:
                    base_impressions = rng.integers(3000, 15000)
                    impressions = int(base_impressions * (0.9 if variant == "A" else 1.1))

                    base_ctr = {
                        "APP_INSTALL": 0.035,
                        "RETARGETING": 0.05,
                        "BRANDING": 0.02,
                        "PERFORMANCE": 0.045,
                        "LOOKALIKE": 0.03,
                    }[campaign]

                    base_cvr = {
                        "APP_INSTALL": 0.08,
                        "RETARGETING": 0.12,
                        "BRANDING": 0.03,
                        "PERFORMANCE": 0.1,
                        "LOOKALIKE": 0.06,
                    }[campaign]

                    ctr = base_ctr + (0.002 if variant == "B" else 0.0)
                    cvr = base_cvr + (0.005 if variant == "B" else 0.0)

                    clicks = rng.binomial(impressions, ctr)
                    conversions = rng.binomial(clicks, cvr) if clicks > 0 else 0

                    cpc = rng.uniform(0.1, 1.5)
                    cost = clicks * cpc

                    revenue_per_conv = {
                        "APP_INSTALL": 3.0,
                        "RETARGETING": 5.0,
                        "BRANDING": 1.0,
                        "PERFORMANCE": 4.0,
                        "LOOKALIKE": 3.5,
                    }[campaign]
                    revenue = conversions * revenue_per_conv

                    rows.append(
                        {
                            "date": date.isoformat(),
                            "campaign": campaign,
                            "variant": variant,
                            "country": country,
                            "channel": channel,
                            "impressions": impressions,
                            "clicks": clicks,
                            "conversions": conversions,
                            "cost": round(cost, 2),
                            "revenue": round(revenue, 2),
                        }
                    )

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic campaign performance data")
    parser.add_argument("--out", type=str, default="data/campaign_performance.csv")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    df = generate_data(args.days, seed=args.seed)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Saved synthetic campaign data to {out_path} with shape {df.shape}")


if __name__ == "__main__":
    main()
