"""Inspect source tables without modifying the supplied data."""

from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "1797833337810-zippto_night_owl_v1.1"
CSV_FILES = [
    "orders.csv",
    "customers.csv",
    "experiment_assignment.csv",
    "riders.csv",
    "stores.csv",
    "cost_rider_by_hour.csv",
]


def main() -> None:
    for filename in CSV_FILES:
        path = DATA_DIR / filename
        frame = pd.read_csv(path, low_memory=False)
        print(f"\n## {filename}")
        print(f"rows={len(frame):,}; columns={len(frame.columns)}")
        print("columns=" + ", ".join(frame.columns))
        print("dtypes=" + ", ".join(f"{k}:{v}" for k, v in frame.dtypes.items()))
        print("nulls=" + ", ".join(f"{k}:{int(v)}" for k, v in frame.isna().sum().items() if v))
        for column in frame.columns:
            if frame[column].nunique(dropna=False) <= 30 and frame[column].dtype == "object":
                values = frame[column].value_counts(dropna=False).head(30).to_dict()
                print(f"values[{column}]={values}")
        if filename == "orders.csv":
            print("duplicate_rows=" + str(int(frame.duplicated().sum())))
            print("duplicate_order_id_rows=" + str(int(frame.duplicated("order_id", keep=False).sum())))
            print("order_id_counts=" + str(frame["order_id"].value_counts().head(10).to_dict()))
            print("timestamp_examples=" + str(frame["created_at"].head(12).tolist()))
            print("gmv_range=" + str((frame["gmv"].min(), frame["gmv"].max())))
            print("status_counts=" + str(frame["status"].value_counts(dropna=False).to_dict()))
            print("test_counts=" + str(frame["is_test"].value_counts(dropna=False).to_dict()))


if __name__ == "__main__":
    main()
