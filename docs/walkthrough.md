# AI-assisted project walkthrough

Open the [interactive presentation](walkthrough.html) for live links, screenshots, code excerpts and speaker notes.

Use this as a 5-7 minute demonstration. Open the live dashboard, SQL answers, analysis code and report before presenting. Explain the decisions in your own words and show the evidence on screen.

## 1. Problem and decision (45 seconds)

Zippto launched midnight-to-4 AM delivery. We want to know whether night operations cover the supplied costs and whether free delivery creates enough incremental value. The recommendation is to pause broad subsidy expansion, review city costs and test a targeted offer.

## 2. Data cleaning (60 seconds)

Show the audit in the website's Methodology tab and the cleaning code in [analyze_challenge.py](../src/analyze_challenge.py). Explain how UTC legacy timestamps become IST before the night classification. Start with 340,249 rows, remove 1,133 exact and 2,569 mirrored duplicates, then 900 test rows. The clean data has 316,981 delivered orders. Refunds are linked separately to their original orders.

Ask yourself why an order at 20:00 UTC falls in the next day's night window in IST. Demonstrate the time classifier to check your answer.

## 3. Unit economics (60 seconds)

Show the city chart and the cost simulator. Contribution uses the supplied goods margin and delivery fees, less rider, packaging and enabled night-store costs, with refund adjustments. The baseline is -₹25.62 per night order versus +₹94.88 in the day. Hyderabad is -₹56.49 per night order. Store costs include 16 enabled store nights with no deliveries. Explain why changing the number of charged dates changes the result.

## 4. Experiment (90 seconds)

Show the Experiment tab and select weeks 1 and 8. The free-delivery group had 21,098 assigned customers and control had 20,902. Count everyone assigned, including customers with zero night orders. The overall order-frequency lift was 14.85%, while variable contribution fell by ₹12.73 per assigned customer. Conversion and basket value showed no clear lift. The line is the estimated weekly difference and the shading is the approximate 95% confidence interval. Week 8 is near zero. Weekly results are exploratory and cannot establish novelty as the cause.

## 5. AI assistance and verification (60 seconds)

Explain which tasks AI helped with, including drafting code, SQL, dashboard layout and documentation. Show [validate_results.py](../src/validate_results.py) and the [AI review note](ai_use.md). Run python src/validate_results.py after generating the analysis and SQL outputs. It checks 24 values across all 12 questions. Show the documented packaging-column typo and its correction if you can explain the original mismatch. Describe only checks and corrections you personally understand and can demonstrate.

## 6. Decision and limitations (45 seconds)

Open the CFO memo in the [report](../output/pdf/Zippto%20Night%20Owl%20Report.pdf). Explain the cost assumptions, the partial final date, and why the experiment supports a targeted follow-up rather than blanket free delivery. Mention that marketing and corporate overhead are excluded.

## Before presenting

Run the analysis and SQL checks, open the dashboard in a private window, and practice changing a city filter. Be ready to explain the difference between a descriptive city comparison and the randomized experiment, and what a confidence interval communicates. Confirm any recording or live-demo requirements in the participant portal.
