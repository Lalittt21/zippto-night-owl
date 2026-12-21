# Analysis plan

## 1. Inventory and grain

Identify every file/table, row grain, key, time field, currency/unit, and relationship. Confirm how a user is assigned to the delivery-fee experiment and whether assignment is stable. Keep the source data immutable.

## 2. Quality audit

For each issue, record the detection rule, affected records, treatment, and before/after counts and totals:

- Duplicate order, item, customer, store, or rider records
- City spelling aliases and unmatched city values
- UTC versus IST timestamps, especially the midnight boundary
- Negative refund rows and partial/full refund behavior
- Test orders and their identifying fields
- Missing keys, impossible values, and join multiplication

Reconcile counts and financial totals at each stage. Do not silently drop or impute records.

## 3. Metric build

Build an order-level table with a documented city, local timestamp, hour band, experiment group, order status, gross value, discount, refund, net revenue, rider cost, packaging cost, store cost, and contribution margin. Resolve whether failed/cancelled orders incur any costs from the supplied rules.

Primary unit-economics result:

`contribution margin = net revenue - rider cost - packaging cost - allocated store cost`

Report both per-order means and aggregate margin, with order counts and the time window. Break out midnight-to-4 AM versus the comparison hours, then by city and hour.

## 4. Business-question answers

Transcribe all 12 questions exactly. For each, provide the answer, period/population, metric definition, query/notebook cell, and any caveat. Use one shared metric layer so answers, dashboard, and memo agree.

## 5. Experiment readout

Use assignment as the treatment (intent-to-treat), not whether a user redeemed or noticed the offer. Check group balance and assignment integrity. Estimate group differences for conversion, frequency, AOV, and contribution margin. Account for the randomization unit and repeated observations; use confidence intervals and an appropriate significance method. Check treatment effects by week to detect novelty/decay. State multiple-testing and sample-size limitations.

## 6. Dashboard and memo

Dashboard filters: city, hour band, week, experiment group. Required measures: orders, GMV, AOV, margin/order, repeat rate, on-time rate, and drill-down. The memo should state a clear decision, three pieces of evidence, risks, and any assumptions that could change the decision.

## 7. Walkthrough preparation

Be ready to explain one cleaning decision, the margin build-up, experiment randomization and uncertainty, validation of AI-generated work, and one AI error found and corrected.
