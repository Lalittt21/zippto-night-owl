"""Check whether duplicate order IDs are exact mirrors or conflicting records."""

from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "1797833337810-zippto_night_owl_v1.1"


def main() -> None:
    d = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False).drop_duplicates().copy()
    legacy = d.source_system.eq("legacy_pos")
    parsed = pd.Series(pd.NaT, index=d.index, dtype="datetime64[ns]")
    parsed.loc[legacy] = (
        pd.to_datetime(d.loc[legacy, "created_at"], utc=True)
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )
    parsed.loc[~legacy] = pd.to_datetime(d.loc[~legacy, "created_at"], errors="coerce")
    d["local_time"] = parsed
    d["city_clean"] = d.city.str.strip().str.casefold().replace(
        {"bombay": "mumbai", "bangalore": "bengaluru", "blr": "bengaluru", "gurgaon": "gurugram", "hyd": "hyderabad"}
    )
    ignore = {"city", "created_at", "source_system", "local_time", "city_clean"}
    compare = [c for c in d.columns if c not in ignore] + ["local_time", "city_clean"]
    dup = d[d.duplicated("order_id", keep=False)].sort_values("order_id")
    conflicts = []
    for order_id, group in dup.groupby("order_id", sort=False):
        differing = [c for c in compare if group[c].nunique(dropna=False) > 1]
        if differing:
            conflicts.append((order_id, differing))
    print("conflicting_order_ids:", len(conflicts))
    print("field_conflict_counts:", pd.Series([field for _, fields in conflicts for field in fields]).value_counts().to_dict())
    print("first_conflicts:")
    for order_id, differing in conflicts[:25]:
        print("\n", order_id, differing)
        print(dup[dup.order_id.eq(order_id)][compare].to_string(index=False))


if __name__ == "__main__":
    main()
