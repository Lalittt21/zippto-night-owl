# Zippto Night Owl

Analysis of Zippto's midnight-to-4 AM grocery delivery launch: are late-night orders profitable, and does free delivery create lasting customer value?

## Status

Round 2 project in progress. Findings will be added only after the supplied data has been audited and calculations reconciled. This repository is intended to show the analysis, its decisions, and its limitations; it does not claim results before the work is complete.

## Questions

1. Are night orders contribution-margin positive by city and hour band?
2. Does free delivery change conversion, order frequency, average order value, or contribution margin?
3. Are any experiment effects sustained across the eight launch weeks, or do they fade?
4. Are night customers also more active during daytime hours?

The full set of 12 business questions will be transcribed from the challenge data/brief before analysis begins.

## Deliverables

- Reproducible SQL queries and/or Python notebook
- Public, login-free dashboard with city, hour-band, week, and experiment-group filters
- One-page CFO memo with a decision, three supporting pieces of evidence, and risks
- Data-quality audit with issue counts and before/after reconciliation
- Experiment analysis with randomization checks, confidence intervals, significance, and week-by-week effects
- Short explanation of AI use, verification steps, and one AI error caught

## Project structure

```text
data/
  raw/          # downloaded challenge data (kept out of Git)
  processed/    # generated analysis tables (kept out of Git)
notebooks/      # exploratory and reproducible analysis
sql/            # auditable query versions
src/            # reusable cleaning and metric code
reports/        # memo and report source files
dashboard/      # dashboard implementation or source
docs/           # metric definitions, decisions, and research notes
```

## Run the analysis

Install the project dependencies with `python -m pip install -r requirements.txt`. Place the extracted v1.1 files either in `data/raw/` or in the original extracted folder name at the project root. Then run:

```bash
python src/analyze_challenge.py
```

The script writes aggregate JSON/CSV outputs under `reports/exports/`. Raw data and generated outputs stay out of Git; the public repository contains the analysis code and documented findings.

## Metric definitions

Definitions will be confirmed against the data dictionary and cost sheet before results are reported.

- **GMV:** gross merchandise value before discounts and refunds, subject to source definitions.
- **Net revenue:** GMV less discounts and refunds, using the challenge's specified treatment.
- **Contribution margin per order:** net revenue less rider, packaging, and applicable store costs.
- **AOV:** clearly state its numerator and whether the denominator is orders or completed orders.
- **Repeat rate:** define the customer cohort and observation window before calculating.

## Data handling and reproducibility

- Preserve source files unchanged in `data/raw/`; do not commit them.
- Record every cleaning rule, affected row count, and before/after reconciliation.
- Use explicit timezone conversion and define the midnight-to-4 AM window in IST.
- Keep refunds, test orders, and duplicates visible in the audit trail.
- Separate descriptive comparisons from causal experiment estimates.
- Never publish a result that cannot be reproduced from the committed code and documented inputs.

## Progress checkpoints

Daily checkpoints are for traceable work and review, not a claimed scoring shortcut. We will commit meaningful completed work, not manufacture changes solely to increase commit frequency.

- **21 Dec:** repo and analysis plan; acquire and inventory dataset.
- **22 Dec:** data dictionary, quality audit, and cleaning decisions.
- **23 Dec:** unit economics and answers to the 12 questions.
- **24 Dec:** experiment design checks, estimates, and uncertainty.
- **25 Dec:** dashboard, memo, and walkthrough notes.
- **26 Dec:** reconcile outputs, review the public links, and prepare the final submission.

The participant portal currently shows submission close as **27 Dec, 11:59 PM IST**. We aim to have a complete reviewed version by 26 Dec, leaving the portal's stated final day as contingency.

## Sources

- India AI Open Round 2 participant brief and supplied dataset (linked from the participant portal)
- External methodological sources will be listed in `docs/references.md` when used
