from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class SyntheticConfig:
    start_date: date = date(2023, 1, 1)
    end_date: date = date(2025, 12, 31)
    seed: int = 42
    rows_per_day: int = 120  # controls dataset size


STATES_TO_DISTRICTS: dict[str, list[str]] = {
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad"],
    "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi", "Belagavi"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Salem", "Trichy"],
    "Uttar Pradesh": ["Lucknow", "Kanpur", "Varanasi", "Agra", "Ghaziabad"],
}

REGION_TYPES = ["Urban", "Semi-Urban", "Rural", "Tribal"]
GENDERS = ["Female", "Male", "Other"]
AGE_GROUPS = ["0-5", "5-17", "18+"]
SERVICE_TYPES = ["Enrolment", "Update", "Correction"]
POP_GROUPS = ["General", "Migrant", "Student", "Senior", "Low-income"]
UPDATE_TYPES = ["Demographic", "Biometric", "Address", "Mobile", "Email"]


def _daterange(start: date, end: date):
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)


def _trend_label(mom_growth: float) -> str:
    if mom_growth > 0.08:
        return "High Growth"
    if mom_growth > 0.02:
        return "Growth"
    if mom_growth < -0.08:
        return "High Decline"
    if mom_growth < -0.02:
        return "Decline"
    return "Stable"


def generate_synthetic_uidai_dataset(cfg: SyntheticConfig) -> pd.DataFrame:
    random.seed(cfg.seed)
    np.random.seed(cfg.seed)

    days = list(_daterange(cfg.start_date, cfg.end_date))
    rows = []

    # create smooth monthly-ish seasonality + mild upward trend
    for d in days:
        seasonal = 1.0 + 0.15 * np.sin(2 * np.pi * (d.timetuple().tm_yday / 365.0))
        trend = 1.0 + 0.00035 * (d - cfg.start_date).days
        base = 120 * seasonal * trend

        for _ in range(cfg.rows_per_day):
            state = random.choice(list(STATES_TO_DISTRICTS.keys()))
            district = random.choice(STATES_TO_DISTRICTS[state])
            gender = random.choices(GENDERS, weights=[0.48, 0.50, 0.02], k=1)[0]
            age_group = random.choices(AGE_GROUPS, weights=[0.10, 0.22, 0.68], k=1)[0]
            region_type = random.choices(REGION_TYPES, weights=[0.35, 0.25, 0.35, 0.05], k=1)[0]
            service_type = random.choices(SERVICE_TYPES, weights=[0.62, 0.33, 0.05], k=1)[0]
            population_group = random.choices(POP_GROUPS, weights=[0.62, 0.12, 0.10, 0.08, 0.08], k=1)[0]
            update_type = random.choices(UPDATE_TYPES, weights=[0.25, 0.18, 0.35, 0.18, 0.04], k=1)[0]

            # enrollment_count and update_count depend on service_type
            noise = np.random.lognormal(mean=0.0, sigma=0.35)
            intensity = base * noise
            if region_type == "Rural":
                intensity *= 0.85
            elif region_type == "Tribal":
                intensity *= 0.55

            if service_type == "Enrolment":
                enrollment_count = max(0, int(np.random.poisson(lam=max(1.0, intensity / 7.0))))
                update_count = max(0, int(np.random.poisson(lam=max(0.5, intensity / 20.0))))
            elif service_type == "Update":
                enrollment_count = max(0, int(np.random.poisson(lam=max(0.5, intensity / 20.0))))
                update_count = max(0, int(np.random.poisson(lam=max(1.0, intensity / 6.0))))
            else:
                enrollment_count = max(0, int(np.random.poisson(lam=max(0.5, intensity / 30.0))))
                update_count = max(0, int(np.random.poisson(lam=max(0.5, intensity / 10.0))))

            rows.append(
                {
                    "date": d.isoformat(),
                    "state": state,
                    "district": district,
                    "gender": gender,
                    "age_group": age_group,
                    "enrollment_count": enrollment_count,
                    "update_count": update_count,
                    "service_type": service_type,
                    "update_type": update_type,
                    "region_type": region_type,
                    "population_group": population_group,
                }
            )

    df = pd.DataFrame(rows)

    # create trend_label using month-over-month by state (lightweight)
    df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
    state_month = (
        df.groupby(["state", "month"], as_index=False)[["enrollment_count", "update_count"]]
        .sum()
        .sort_values(["state", "month"])
    )
    state_month["total_activity"] = state_month["enrollment_count"] + state_month["update_count"]
    state_month["mom_growth"] = state_month.groupby("state")["total_activity"].pct_change().fillna(0.0)
    state_month["trend_label"] = state_month["mom_growth"].apply(_trend_label)

    df = df.merge(state_month[["state", "month", "trend_label"]], on=["state", "month"], how="left")
    df = df.drop(columns=["month"])
    return df


def main(out_path: str | Path | None = None) -> Path:
    out = Path(out_path) if out_path else Path(__file__).resolve().parent / "anonymized_uidai_data.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_uidai_dataset(SyntheticConfig())
    df.to_csv(out, index=False)
    return out


if __name__ == "__main__":
    p = main()
    print(f"Wrote synthetic dataset: {p}")

