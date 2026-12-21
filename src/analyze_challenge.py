"""Reproducible analysis for the India AI Open Zippto Night Owl challenge."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_CANDIDATES = [
    ROOT / "data" / "raw",
    ROOT / "data" / "raw" / "1797833337810-zippto_night_owl_v1.1",
    ROOT / "1797833337810-zippto_night_owl_v1.1",
]
OUTPUT_DIR = ROOT / "reports" / "exports"
LAUNCH = pd.Timestamp("2026-09-28 00:00:00")
Z95 = 1.959963984540054


def find_data_dir() -> Path:
    for candidate in DATA_CANDIDATES:
        if (candidate / "orders.csv").exists():
            return candidate
    expected = " or ".join(str(path) for path in DATA_CANDIDATES)
    raise FileNotFoundError(f"Could not find orders.csv. Extract the challenge data into one of: {expected}")


def normal_pvalue(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0)) if math.isfinite(z) else float("nan")


def mean_difference(a: pd.Series, b: pd.Series) -> dict[str, float]:
    a = pd.to_numeric(a, errors="coerce").dropna().to_numpy(dtype=float)
    b = pd.to_numeric(b, errors="coerce").dropna().to_numpy(dtype=float)
    if not len(a) or not len(b):
        return {"treatment_mean": float("nan"), "control_mean": float("nan"), "difference": float("nan"), "ci95_low": float("nan"), "ci95_high": float("nan"), "p_value": float("nan")}
    difference = float(a.mean() - b.mean())
    se = math.sqrt(float(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))
    return {
        "treatment_mean": float(a.mean()),
        "control_mean": float(b.mean()),
        "difference": difference,
        "ci95_low": difference - Z95 * se,
        "ci95_high": difference + Z95 * se,
        "p_value": normal_pvalue(difference / se) if se else float("nan"),
    }


def ratio_difference(t_num: pd.Series, t_den: pd.Series, c_num: pd.Series, c_den: pd.Series) -> dict[str, float]:
    """Delta-method CI for difference of ratios, with users as independent units."""
    tn, td = t_num.to_numpy(float), t_den.to_numpy(float)
    cn, cd = c_num.to_numpy(float), c_den.to_numpy(float)
    ta, ca = float(tn.sum() / td.sum()), float(cn.sum() / cd.sum())
    t_influence, c_influence = tn - ta * td, cn - ca * cd
    t_se2 = float(t_influence.var(ddof=1) / len(tn) / (td.mean() ** 2))
    c_se2 = float(c_influence.var(ddof=1) / len(cn) / (cd.mean() ** 2))
    difference = ta - ca
    se = math.sqrt(t_se2 + c_se2)
    return {"treatment_mean": ta, "control_mean": ca, "difference": difference, "ci95_low": difference - Z95 * se, "ci95_high": difference + Z95 * se, "p_value": normal_pvalue(difference / se) if se else float("nan")}


def local_time(frame: pd.DataFrame) -> pd.Series:
    """Legacy POS values are UTC (Z); app values are naive IST wall-clock times."""
    result = pd.Series(pd.NaT, index=frame.index, dtype="datetime64[ns]")
    legacy = frame["source_system"].eq("legacy_pos")
    result.loc[legacy] = (
        pd.to_datetime(frame.loc[legacy, "created_at"], utc=True, errors="coerce")
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )
    result.loc[~legacy] = pd.to_datetime(frame.loc[~legacy, "created_at"], errors="coerce")
    return result


def canonical_city(values: pd.Series) -> pd.Series:
    key = values.astype("string").str.strip().str.casefold()
    aliases = {
        "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
        "mumbai": "Mumbai", "bombay": "Mumbai",
        "gurugram": "Gurugram", "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad", "hyd": "Hyderabad",
    }
    return key.map(aliases).fillna(values.astype("string").str.strip())


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    audit: dict[str, int] = {
        "raw_rows": int(len(raw)),
        "exact_duplicate_rows_removed": int(raw.duplicated().sum()),
        "raw_utc_stamped_rows": int(raw["created_at"].astype("string").str.endswith("Z", na=False).sum()),
    }
    data = raw.drop_duplicates().copy()
    data["created_at_ist"] = local_time(data)
    data["city_original"] = data["city"]
    data["city"] = canonical_city(data["city"])
    audit["rows_with_city_normalized"] = int((data["city"].astype("string") != data["city_original"].astype("string")).sum())
    audit["city_alias_values"] = int(data["city_original"].nunique())
    audit["canonical_city_values"] = int(data["city"].nunique())
    audit["unparseable_timestamps"] = int(data["created_at_ist"].isna().sum())

    # Duplicate IDs are mirrored across source systems. Once city and local time
    # are canonicalized, verify all business fields agree before collapsing them.
    duplicate_ids = data[data.duplicated("order_id", keep=False)]
    compare = [c for c in data.columns if c not in {"source_system", "city_original", "created_at", "city"}]
    conflict_ids = []
    for order_id, group in duplicate_ids.groupby("order_id", sort=False):
        if any(group[col].nunique(dropna=False) > 1 for col in compare):
            conflict_ids.append(order_id)
    audit["semantic_duplicate_rows_removed"] = int(len(data) - data["order_id"].nunique())
    audit["semantic_duplicate_order_ids"] = int(data["order_id"].duplicated(keep=False).sum() // 2)
    audit["conflicting_duplicate_order_ids"] = len(set(conflict_ids))
    data = data.drop_duplicates("order_id", keep="first").copy()
    audit["total_duplicate_rows_removed"] = audit["exact_duplicate_rows_removed"] + audit["semantic_duplicate_rows_removed"]
    audit["rows_after_deduplication"] = int(len(data))
    audit["test_rows_removed"] = int(data["is_test"].astype(bool).sum())
    audit["rows_after_test_removal"] = int((~data["is_test"].astype(bool)).sum())
    return data.loc[~data["is_test"].astype(bool)].copy(), audit


def main() -> None:
    data_dir = find_data_dir()
    raw = pd.read_csv(data_dir / "orders.csv", low_memory=False)
    customers = pd.read_csv(data_dir / "customers.csv", dtype={"customer_id": "string"})
    assignments = pd.read_csv(data_dir / "experiment_assignment.csv", dtype={"customer_id": "string"})
    stores = pd.read_csv(data_dir / "stores.csv", dtype={"store_id": "string"})
    rider_costs = pd.read_csv(data_dir / "cost_rider_by_hour.csv")
    costs = json.loads((data_dir / "cost_sheet.json").read_text(encoding="utf-8"))

    cleaned, audit = clean_orders(raw)
    audit["raw_status_counts"] = {str(k): int(v) for k, v in raw.status.value_counts().items()}
    audit["clean_status_counts"] = {str(k): int(v) for k, v in cleaned.status.value_counts().items()}
    audit["raw_test_counts"] = {str(k): int(v) for k, v in raw.is_test.value_counts().items()}
    audit["clean_city_counts"] = {str(k): int(v) for k, v in cleaned.city.value_counts().items()}

    order_rows = cleaned[~cleaned.status.eq("REFUNDED")].copy()
    refunds = cleaned[cleaned.status.eq("REFUNDED")].copy()
    refunds["base_order_id"] = refunds["order_id"].str.removesuffix("-R")
    base = order_rows.set_index("order_id", drop=False)
    refund_base = refunds["base_order_id"].map(base["order_id"])
    audit["refund_rows_clean"] = int(len(refunds))
    audit["refund_rows_linked_to_order"] = int(refund_base.notna().sum())
    audit["refund_rows_unlinked"] = int(refund_base.isna().sum())

    delivered = order_rows[order_rows.status.eq("DELIVERED")].copy()
    cancelled = order_rows[order_rows.status.eq("CANCELLED")].copy()
    delivered = delivered.merge(stores[["store_id", "city", "night_enabled"]].rename(columns={"city": "store_city"}), on="store_id", how="left", validate="many_to_one")
    delivered["store_city"] = canonical_city(delivered["store_city"])
    audit["delivered_store_city_mismatches"] = int((delivered.city != delivered.store_city).sum())
    audit["missing_store_matches"] = int(delivered.store_city.isna().sum())
    delivered["hour"] = delivered.created_at_ist.dt.hour
    delivered["night"] = delivered.hour.lt(4)
    delivered["order_date"] = delivered.created_at_ist.dt.normalize()
    delivered["since_launch"] = delivered.created_at_ist.ge(LAUNCH)
    delivered["net_revenue"] = costs["gross_margin_on_goods"] * (delivered.gmv - delivered.discount) + delivered.delivery_fee
    delivered = delivered.merge(rider_costs, left_on="hour", right_on="hour", how="left", validate="many_to_one")
    delivered["variable_cm"] = delivered.net_revenue - delivered.rider_cost_per_order - costs["packaging_cost_per_order"]

    refund_merge = refunds.merge(
        order_rows[["order_id", "customer_id", "city", "created_at_ist", "status", "is_test"]].rename(columns={"order_id": "base_order_id", "city": "base_city", "created_at_ist": "base_created_at_ist", "status": "base_status", "is_test": "base_is_test"}),
        on="base_order_id", how="left", validate="many_to_one", suffixes=("_refund", "_base"),
    )
    audit["refund_base_status_counts"] = {str(k): int(v) for k, v in refund_merge.base_status.value_counts(dropna=False).items()}
    refund_merge["base_night"] = refund_merge.base_created_at_ist.dt.hour.lt(4)
    refund_merge["base_since_launch"] = refund_merge.base_created_at_ist.ge(LAUNCH)
    refund_merge["refund_net_revenue"] = costs["gross_margin_on_goods"] * refund_merge.gmv
    refund_totals = refund_merge.groupby("base_order_id").agg(refund_gmv=("gmv", "sum"), refund_net_revenue=("refund_net_revenue", "sum"))
    delivered = delivered.join(refund_totals, on="order_id")
    delivered[["refund_gmv", "refund_net_revenue"]] = delivered[["refund_gmv", "refund_net_revenue"]].fillna(0.0)
    delivered["net_gmv_after_refund"] = delivered.gmv + delivered.refund_gmv
    delivered["net_revenue_after_refund"] = delivered.net_revenue + delivered.refund_net_revenue
    delivered["variable_cm_after_refund"] = delivered.variable_cm + delivered.refund_net_revenue

    since = delivered[delivered.since_launch].copy()
    night = since[since.night]
    day = since[~since.night]
    refund_since = refund_merge[refund_merge.base_since_launch].copy()

    # Store cost covers each night-enabled store on each launch-period night,
    # including store-nights with no delivered orders.
    max_data_time = cleaned.created_at_ist.max()
    last_service_date = max_data_time.normalize()
    night_dates = pd.date_range(LAUNCH.normalize(), last_service_date, freq="D")
    night_stores = stores[stores.night_enabled.astype(bool)].copy()
    total_store_nights = int(len(night_stores) * len(night_dates))
    total_fixed_store_cost = total_store_nights * float(costs["night_store_cost_per_store_per_night_inr"])
    enabled_night_orders = night[night.night_enabled.astype(bool)].copy()
    active_store_nights = int(enabled_night_orders[["store_id", "order_date"]].drop_duplicates().shape[0])
    no_order_store_nights = total_store_nights - active_store_nights
    night_variable_cm = float(night.variable_cm_after_refund.sum())
    night_full_cm = night_variable_cm - total_fixed_store_cost
    day_full_cm = float(day.variable_cm_after_refund.sum())

    q1 = int(len(delivered))
    city_gmv = since.groupby("city").gmv.sum()
    city_refunds = refund_since.groupby("base_city").gmv.sum()
    city_net_gmv = city_gmv.add(city_refunds, fill_value=0.0).sort_values(ascending=False)
    q2 = [{"city": str(city), "net_gmv_inr": float(value)} for city, value in city_net_gmv.items()]
    q3 = float(len(night) / len(since)) if len(since) else float("nan")
    q4 = {"night_aov_gmv_inr": float(night.gmv.mean()), "day_aov_gmv_inr": float(day.gmv.mean()), "night_orders": int(len(night)), "day_orders": int(len(day))}
    q5 = {"night_on_time_pct": float(night.delivered_minutes.le(night.promised_minutes).mean() * 100), "day_on_time_pct": float(day.delivered_minutes.le(day.promised_minutes).mean() * 100)}
    q6 = {
        "night_contribution_margin_per_delivered_order_inr": night_full_cm / len(night),
        "day_contribution_margin_per_delivered_order_inr": day_full_cm / len(day),
        "night_variable_contribution_total_inr": night_variable_cm,
        "night_fixed_store_cost_total_inr": float(total_fixed_store_cost),
        "night_store_nights_included": total_store_nights,
        "night_store_nights_with_no_delivered_orders": int(no_order_store_nights),
        "night_store_cost_assumption": f"{len(night_dates)} service dates from {night_dates.min().date()} through {night_dates.max().date()}, inclusive; all {len(night_stores)} night-enabled stores charged each date",
    }

    city_margin = []
    for city, group in night.groupby("city"):
        n_stores = int(night_stores.merge(stores[["store_id", "city"]], on="store_id", suffixes=("_n", "_s")).query("city_s == @city").store_id.nunique())
        fixed = n_stores * len(night_dates) * float(costs["night_store_cost_per_store_per_night_inr"])
        cm = float(group.variable_cm_after_refund.sum()) - fixed
        city_margin.append({"city": city, "night_orders": int(len(group)), "night_contribution_margin_total_inr": cm, "night_contribution_margin_per_order_inr": cm / len(group), "night_store_cost_inr": fixed})
    city_margin.sort(key=lambda row: row["night_contribution_margin_per_order_inr"])
    q7 = city_margin[0] if city_margin else {}
    night_counts = night.groupby("customer_id").size()
    q8 = {"night_customers": int(night_counts.size), "repeat_customers_2plus": int(night_counts.ge(2).sum()), "night_repeat_rate_pct": float(night_counts.ge(2).mean() * 100)}
    refund_by_segment = refund_since.groupby("base_night").gmv.sum()
    refund_gmv_night = abs(float(refund_by_segment.get(True, 0.0)))
    refund_gmv_day = abs(float(refund_by_segment.get(False, 0.0)))
    q9 = {"night_refunded_gmv_inr": refund_gmv_night, "night_refund_rate_pct": 100 * refund_gmv_night / float(night.gmv.sum()), "day_refunded_gmv_inr": refund_gmv_day, "day_refund_rate_pct": 100 * refund_gmv_day / float(day.gmv.sum())}
    q10 = audit["total_duplicate_rows_removed"]
    q11 = audit["raw_utc_stamped_rows"]

    # Assignment-level experiment outcomes. Count all assigned users in each
    # group, including users with zero qualifying night orders.
    assignment = assignments.copy()
    assignment["experiment_group"] = assignment.experiment_group.str.strip().str.casefold()
    audit["experiment_group_counts"] = {str(k): int(v) for k, v in assignment.experiment_group.value_counts().items()}
    n_assign = len(assignment)
    n_t = int(assignment.experiment_group.eq("free_delivery").sum())
    n_c = int(assignment.experiment_group.eq("control").sum())
    z_srm = (n_t - n_assign * 0.5) / math.sqrt(n_assign * 0.25)
    audit["sample_ratio_mismatch_p_value"] = normal_pvalue(z_srm)

    pre = delivered[delivered.created_at_ist.lt(LAUNCH)].groupby("customer_id").size().rename("pre_orders")
    post = since.copy()
    post["post_night_order"] = post.night.astype(int)
    user_post = post.groupby("customer_id").agg(
        night_orders=("post_night_order", "sum"),
        all_orders=("order_id", "size"),
        night_gmv=("gmv", lambda x: float(x[post.loc[x.index, "night"]].sum())),
        night_variable_cm=("variable_cm_after_refund", lambda x: float(x[post.loc[x.index, "night"]].sum())),
    )
    users = assignment[["customer_id", "experiment_group"]].merge(customers[["customer_id", "city", "signup_date"]], on="customer_id", how="left", validate="one_to_one")
    users = users.merge(pre, left_on="customer_id", right_index=True, how="left").merge(user_post, left_on="customer_id", right_index=True, how="left")
    users[["pre_orders", "night_orders", "all_orders", "night_gmv", "night_variable_cm"]] = users[["pre_orders", "night_orders", "all_orders", "night_gmv", "night_variable_cm"]].fillna(0)
    # Fully loaded experiment margin: allocate each orderful store-night's fixed
    # cost across its delivered night orders, then spread zero-order store-night
    # costs evenly across all assigned users (a common per-user charge).
    fixed_alloc = enabled_night_orders.groupby(["store_id", "order_date"]).size().rename("orders_in_store_night")
    enabled_night_orders = enabled_night_orders.join(fixed_alloc, on=["store_id", "order_date"])
    enabled_night_orders["store_cost_allocated"] = float(costs["night_store_cost_per_store_per_night_inr"]) / enabled_night_orders.orders_in_store_night
    store_cost_by_user = enabled_night_orders.groupby("customer_id").store_cost_allocated.sum()
    users["allocated_store_cost"] = users.customer_id.map(store_cost_by_user).fillna(0.0)
    users["zero_order_store_cost_per_user"] = (no_order_store_nights * float(costs["night_store_cost_per_store_per_night_inr"])) / len(users)
    users["night_full_cm_per_user"] = users.night_variable_cm - users.allocated_store_cost - users.zero_order_store_cost_per_user
    t = users[users.experiment_group.eq("free_delivery")].copy()
    c = users[users.experiment_group.eq("control")].copy()
    city_balance = []
    for city in sorted(users.city.dropna().unique()):
        t_share = float(t.city.eq(city).mean())
        c_share = float(c.city.eq(city).mean())
        city_balance.append({"city": str(city), "free_delivery_share": t_share, "control_share": c_share, "difference_percentage_points": 100 * (t_share - c_share)})
    pre_orders_balance = mean_difference(t.pre_orders, c.pre_orders)
    q12 = mean_difference(t.night_orders, c.night_orders)
    q12["percent_lift"] = 100 * q12["difference"] / q12["control_mean"] if q12["control_mean"] else float("nan")
    conversion = mean_difference(t.night_orders.gt(0).astype(int), c.night_orders.gt(0).astype(int))
    frequency = q12
    aov = ratio_difference(t.night_gmv, t.night_orders, c.night_gmv, c.night_orders)
    cm_per_user = mean_difference(t.night_variable_cm, c.night_variable_cm)
    cm_per_user["metric_note"] = "Variable contribution margin per assigned user; fixed night-store costs are common and are included separately in service-level economics."
    full_cm_per_user = mean_difference(t.night_full_cm_per_user, c.night_full_cm_per_user)
    full_cm_per_user["metric_note"] = "Fully loaded per assigned user: orderful store-night cost allocated per delivered order; zero-order store-night cost spread equally across all assigned users."

    weekly = []
    for week in range(8):
        start = LAUNCH + pd.Timedelta(days=7 * week)
        end = start + pd.Timedelta(days=7)
        wk_orders = post[post.created_at_ist.ge(start) & post.created_at_ist.lt(end) & post.night]
        counts = wk_orders.groupby("customer_id").size().rename("night_orders")
        panel = assignment[["customer_id", "experiment_group"]].merge(counts, left_on="customer_id", right_index=True, how="left")
        panel["night_orders"] = panel.night_orders.fillna(0)
        wt = panel.loc[panel.experiment_group.eq("free_delivery"), "night_orders"]
        wc = panel.loc[panel.experiment_group.eq("control"), "night_orders"]
        effect = mean_difference(wt, wc)
        weekly.append({"week_index": week + 1, "week_start_ist": start.date().isoformat(), "week_end_exclusive_ist": end.date().isoformat(), "orders_per_user_free_delivery": effect["treatment_mean"], "orders_per_user_control": effect["control_mean"], "difference": effect["difference"], "ci95_low": effect["ci95_low"], "ci95_high": effect["ci95_high"], "p_value": effect["p_value"], "users_free_delivery": int(len(wt)), "users_control": int(len(wc)), "night_orders": int(len(wk_orders))})

    experiment = {
        "randomization_unit": "customer_id (confirmed by assignment file; one row per customer)",
        "assigned_users": n_assign,
        "free_delivery_users": n_t,
        "control_users": n_c,
        "sample_ratio_mismatch_p_value_approx": audit["sample_ratio_mismatch_p_value"],
        "prelaunch_delivered_orders_per_assigned_user_balance": pre_orders_balance,
        "assigned_user_city_balance": city_balance,
        "conversion_to_at_least_one_night_order": conversion,
        "night_orders_per_assigned_user": frequency,
        "night_order_gmv_aov": aov,
        "night_variable_contribution_margin_per_assigned_user": cm_per_user,
        "night_fully_loaded_contribution_margin_per_assigned_user": full_cm_per_user,
        "weekly_night_order_frequency_effect": weekly,
    }

    result = {
        "audit": audit,
        "assumptions": [
            "app timestamps are naive IST; legacy_pos timestamps ending Z are UTC and converted to Asia/Kolkata",
            "night interval is [00:00, 04:00) IST",
            "refund IDs ending -R are linked to the base delivered order by removing -R; refund category and launch inclusion follow the original order time",
            "contribution margin follows supplied cost sheet: 22% of (GMV - discount) + delivery fee, less rider and packaging costs; refund margin is 22% of negative refund GMV",
            "night-store cost is charged to every night-enabled store for every calendar date from launch through last observed local date, including zero-order store-nights",
        ],
        "answers": {
            "Q1_delivered_orders_all_weeks": q1,
            "Q2_net_gmv_by_city_since_launch_inr": q2,
            "Q3_share_night_orders_since_launch_pct": 100 * q3,
            "Q4_aov_gmv_night_day": q4,
            "Q5_on_time_pct_night_day": q5,
            "Q6_contribution_margin_per_order_night_day": q6,
            "Q7_worst_city_night_margin_per_order": q7,
            "Q8_night_repeat_rate": q8,
            "Q9_refund_rate_night_day": q9,
            "Q10_duplicate_order_rows_removed": q10,
            "Q11_raw_utc_timestamp_rows": q11,
            "Q12_night_orders_per_assigned_user": q12,
        },
        "experiment": experiment,
        "coverage": {"first_local_timestamp": cleaned.created_at_ist.min().isoformat(), "last_local_timestamp": max_data_time.isoformat(), "since_launch_delivered_orders": int(len(since)), "since_launch_night_delivered_orders": int(len(night)), "since_launch_refund_rows": int(len(refund_since))},
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "analysis_results.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    pd.DataFrame(city_margin).to_csv(OUTPUT_DIR / "night_margin_by_city.csv", index=False)
    pd.DataFrame(weekly).to_csv(OUTPUT_DIR / "weekly_experiment.csv", index=False)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
