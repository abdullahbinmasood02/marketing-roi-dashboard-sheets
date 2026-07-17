"""Generate 12 months of realistic multi-channel campaign data (seeded).

Encodes real-world dynamics on purpose:
- email: high ROAS on a small budget slice
- paid social: CAC drifts +67% across Q3-Q4 (creative fatigue)
- display: platform-reported revenue inflated vs click-attributed revenue
- branded search: high ROAS, low incrementality (flagged, not modeled)
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
ROOT = Path(__file__).resolve().parents[1]

CHANNELS = {
    "Email":            dict(weekly_spend=560,  cpm=4,  ctr=0.028, cvr=0.055, aov=95, roas_noise=0.10, cal=0.25),
    "Search (brand)":   dict(weekly_spend=2050, cpm=22, ctr=0.055, cvr=0.075, aov=110, roas_noise=0.08, cal=0.465),
    "Search (nonbrand)":dict(weekly_spend=2600, cpm=25, ctr=0.032, cvr=0.038, aov=105, roas_noise=0.10, cal=0.97),
    "Paid social":      dict(weekly_spend=2100, cpm=9,  ctr=0.011, cvr=0.021, aov=88,  roas_noise=0.14, cal=1.22),
    "Display":          dict(weekly_spend=1300, cpm=3,  ctr=0.004, cvr=0.012, aov=92,  roas_noise=0.18, cal=0.88),
    "Affiliates":       dict(weekly_spend=730,  cpm=6,  ctr=0.020, cvr=0.045, aov=99,  roas_noise=0.12, cal=0.333),
}

def main() -> None:
    weeks = pd.date_range("2025-06-30", periods=52, freq="W-MON")
    rows = []
    for w_i, week in enumerate(weeks):
        for channel, p in CHANNELS.items():
            for camp in range(1, 9):
                spend = max(40.0, rng.normal(p["weekly_spend"] / 8, p["weekly_spend"] / 30))
                impressions = int(spend / p["cpm"] * 1000)
                ctr = p["ctr"] * rng.normal(1, 0.08)
                clicks = max(1, int(impressions * ctr))
                cvr = p["cvr"] * rng.normal(1, 0.10) * p["cal"]  # per-channel calibration
                if channel == "Paid social":          # CAC drift in H2
                    cvr *= max(0.35, 1 - 0.022 * max(0, w_i - 22))
                leads = max(0, int(clicks * cvr * 2.1))
                customers = max(0, int(clicks * cvr))
                revenue = customers * p["aov"] * rng.normal(1, p["roas_noise"])
                platform_revenue = revenue * (3.4 if channel == "Display" else 1.0)
                rows.append([week.date(), channel, f"{channel[:2].upper()}-C{camp:02d}",
                             round(spend, 2), impressions, clicks, leads, customers,
                             round(max(0, revenue), 2), round(max(0, platform_revenue), 2)])
    df = pd.DataFrame(rows, columns=["week", "channel", "campaign", "spend",
                                     "impressions", "clicks", "leads", "customers",
                                     "revenue_click_attributed", "revenue_platform_reported"])
    df.to_csv(ROOT / "data" / "campaign_weeks.csv", index=False)
    print(f"{len(df):,} campaign-week rows | total spend ${df.spend.sum():,.0f} "
          f"| click-attr revenue ${df.revenue_click_attributed.sum():,.0f}")

if __name__ == "__main__":
    main()
