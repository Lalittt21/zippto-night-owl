# Answers to the 12 business questions

All answers use cleaned, delivered orders. Since launch means 28 September 2026, 00:00 IST onward. Night is 00:00 through 03:59 IST. The SQL for each row is in [answers.sql](../sql/answers.sql). Run `python src/build_answer_db.py` to create the local database and export the query results.

| Question | Answer | Query |
|---|---|---|
| 1. Delivered orders across 16 weeks | 316,981 | Q1 |
| 2. Net GMV by city since launch | 1. Bengaluru ₹32,123,771.74, 2. Mumbai ₹29,164,027.49, 3. Gurugram ₹17,017,372.66, 4. Hyderabad ₹16,815,852.52 | Q2 |
| 3. Night share since launch | 16.89% | Q3 |
| 4. AOV since launch | Night ₹475.08, day ₹575.30 | Q4 |
| 5. On time since launch | Night 80.31%, day 66.58% | Q5 |
| 6. Contribution per order since launch | Night −₹25.62, day ₹94.88 | Q6 |
| 7. Lowest night contribution per order | Hyderabad, −₹56.49 across 5,061 orders | Q7 |
| 8. Night repeat rate | 85.72%, or 7,687 of 8,968 night customers | Q8 |
| 9. Refund rate since launch | Night 2.72%, day 1.81% | Q9 |
| 10. Duplicate rows removed | 3,702 | Q10 |
| 11. Raw UTC stamped rows | 102,224 | Q11 |
| 12. Night orders per assigned user | Free delivery 0.7467, control 0.6501, lift 14.85% | Q12 |

GMV is gross merchandise value. Net GMV subtracts linked refunds. AOV uses gross GMV per delivered order. Refund rate divides refunded GMV by gross GMV. On time means delivered minutes do not exceed promised minutes.

Contribution uses the supplied goods margin and delivery fees, less rider and packaging costs. Linked refunds reduce the goods margin component. The night calculation also charges ₹2,300 for each enabled store on each of 57 calendar dates, including 16 store nights without delivered orders. See [preliminary findings](preliminary_findings.md) for the sensitivity to using 56 dates.

The experiment uses all assigned customers, including those with zero night orders. See [preliminary findings](preliminary_findings.md) for confidence intervals and the weekly readout.
