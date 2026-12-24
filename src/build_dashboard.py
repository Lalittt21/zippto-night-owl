"""Build a local dashboard and aggregate data for Tableau or Power BI.

Run analyze_challenge.py first to generate the experiment readout.
"""

import json
from pathlib import Path

import pandas as pd

from analyze_challenge import LAUNCH, ROOT, canonical_city, clean_orders, find_data_dir


def main() -> None:
    source = find_data_dir()
    raw = pd.read_csv(source / "orders.csv", low_memory=False)
    orders, _ = clean_orders(raw)
    stores = pd.read_csv(source / "stores.csv", dtype={"store_id": "string"})
    groups = pd.read_csv(source / "experiment_assignment.csv", dtype={"customer_id": "string"})
    rider = pd.read_csv(source / "cost_rider_by_hour.csv").set_index("hour")
    costs = json.loads((source / "cost_sheet.json").read_text(encoding="utf-8"))
    stores["city"] = canonical_city(stores.city)
    groups["experiment_group"] = groups.experiment_group.str.strip().str.casefold()

    refunds = orders[orders.status.eq("REFUNDED")].copy()
    refunds["base_id"] = refunds.order_id.str.removesuffix("-R")
    refund_gmv = refunds.groupby("base_id").gmv.sum()
    delivered = orders[orders.status.eq("DELIVERED") & orders.created_at_ist.ge(LAUNCH)].copy()
    delivered = delivered.merge(stores[["store_id", "night_enabled"]], on="store_id", validate="many_to_one")
    delivered = delivered.merge(groups[["customer_id", "experiment_group"]], on="customer_id", how="left", validate="many_to_one")
    delivered["experiment_group"] = delivered.experiment_group.fillna("unassigned")
    delivered["hour"] = delivered.created_at_ist.dt.hour
    delivered["date"] = delivered.created_at_ist.dt.normalize()
    delivered["week"] = ((delivered.date - LAUNCH.normalize()).dt.days // 7 + 1).astype(int)
    delivered["band"] = delivered.hour.lt(4).map({True: "Night", False: "Day"})
    delivered["refund_gmv"] = delivered.order_id.map(refund_gmv).fillna(0.0)
    delivered["net_gmv"] = delivered.gmv + delivered.refund_gmv
    delivered["net_revenue"] = costs["gross_margin_on_goods"] * (delivered.gmv - delivered.discount + delivered.refund_gmv) + delivered.delivery_fee
    delivered["rider_cost"] = delivered.hour.map(rider.rider_cost_per_order)
    delivered["packaging_cost"] = float(costs["packaging_cost_per_order"])
    delivered["store_cost"] = 0.0
    delivered["on_time_orders"] = delivered.delivered_minutes.le(delivered.promised_minutes).astype(int)
    delivered["orders"] = 1

    active = delivered.band.eq("Night") & delivered.night_enabled.astype(bool)
    active_counts = delivered.loc[active].groupby(["store_id", "date"]).order_id.transform("size")
    delivered.loc[active, "store_cost"] = float(costs["night_store_cost_per_store_per_night_inr"]) / active_counts
    active_keys = set(zip(delivered.loc[active, "store_id"], delivered.loc[active, "date"]))
    last_date = orders.created_at_ist.max().normalize()
    empty = []
    for store in stores[stores.night_enabled.astype(bool)].itertuples():
        for date in pd.date_range(LAUNCH.normalize(), last_date, freq="D"):
            if (store.store_id, date) not in active_keys:
                empty.append({"city": store.city, "week": (date - LAUNCH.normalize()).days // 7 + 1,
                              "hour": -1, "band": "Night", "experiment_group": "unallocated",
                              "orders": 0, "gmv": 0.0, "net_gmv": 0.0, "net_revenue": 0.0,
                              "rider_cost": 0.0, "packaging_cost": 0.0, "on_time_orders": 0,
                              "store_cost": float(costs["night_store_cost_per_store_per_night_inr"])})
    keys = ["city", "week", "hour", "band", "experiment_group"]
    measures = ["orders", "gmv", "net_gmv", "net_revenue", "rider_cost", "packaging_cost", "store_cost", "on_time_orders"]
    rows = pd.concat([delivered[keys + measures], pd.DataFrame(empty)], ignore_index=True)
    metrics = rows.groupby(keys, as_index=False, dropna=False)[measures].sum().sort_values(keys)
    metrics["contribution"] = metrics.net_revenue - metrics.rider_cost - metrics.packaging_cost - metrics.store_cost

    out = ROOT / "dashboard"
    out.mkdir(exist_ok=True)
    metrics.to_csv(out / "night_owl_metrics.csv", index=False, float_format="%.6f")
    result_path = ROOT / "reports" / "exports" / "analysis_results.json"
    experiment = json.loads(result_path.read_text(encoding="utf-8"))["experiment"]
    payload = {"metrics": json.loads(metrics.to_json(orient="records", double_precision=10)),
               "experiment": {k: v for k, v in experiment.items() if k != "weekly_night_order_frequency_effect"},
               "weekly": experiment["weekly_night_order_frequency_effect"]}
    template = (out / "template.html").read_text(encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(template.replace("__DASHBOARD_DATA__", json.dumps(payload, ensure_ascii=True, allow_nan=False)), encoding="utf-8")
    print(f"Wrote {len(metrics)} aggregate rows to {out}")


if __name__ == "__main__":
    main()
