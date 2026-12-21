# Research notes for Zippto Night Owl

## The decision has two parts

1. **Night-service economics:** does the midnight–04:00 service cover the specified rider, packaging, and store costs, by city and hour?
2. **Free-delivery incrementality:** compared with control, does waiving the fee create enough additional customer value to offset the fee revenue given up and any associated cost changes?

Keep these separate. Night operations may be loss-making while the subsidy improves demand, or the night window may be profitable even if free delivery adds little. The CFO decision needs both views.

## Important research implications

- **Use the assigned user as the experiment unit if the assignment file confirms that unit.** Keep each user's assignment stable; do not analyze each order as though it were an independently randomized observation. Microsoft's experimentation guidance emphasizes checking that treatment assignment is correctly linked and consistent for each randomization unit. [Microsoft Research: Data Quality for Trustworthy A/B Testing](https://www.microsoft.com/en-us/research/articles/data-quality-fundamental-building-blocks-for-trustworthy-a-b-testing-analysis/)
- **Analyze intent-to-treat.** Compare users by their assigned free-delivery/control group, including people who never ordered. Filtering to actual redeemers or purchasers selects on behavior that treatment itself may affect.
- **Use contribution margin per assigned user as the main experiment decision metric.** It captures whether a group generated more orders and whether those orders covered the costs. Margin per order is still useful operationally, but it conditions on a customer placing an order and can hide changes in conversion. Report the denominator for every metric.
- **Respect repeated observations.** For whole-period effects, aggregate each user's outcomes over the analysis window, then compare assigned groups. For weekly trends, use user-week outcomes with uncertainty clustered by user (or another method that accounts for repeated observations). Statsig describes aligning experiment analysis with the unit of randomization. [Statsig: Experiments Overview](https://docs.statsig.com/experiments/overview) and [Metric Drill-Down](https://docs.statsig.com/warehouse-native/features/interpreting-results/metric-drill-down)
- **Check randomization before outcomes.** Verify actual assignment counts against the planned 50/50 split, duplicates, missing assignments, stable group assignment, and pre-launch balance by city and available customer history. If allocation is badly imbalanced, investigate logging or assignment problems before interpreting effects.
- **Show uncertainty, not just p-values.** For each group difference, show absolute effect, relative lift, a 95% confidence interval, and p-value. Choose one primary business outcome before comparing many metrics, and call the rest secondary.
- **Do not overstate an eight-week novelty chart.** Estimate treatment-control effects by experiment week. A declining effect is consistent with novelty fading, but it does not prove novelty; seasonality, user mix, operations, and other time changes can also move effects. A review of online controlled experiments describes treatment effects changing over time and warns against assuming a short-term effect is permanent. [The American Statistician review](https://www.tandfonline.com/doi/full/10.1080/00031305.2023.2257237)
- **Normalize timestamps before defining the night window.** Determine which fields are UTC and which are IST, parse them as such, then convert to Asia/Kolkata and define the interval as local time `[00:00, 04:00)`. NIST notes that converting UTC to local time requires knowing the applicable time-zone offset. [NIST: Time and Frequency from A to Z](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-frequency-z-ti)
- **Call the margin measure what the supplied cost coverage supports.** The brief defines net revenue less rider, packaging, and night-store costs. If product cost/COGS, taxes, marketing, or other costs are not supplied, do not call the result full profit; say those items are excluded. If store cost is a fixed shift cost, allocate it once across the relevant orders and document the allocation instead of charging the entire amount to every order.
- **Treat retail research as context, not an answer.** A field study of free-shipping promotions found that higher sales volume can coexist with lower profitability after lost shipping revenue and returns. It supports checking economics beyond order count, but Zippto's own randomized data must decide the result. [Copenhagen Business School: Free Shipping Promotions and Product Returns](https://research.cbs.dk/en/publications/free-shipping-promotions-and-product-returns/)

## What to build

### A. One clean order-level fact table

One row per canonical order, with stable order/customer keys, local IST timestamp, city, hour band, experiment group, status, gross merchandise value, discounts, refunds, net revenue, rider cost, packaging cost, allocated store cost, and contribution margin. Keep an audit table for removed/merged rows so all counts reconcile.

### B. Two complementary margin summaries

1. Operations: orders, net revenue, total margin, and margin/order by city × hour band × week.
2. Experiment: assigned users, conversion, orders/user, AOV, margin/assigned user, and repeat behavior by treatment/control, overall and by week.

Avoid mixing customer-level and order-level denominators in a single chart without labeling them.

### C. Three charts and dashboard

1. **Economics by hour:** net revenue, costs, and contribution margin for each hour band, with city selection.
2. **Experiment outcome over time:** treatment-control difference in margin per assigned user by week, with 95% intervals.
3. **Customer/value tradeoff:** conversion or order frequency beside margin per assigned user by group. This shows if added demand paid for the fee waiver.

Dashboard filters: city, hour band, week, experiment group. Required cards: orders, GMV, AOV, margin/order, repeat rate, on-time percentage. Include group sizes and selected denominators.

### D. One-page CFO memo

Lead with a specific action and conditions: continue the night window, adjust hours/costs, retain the subsidy, target it to a segment/city, or stop it. Support the choice with (1) unit economics, (2) randomized incremental effect, and (3) whether the result holds across weeks/cities. State what is excluded and what evidence could change the recommendation.

## Do this first

1. Download the supplied ZIP from the participant portal and inventory filenames, table grains, keys, dates, and the 12 exact questions.
2. Keep raw data unchanged under `data/raw/` (the starter `.gitignore` excludes it); do not share any user-level records publicly.
3. Build a data-quality report before modeling: duplicate IDs, city aliases, timezone source/offset, refund rows, test orders, nulls, and join row-count changes.
4. Reconcile order and money totals at every cleaning step.
5. Confirm experiment assignment unit, eligibility population, and exact treatment window.
6. Freeze the metric definitions and primary outcome before examining treatment results.
7. Answer the 12 questions with reproducible SQL/notebook cells; then make the dashboard and memo consume those same calculations.

## Sources used

- Microsoft Research, [Data Quality: Fundamental Building Blocks for Trustworthy A/B Testing Analysis](https://www.microsoft.com/en-us/research/articles/data-quality-fundamental-building-blocks-for-trustworthy-a-b-testing-analysis/)
- Statsig, [Experiments Overview](https://docs.statsig.com/experiments/overview) and [Metric Drill-Down](https://docs.statsig.com/statsig-warehouse-native/features/interpreting-results/metric-drill-down)
- The American Statistician, [Statistical Challenges in Online Controlled Experiments: A Review of A/B Testing Methodology](https://www.tandfonline.com/doi/full/10.1080/00031305.2023.2257237)
- NIST, [Time and Frequency from A to Z](https://www.nist.gov/pml/time-and-frequency-division/popular-links/time-frequency-z/time-frequency-z-ti)
- Copenhagen Business School, [Free Shipping Promotions and Product Returns](https://research.cbs.dk/en/publications/free-shipping-promotions-and-product-returns/)
