# Zippto Night Owl

Analysis of Zippto's midnight-to-4 AM grocery delivery launch: are late-night orders profitable, and does free delivery create lasting customer value?

## Status

Final analysis package for India AI Open Round 2. The data audit, 12 answers, experiment readout, interactive website, Tableau workbook and CFO report are available.

- [Answer table](reports/answer_table.md) and [SQL queries](sql/answers.sql)
- [Preliminary findings](reports/preliminary_findings.md)
- [Live interactive dashboard](https://lalittt21.github.io/zippto-night-owl/) and [Tableau and Power BI guide](docs/bi_guide.md)
- [Dashboard HTML source](docs/index.html) and [BI import data](dashboard/night_owl_metrics.csv)
- [Download the Tableau workbook](dashboard/tableau/Zippto%20Night%20Owl.twbx)
- [Five-minute AI-narrated walkthrough video](output/video/Zippto%20Night%20Owl%20Walkthrough.mp4) and [subtitles](output/video/Zippto%20Night%20Owl.srt)
- [Interactive presentation walkthrough](docs/walkthrough.html) and [walkthrough notes](docs/walkthrough.md)
- [CFO memo](reports/cfo_memo.md), [walkthrough](docs/walkthrough.md) and [AI use note](docs/ai_use.md)
- [Submission PDF report](output/pdf/Zippto%20Night%20Owl%20Report.pdf)
- [Streamlit dashboard source](streamlit_app.py)

## Questions

1. Are night orders contribution-margin positive by city and hour band?
2. Does free delivery change conversion, order frequency, average order value, or contribution margin?
3. Are any experiment effects sustained across the eight launch weeks, or do they fade?
4. Are night customers also more active during daytime hours?

The [answer table](reports/answer_table.md) covers all 12 supplied business questions.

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
python src/build_answer_db.py
python src/validate_results.py
python src/build_dashboard.py
python src/build_tableau.py
```

The analysis writes aggregate JSON and CSV outputs under `reports/exports/`. The SQL step creates a local SQLite database under `data/processed/`. The dashboard step produces `docs/index.html` and the aggregate BI import file `dashboard/night_owl_metrics.csv`. Raw data and local databases stay out of Git.

The Tableau step packages the workbook and its CSV. The website source lives in `dashboard/experience.html`, `dashboard/site.css` and `dashboard/site.js`. Run `python src/render_site.py` to rebuild the site from the existing aggregate outputs.

## Streamlit dashboard

Run `streamlit run streamlit_app.py` after installing `requirements.txt`. To publish for the submission form, open [Streamlit Community Cloud](https://share.streamlit.io/), create an app from `Lalittt21/zippto-night-owl`, branch `main`, and entrypoint `streamlit_app.py`. Use Python 3.12 and confirm the app is publicly viewable. Submit the resulting `streamlit.app` URL.

The HTML site is also available on GitHub Pages. The form lists Streamlit among its supported dashboard platforms.

The five-page submission PDF includes a one-page CFO decision memo, city economics, experiment estimates and weekly confidence bands, all 12 answers, and the audit trail. The PDF was generated with `python src/build_report_pdf.py` using ReportLab and the Windows Segoe UI fonts.

## Metric definitions

Definitions follow the supplied data dictionary and cost sheet. See the report and analysis code for the assumptions.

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
- **26 Dec:** expand the report, review the interactive methodology and weekly confidence-band chart, and prepare the release.

The participant portal currently shows submission close as **27 Dec, 11:59 PM IST**. We aim to have a complete reviewed version by 26 Dec, leaving the portal's stated final day as contingency.

## Sources

- India AI Open Round 2 participant brief and supplied dataset (linked from the participant portal)
- External methodological sources will be listed in `docs/references.md` when used

To rebuild the guided presentation from source excerpts, run python src/build_walkthrough.py. The guide includes captured views of the live dashboard and links to the project code.

## Walkthrough video

The five-minute MP4 includes AI-generated narration and burned-in captions. A separate SRT is provided for reuse. The video uses the dashboard screenshots in docs/walkthrough-assets and the analysis outputs generated by src/analyze_challenge.py.

To rebuild, install requirements-video.txt, obtain the en_US-ljspeech-medium Piper voice from the [Piper voice repository](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/medium) with its matching JSON configuration, then run python src/build_walkthrough_video.py PATH_TO_MODEL.onnx. The renderer uses Windows Segoe UI and Consolas fonts.
