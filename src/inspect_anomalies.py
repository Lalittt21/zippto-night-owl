"""Summarize known quality patterns in the supplied challenge data."""

from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "1797833337810-zippto_night_owl_v1.1"


def main() -> None:
    orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)
    assignments = pd.read_csv(DATA_DIR / "experiment_assignment.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    stores = pd.read_csv(DATA_DIR / "stores.csv")

    print("city values:", orders.city.value_counts(dropna=False).to_dict())
    print("source_system values:", orders.source_system.value_counts(dropna=False).to_dict())
    print("experiment groups:", assignments.experiment_group.value_counts(dropna=False).to_dict())
    print("assignment duplicate customer rows:", int(assignments.duplicated("customer_id", keep=False).sum()))
    print("customer duplicate IDs:", int(customers.duplicated("customer_id", keep=False).sum()))
    print("store rows:", stores.to_dict(orient="records"))
    print("UTC suffix count:", int(orders.created_at.str.endswith("Z", na=False).sum()))
    print("non-Z by source:", orders.assign(has_Z=orders.created_at.str.endswith("Z", na=False)).groupby("source_system").has_Z.agg(["sum", "count"]).to_dict("index"))

    exact_dedup = orders.drop_duplicates().copy()
    dup_order_ids = exact_dedup[exact_dedup.duplicated("order_id", keep=False)]
    print("after exact dedup duplicate IDs:", int(dup_order_ids.order_id.nunique()))
    print("duplicate ID status combinations:", dup_order_ids.groupby("order_id").status.agg(lambda x: "+".join(sorted(set(x)))).value_counts().to_dict())
    print("duplicate ID row counts:", dup_order_ids.groupby("order_id").size().value_counts().to_dict())
    print("sample duplicate groups:")
    print(dup_order_ids.sort_values("order_id").groupby("order_id", sort=True).head(4).head(40).to_string(index=False))

    refunded = exact_dedup[exact_dedup.status.eq("REFUNDED")]
    print("refund rows with positive gmv:", int((refunded.gmv > 0).sum()))
    print("refund rows with negative gmv:", int((refunded.gmv < 0).sum()))
    print("refund gmv sum:", float(refunded.gmv.sum()))
    print("raw status/test:", exact_dedup.groupby(["status", "is_test"]).size().to_dict())
    print("duplicate exact by status:", orders[orders.duplicated(keep="first")].status.value_counts().to_dict())


if __name__ == "__main__":
    main()
