"""Compare the 12 SQL answers with the independently calculated analysis results."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    folder = ROOT / "reports/exports"
    analysis = json.loads((folder / "analysis_results.json").read_text(encoding="utf-8"))
    sql = json.loads((folder / "sql_answers.json").read_text(encoding="utf-8"))
    a = analysis["answers"]
    checks = []
    def compare(name, actual, expected, tolerance=0.00006):
        if not math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=tolerance):
            raise AssertionError(f"{name}: SQL {actual} != analysis {expected}")
        checks.append(name)
    compare("Q1", sql["Q1"][0]["delivered_orders"], a["Q1_delivered_orders_all_weeks"])
    city = {r["city"]:r["net_gmv_inr"] for r in a["Q2_net_gmv_by_city_since_launch_inr"]}
    assert set(city)=={r["city"] for r in sql["Q2"]}
    for r in sql["Q2"]: compare("Q2 "+r["city"],r["net_gmv_inr"],city[r["city"]],0.011)
    compare("Q3",sql["Q3"][0]["night_share_pct"],a["Q3_share_night_orders_since_launch_pct"])
    for q, field, key, prefix in [
        ("Q4","aov_inr","Q4_aov_gmv_night_day","aov_gmv_inr"),
        ("Q5","on_time_pct","Q5_on_time_pct_night_day","on_time_pct"),
        ("Q6","cm_per_order","Q6_contribution_margin_per_order_night_day","contribution_margin_per_delivered_order_inr"),
        ("Q9","refund_pct","Q9_refund_rate_night_day","refund_rate_pct")]:
        for row in sql[q]:
            compare(q+" "+row["band"],row[field],a[key][row["band"].lower()+"_"+prefix],0.0051 if q in ("Q4","Q6") else 0.00006)
    q7=a["Q7_worst_city_night_margin_per_order"]
    assert sql["Q7"][0]["city"]==q7["city"]
    compare("Q7 margin",sql["Q7"][0]["cm_per_order"],q7["night_contribution_margin_per_order_inr"],0.0051)
    compare("Q7 orders",sql["Q7"][0]["orders"],q7["night_orders"])
    q8=a["Q8_night_repeat_rate"]
    for field, key in [("night_customers","night_customers"),("repeat_customers","repeat_customers_2plus"),("repeat_pct","night_repeat_rate_pct")]:
        compare("Q8 "+field,sql["Q8"][0][field],q8[key])
    compare("Q10",sql["Q10"][0]["duplicate_rows_removed"],a["Q10_duplicate_order_rows_removed"])
    compare("Q11",sql["Q11"][0]["raw_utc_rows"],a["Q11_raw_utc_timestamp_rows"])
    q12=a["Q12_night_orders_per_assigned_user"]
    for field,key in [("free_delivery","treatment_mean"),("control","control_mean"),("lift_pct","percent_lift")]:
        compare("Q12 "+field,sql["Q12"][0][field],q12[key])
    print(f"PASS: {len(checks)} comparisons covering Q1-Q12")

if __name__=="__main__":
    main()
