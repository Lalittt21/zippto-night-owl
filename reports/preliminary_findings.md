# Zippto Night Owl — preliminary findings

Status: reproducible first pass on the supplied v1.1 data. Final dashboard and CFO memo still need to be prepared and reviewed.

## Cleaning and reconciliation

- 340,249 raw order rows.
- Removed 1,133 exact repeated rows and 2,569 mirrored duplicate order rows after normalizing local timestamps and city aliases. The mirrored rows agree on every business field after normalization; no conflicting duplicate IDs were found.
- Removed 900 test rows after de-duplication.
- 316,981 delivered, non-test, de-duplicated orders remain for the 16-week answer.
- Normalized 13 city spellings to four cities. No unparseable timestamps or order-to-store city mismatches were found.
- 102,224 raw timestamps carry a UTC `Z` suffix. `legacy_pos` timestamps are converted from UTC to IST; naive `app` timestamps are treated as IST.
- 10,005 unique refund rows remain. Refund IDs end in `-R`; all link to delivered orders after removing that suffix. Refund segment and launch inclusion follow the original order's IST timestamp.

## Answers at a glance

| Question | Result |
|---|---:|
| Delivered orders, all 16 weeks | 316,981 |
| Net GMV since launch: Bengaluru | ₹32,123,772 |
| Net GMV since launch: Mumbai | ₹29,164,027 |
| Net GMV since launch: Gurugram | ₹17,017,373 |
| Net GMV since launch: Hyderabad | ₹16,815,853 |
| Night share of delivered orders since launch | 16.89% |
| AOV GMV: night / day | ₹475.08 / ₹575.30 |
| On-time: night / day | 80.31% / 66.58% |
| Contribution margin/order: night / day | **−₹25.62 / +₹94.88** |
| Worst night city margin/order | Hyderabad, **−₹56.49** |
| Night repeat rate | 85.72% (7,687 of 8,968 night customers) |
| Refund rate: night / day | 2.72% / 1.81% |
| Duplicate rows removed | 3,702 |
| Raw UTC-stamped rows | 102,224 |

The contribution calculation follows the supplied sheet: `net revenue = 22% × (GMV − discount) + delivery fee`; refunds reduce the 22% gross-margin component. Rider and packaging costs are charged per delivered order. Night-store cost is ₹2,300 per enabled store per night, including zero-order store-nights. The initial calculation charges 16 enabled stores over 57 dates (28 Sep–23 Nov); using 56 full launch weeks instead changes night CM/order to about −₹24.36, so the negative conclusion is unchanged.

## Experiment readout

Assignment is one row per customer and close to the expected 50/50 split (approximate sample-ratio p=0.339). Pre-launch orders per assigned user are balanced (3.408 vs 3.414; p=0.826), and city shares differ by less than 0.5 percentage points.

- Night-order conversion: 21.53% free-delivery vs 21.18% control; +0.35 percentage points (95% CI −0.43 to +1.14 pp; p=0.377). No clear conversion lift.
- Night orders per assigned user: 0.747 vs 0.650; +0.097 orders/user, or +14.85% (95% CI +0.067 to +0.126; approximate p<0.001).
- Night AOV: ₹475.54 vs ₹474.54; +₹0.99 (95% CI −₹4.21 to +₹6.19; p=0.708). No clear AOV effect.
- Variable contribution margin per assigned user: ₹25.71 vs ₹38.44; −₹12.73 (95% CI −₹14.35 to −₹11.12; approximate p<0.001).
- Fully loaded contribution margin per assigned user, with store costs allocated as documented in the analysis: −₹27.57 vs −₹8.14; difference −₹19.43 (95% CI −₹20.81 to −₹18.05; approximate p<0.001).
- The order-frequency effect declines across the eight post-launch weeks and is essentially zero in week 8. This is consistent with a fading effect, but does not prove novelty is the cause or establish longer-term behavior.

## Preliminary CFO direction

Do not recommend blanket free delivery on the basis of order lift alone: it increases order frequency but has no clear conversion or AOV lift and materially lowers contribution margin per assigned user. Night operations are also negative on the supplied cost definition, with Hyderabad the weakest city. Recommend reviewing city and hour economics and testing a targeted offer or minimum basket/eligibility rule before a broader subsidy. The night service and delivery-fee subsidy should be evaluated as distinct levers.

These are first-pass results. Weekly and secondary-metric p-values are exploratory and unadjusted for multiple comparisons. The final memo should state the metric definitions, uncertainty, cost coverage, and the 57-night store-cost assumption.
