"""Build the presentation guide from real project code excerpts."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Lalittt21/zippto-night-owl/blob/main/"

def excerpt(file, marker, count):
    lines = (ROOT / file).read_text(encoding="utf-8-sig").splitlines()
    start = next(i for i,line in enumerate(lines) if marker in line)
    snippet = "\n".join(lines[start:start+count])
    url = REPO + file + "#L" + str(start+1) + "-L" + str(min(start+count,len(lines)))
    return snippet, url, start+1

def main():
    steps = [
      dict(title="The decision", time="45 sec", live="overview", image="operations",
        action="Show Operations. Select Hyderabad, then reset the filters.",
        speech="Zippto launched delivery between midnight and 4 AM. Our questions are whether night orders cover the supplied costs and whether free delivery creates incremental value. Across 29,343 delivered night orders, contribution averaged minus ₹25.62 per order. Hyderabad was the weakest city at minus ₹56.49.",
        evidence="The dashboard starts with night operations. City filters recalculate ratios from aggregate totals.",
        code=("sql/answers.sql","-- Q6",7)),
      dict(title="Clean the data", time="60 sec", live="methods", image="methods",
        action="Open Methodology, choose Data cleaning, and select each audit stage.",
        speech="The raw file contains 340,249 rows. We removed 1,133 exact duplicates, 2,569 mirrored duplicates and 900 test rows. That leaves 316,981 delivered orders across the full 16 weeks. Legacy timestamps are converted to IST before classification. Refunds link back to the original order.",
        evidence="The time conversion below is from the analysis code. For example, 20:00 UTC becomes 01:30 IST the next day.",
        code=("src/analyze_challenge.py","def local_time(",12)),
      dict(title="Understand the costs", time="60 sec", live="methods", image="methods",
        action="Choose Unit economics. Move the cost slider, then restore the supplied cost.",
        speech="Contribution includes the goods margin and delivery fees, with refund adjustments, less rider, packaging and night-store costs. Night contribution was minus ₹25.62 per order versus plus ₹94.88 during the day. The calculation charges all 912 enabled store nights, including 16 without deliveries. The simulator holds volume and other costs constant.",
        evidence="The code subtracts total fixed store costs from variable contribution. The 57-date assumption includes a partial final date.",
        code=("src/analyze_challenge.py","night_variable_cm = float",4)),
      dict(title="Read the experiment", time="75 sec", live="experiment", image="experiment",
        action="Open Experiment. Select Week 1 and Week 8 and compare the shaded ranges.",
        speech="Customers were assigned to free delivery or control. We include all 42,000 assigned customers, even those with no night orders. Free delivery increased night order frequency by 14.85%, while variable contribution fell by ₹12.73 per assigned customer. The weekly difference approached zero by week 8. The shaded band shows approximate 95% confidence intervals. The weekly pattern does not establish novelty as the cause.",
        evidence="The SQL left join retains assigned customers who placed no night orders. The Python analysis also fills missing counts with zero.",
        code=("sql/answers.sql","-- Q12",12)),
      dict(title="Check the answers", time="60 sec", live="overview", image=None,
        action="Open the SQL answers and run the reconciliation commands below if your local checkout includes the validation script.",
        speech="I can trace the 12 answers to SQL queries and compare them with the Python outputs. The validation script checks 24 values, including city totals, margins and experiment frequency. The analysis and query scripts create the outputs used for this check.",
        evidence="Run python src/analyze_challenge.py, then python src/build_answer_db.py, then python src/validate_results.py. The expected result is PASS: 24 comparisons covering Q1-Q12. Raw challenge files are required locally.",
        code=("src/validate_results.py","def compare(",8)),
      dict(title="Explain AI assistance", time="60 sec", live="methods", image=None,
        action="Open the AI review note and show the code or query you have just explained.",
        speech="AI assisted with drafting the analysis, SQL, dashboard and documentation. The supplied definitions and cost sheet guided the calculations. We checked the cleaning counts, reconciled SQL against Python and examined the 56 versus 57 date assumption. The review note records a packaging-column spelling mismatch that was corrected. I can explain and reproduce the checks shown here.",
        evidence="Describe only checks you personally understand. The AI review note documents the typo. Weekly comparisons are exploratory and do not adjust for multiple testing.",
        code=None),
      dict(title="Recommend the next test", time="45 sec", live="experiment", image=None,
        action="Open the CFO memo in the report. Summarize the decision and the main uncertainty.",
        speech="I recommend pausing broad expansion of the free-delivery subsidy, reviewing Hyderabad and Gurugram costs, and testing a targeted waiver or minimum basket threshold. Use contribution per assigned customer as the primary outcome and track conversion and service. The cost sheet excludes marketing and corporate overhead, and longer-term behavior remains uncertain.",
        evidence="The five-page report includes the one-page CFO memo, city comparisons, experiment results, all 12 answers and the audit trail.",
        code=None)
    ]
    sections=[]
    for i,s in enumerate(steps):
        code=""
        if s["code"]:
            file,marker,count=s["code"]
            snippet,url,line=excerpt(file,marker,count)
            if file == "src/validate_results.py":
                url = REPO + file
            code='<div class="source"><div class="source-head"><b>'+escape(file)+' · L'+str(line)+'</b><button class="copy" type="button">Copy code</button></div><pre><code>'+escape(snippet)+'</code></pre><a href="'+escape(url,quote=True)+'" target="_blank" rel="noopener">Open source file ↗</a></div>'
        image=''
        if s["image"]:
            image='<figure><img src="walkthrough-assets/'+s["image"]+'.png" alt="Captured live dashboard, '+s["image"]+' view"><figcaption>Captured from the live dashboard · 26 Dec 2026</figcaption></figure>'
        extra=''
        if i==4:
            extra='<pre class="commands"><code>python src/analyze_challenge.py\npython src/build_answer_db.py\npython src/validate_results.py</code></pre>'
        if i==5:
            extra='<a class="link" href="https://github.com/Lalittt21/zippto-night-owl/blob/main/docs/ai_use.md" target="_blank" rel="noopener">Open AI review note ↗</a>'
        if i==6:
            extra='<a class="link" href="https://github.com/Lalittt21/zippto-night-owl/blob/main/output/pdf/Zippto%20Night%20Owl%20Report.pdf" target="_blank" rel="noopener">Open report ↗</a>'
        sections.append('<article class="slide" id="step-'+str(i)+'" '+('hidden' if i else '')+'><div class="eyebrow">Step '+str(i+1)+' · '+escape(s["time"])+'</div><h2>'+escape(s["title"])+'</h2><div class="action"><b>Show on screen</b><p>'+escape(s["action"])+'</p><a class="link" href="https://lalittt21.github.io/zippto-night-owl/#'+s["live"]+'" target="_blank" rel="noopener">Open live '+escape(s["live"])+' ↗</a></div><div class="narration"><div class="source-head"><b>Speaker notes</b><button class="speak" type="button">Read aloud</button></div><p>'+escape(s["speech"])+'</p></div>'+image+'<p class="evidence">'+escape(s["evidence"])+'</p>'+code+extra+'</article>')
    template=(ROOT/"dashboard/walkthrough_template.html").read_text(encoding="utf-8")
    nav="".join('<button data-step="'+str(i)+'" '+('aria-current="step"' if not i else '')+'><span>'+str(i+1).zfill(2)+'</span>'+escape(s["title"])+'</button>' for i,s in enumerate(steps))
    (ROOT/"docs/walkthrough.html").write_text(template.replace("{{NAV}}",nav).replace("{{SLIDES}}","\n".join(sections)),encoding="utf-8")
    print("Rendered docs/walkthrough.html")

if __name__=="__main__":
    main()


