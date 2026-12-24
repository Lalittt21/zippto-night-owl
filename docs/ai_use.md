# AI use and review

AI assisted with the analysis plan, Python and SQL implementation, dashboard, documentation and interpretation. The supplied challenge definitions and cost sheet were used to determine the metrics.

## How the work was checked

- Reconciled raw rows through exact duplicates, mirrored duplicates and test orders. Confirmed that all 10,005 cleaned refund rows link to delivered orders.
- Compared the 12 SQLite query results with the Python analysis results. For example, both produced 316,981 delivered orders and −₹25.62 night contribution per order.
- Checked the experiment assignment split and prelaunch order balance. Included assigned users with zero night orders in the frequency denominator.
- Examined the effect of charging 56 rather than 57 service dates. Night contribution remained negative.

## One mistake caught

The first dashboard export code misspelled the packaging cost column as `packging_cost`. Review caught the mismatch before the export was run. The column reference was corrected to `packaging_cost`, and the export then completed.

## Limitations

The reported confidence intervals use approximate normal methods. Weekly comparisons are exploratory and do not adjust for multiple comparisons. The Windows computer use helper failed to start, so the dashboard was generated as a standalone HTML file with a separate BI import dataset. Its appearance in Tableau and Power BI has not been checked in those desktop applications.
