"""Render the self-contained Night Owl website from aggregate outputs."""

import json

import pandas as pd

from analyze_challenge import ROOT


def main() -> None:
    dashboard = ROOT / "dashboard"
    metrics = pd.read_csv(dashboard / "night_owl_metrics.csv")
    results = json.loads((ROOT / "reports" / "exports" / "analysis_results.json").read_text(encoding="utf-8"))
    experiment = results["experiment"]
    (dashboard / "experiment_summary.json").write_text(json.dumps(experiment, indent=2), encoding="utf-8")
    payload = {
        "metrics": json.loads(metrics.to_json(orient="records", double_precision=10)),
        "experiment": {k: v for k, v in experiment.items() if k != "weekly_night_order_frequency_effect"},
        "weekly": experiment["weekly_night_order_frequency_effect"],
        "audit": results["audit"],
        "economics": results["answers"]["Q6_contribution_margin_per_order_night_day"],
    }
    template = (dashboard / "experience.html").read_text(encoding="utf-8")
    page = (template
            .replace("__SITE_CSS__", (dashboard / "site.css").read_text(encoding="utf-8"))
            .replace("__SITE_JS__", (dashboard / "site.js").read_text(encoding="utf-8"))
            .replace("__DASHBOARD_DATA__", json.dumps(payload, ensure_ascii=True, allow_nan=False)))
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    print("Rendered docs/index.html")


if __name__ == "__main__":
    main()
