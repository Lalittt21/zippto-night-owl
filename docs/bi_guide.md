# Tableau and Power BI

The interactive dashboard is [docs/index.html](index.html). The same operational data is available as [dashboard/night_owl_metrics.csv](../dashboard/night_owl_metrics.csv) for Tableau and Power BI.

## Packaged Tableau workbook

Download [Zippto Night Owl.twbx](../dashboard/tableau/Zippto%20Night%20Owl.twbx) and open it in Tableau Desktop. The package includes the aggregate CSV and a dashboard called **Night Owl overview** with city, hour, weekly order and service views.

The workbook was generated from Tableau XML by `src/build_tableau.py`. Desktop control failed in this environment, so rendering and filter behavior still need a visual check in Tableau. If Tableau asks for the data source, reconnect it to `dashboard/night_owl_metrics.csv` in your checkout. If a filter changes only one view, use **Apply to Worksheets → All Using This Data Source** on the filter.

Regenerate the package with `python src/build_tableau.py` after updating the CSV.

## Import data into either tool

Each CSV row represents a city, launch week, IST hour, hour band and experiment group. The measures are additive totals. Calculate ratios from sums after applying filters. Week 9 contains the final partial day.

## Tableau

1. Open Tableau Desktop and select **Text File** under Connect.
2. Select `dashboard/night_owl_metrics.csv`.
3. Set `city`, `band` and `experiment_group` as dimensions. Set `week` and `hour` as discrete dimensions.
4. Create calculated fields using the formulas below.
5. Build a city bar chart using City and Contribution per order. Build an hour chart using Hour and Contribution per order. Add orders, net GMV and AOV as text sheets.
6. Add the sheets to a dashboard. Show the city, week, band, hour and experiment group filters. Apply each filter to all operational worksheets using this data source.

| Calculated field | Tableau expression |
|---|---|
| Delivered orders | `SUM([orders])` |
| Net GMV | `SUM([net_gmv])` |
| AOV | `IF SUM([orders]) > 0 THEN SUM([gmv]) / SUM([orders]) END` |
| Contribution per order | `IF SUM([orders]) > 0 THEN SUM([contribution]) / SUM([orders]) END` |
| On time rate | `IF SUM([orders]) > 0 THEN SUM([on_time_orders]) / SUM([orders]) END` |

Format the last field as a percentage. Format monetary fields as INR.

## Power BI Desktop

1. Select **Get data**, then **Text/CSV**, and choose the same CSV.
2. Load the table and name it `night_owl_metrics`. Set week and hour to whole numbers and the financial measures to decimal numbers.
3. Create these measures in the table.

```dax
Delivered Orders = SUM(night_owl_metrics[orders])
Net GMV = SUM(night_owl_metrics[net_gmv])
AOV = DIVIDE(SUM(night_owl_metrics[gmv]), [Delivered Orders])
Contribution per Order = DIVIDE(SUM(night_owl_metrics[contribution]), [Delivered Orders])
On Time Rate = DIVIDE(SUM(night_owl_metrics[on_time_orders]), [Delivered Orders])
```

4. Add cards for the measures, a city bar chart and an hour chart for contribution per order. Add slicers for city, week, band, hour and experiment group.
5. Format the on time rate as a percentage and monetary measures as INR.

## Interpretation

Hour `-1` means a store night with no delivered orders. These rows carry fixed cost and use the group `unallocated`. Other fixed costs are allocated across delivered orders in the same store and night. Filtering by hour or group may exclude unallocated costs.

The operational CSV contains aggregate data only. The experiment comparison uses assigned users, including users with zero orders. Use the experiment section of the interactive dashboard and [preliminary findings](../reports/preliminary_findings.md) for those estimates and confidence intervals.

To regenerate the website, CSV and Tableau package, run `python src/analyze_challenge.py`, `python src/build_dashboard.py` and `python src/build_tableau.py` from the repository root. To change the website design without rebuilding the data, edit the files in `dashboard/` and run `python src/render_site.py`.
