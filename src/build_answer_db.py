"""Create a local SQLite database and run the 12 challenge queries."""

import json
import re
import sqlite3

import pandas as pd

from analyze_challenge import LAUNCH, ROOT, canonical_city, clean_orders, find_data_dir


def main() -> None:
    source = find_data_dir()
    raw = pd.read_csv(source / "orders.csv", low_memory=False)
    clean, audit = clean_orders(raw)
    stores = pd.read_csv(source / "stores.csv", dtype={"store_id": "string"})
    stores["city"] = canonical_city(stores.city)
    assignments = pd.read_csv(source / "experiment_assignment.csv", dtype={"customer_id": "string"})
    assignments["experiment_group"] = assignments.experiment_group.str.strip().str.casefold()
    rider = pd.read_csv(source / "cost_rider_by_hour.csv").set_index("hour")
    costs = json.loads((source / "cost_sheet.json").read_text(encoding="utf-8"))

    refunds = clean[clean.status.eq("REFUNDED")].copy()
    refunds["base_id"] = refunds.order_id.str.removesuffix("-R")
    refund_totals = refunds.groupby("base_id").gmv.sum()
    orders = clean[clean.status.eq("DELIVERED")].copy()
    orders["hour"] = orders.created_at_ist.dt.hour
    orders["night"] = orders.hour.lt(4).astype(int)
    orders["since_launch"] = orders.created_at_ist.ge(LAUNCH).astype(int)
    orders["on_time"] = orders.delivered_minutes.le(orders.promised_minutes).astype(int)
    orders["refund_gmv"] = orders.order_id.map(refund_totals).fillna(0.0)
    orders["net_gmv"] = orders.gmv + orders.refund_gmv
    orders["variable_cm"] = (
        costs["gross_margin_on_goods"] * (orders.gmv - orders.discount + orders.refund_gmv)
        + orders.delivery_fee - orders.hour.map(rider.rider_cost_per_order)
        - costs["packaging_cost_per_order"]
    )
    columns = ["order_id", "customer_id", "city", "hour", "night", "since_launch", "on_time",
               "gmv", "refund_gmv", "net_gmv", "variable_cm"]
    dates = pd.date_range(LAUNCH.normalize(), clean.created_at_ist.max().normalize(), freq="D")
    store_nights = pd.DataFrame([
        {"store_id": store.store_id, "city": store.city, "service_date": date.date().isoformat(),
         "cost": float(costs["night_store_cost_per_store_per_night_inr"])}
        for store in stores[stores.night_enabled.astype(bool)].itertuples()
        for date in dates
    ])
    database = ROOT / "data" / "processed" / "night_owl.sqlite"
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as connection:
        orders[columns].to_sql("orders", connection, if_exists="replace", index=False)
        assignments[["customer_id", "experiment_group"]].to_sql("assignments", connection, if_exists="replace", index=False)
        store_nights.to_sql("store_nights", connection, if_exists="replace", index=False)
        pd.DataFrame([{"metric": key, "value": value} for key, value in audit.items()]).to_sql(
            "audit", connection, if_exists="replace", index=False
        )
        sql = (ROOT / "sql" / "answers.sql").read_text(encoding="utf-8")
        parts = re.split(r"(?m)^-- Q(\d+)\s*$", sql)
        answers = {}
        connection.row_factory = sqlite3.Row
        for number, query in zip(parts[1::2], parts[2::2]):
            answers[f"Q{number}"] = [dict(row) for row in connection.execute(query).fetchall()]
    output = ROOT / "reports" / "exports"
    output.mkdir(parents=True, exist_ok=True)
    (output / "sql_answers.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
    print(json.dumps(answers, indent=2))


if __name__ == "__main__":
    main()
