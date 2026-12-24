# Project walkthrough

## 1. The decision

Zippto launched delivery between midnight and 4 AM. We ask whether the service covers its supplied operating costs and whether waiving delivery fees creates enough incremental value.

## 2. The data

Start with the supplied order, customer, store, rider cost and assignment files. Explain that order rows can include refunds, tests and duplicates. Convert UTC timestamps to IST before classifying night orders. Refunds link to the original order through the ID without its `-R` suffix.

## 3. The calculations

GMV is the value of goods. Net GMV subtracts refunds. Contribution uses the supplied goods margin and delivery fees, then subtracts rider, packaging and applicable store costs. Include enabled store nights with no orders. Explain why the store cost assumption changes the exact estimate.

## 4. The experiment

Customers were assigned to free delivery or control. Count all assigned users, including those who ordered zero times. Compare frequency, conversion, AOV and contribution with confidence intervals. The weekly frequency effect declines toward zero by week 8.

## 5. The decision

Open [the dashboard](index.html) and filter by city and hour. Show the negative night contribution and Hyderabad’s result. Then show the experiment panel and explain the recommendation in the [CFO memo](../reports/cfo_memo.md).
