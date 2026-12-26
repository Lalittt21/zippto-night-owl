"""Build the expanded submission report from the reproducible analysis outputs."""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/Zippto Night Owl Report.pdf"
FONT_DIR = Path("C:/Windows/Fonts")
for name, file in [("Night", "segoeui.ttf"), ("NightBold", "segoeuib.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
pdfmetrics.registerFontFamily("Night", normal="Night", bold="NightBold", italic="Night", boldItalic="NightBold")
W, H = A4
INK, MUTED, TEAL, NAVY, PALE, PURPLE, LINE, WHITE, RED = map(colors.HexColor,
    ["#193039", "#52676d", "#087d77", "#102b36", "#e7f1ed", "#7864db", "#d9e3e5", "#ffffff", "#ae4b46"])
BODY = ParagraphStyle("body", fontName="Night", fontSize=10.5, leading=15, textColor=INK)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=9, leading=12, textColor=MUTED)

def text(c, value, x, y, width, style=BODY):
    p = Paragraph(value, style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, y-height)
    return y-height

def label(c, value, y):
    c.setFillColor(TEAL)
    c.setFont("NightBold", 12)
    c.drawString(38, y-12, value)
    return y-21

def page(c, title, number, subtitle):
    c.setFillColor(NAVY)
    c.rect(0,H-90,W,90,fill=1,stroke=0)
    c.setFillColor(colors.HexColor("#a6e5d3"))
    c.setFont("NightBold",9)
    c.drawString(38,H-22,"INDIA AI OPEN  /  DATA ANALYST")
    c.setFillColor(WHITE)
    c.setFont("NightBold",22)
    c.drawString(38,H-51,title)
    c.setFont("Night",9)
    c.drawString(38,H-72,subtitle)
    c.setStrokeColor(LINE)
    c.line(38,35,W-38,35)
    c.setFillColor(MUTED)
    c.setFont("Night",8)
    c.drawString(38,22,"Zippto Night Owl  |  Analysis brief  |  IST")
    c.drawRightString(W-38,22,str(number))
    return H-108

def cards(c, items, y):
    width=(W-76-10*(len(items)-1))/len(items)
    for i,(title,value) in enumerate(items):
        x=38+i*(width+10)
        c.setFillColor(PALE)
        c.roundRect(x,y-60,width,60,8,fill=1,stroke=0)
        c.setFillColor(TEAL)
        c.setFont("NightBold",17)
        c.drawString(x+10,y-25,value)
        c.setFillColor(MUTED)
        c.setFont("Night",8)
        c.drawString(x+10,y-44,title)
    return y-75

def section(c, title, body, y):
    y=label(c,title,y)
    return text(c,body,38,y,W-76)-15

def inr(v, digits=0):
    return ("−" if v<0 else "")+"₹"+f"{abs(v):,.{digits}f}"

def main():
    d=json.loads((ROOT/"reports/exports/analysis_results.json").read_text(encoding="utf-8"))
    a,e,audit=d["answers"],d["experiment"],d["audit"]
    city=[]
    import csv
    with (ROOT/"reports/exports/night_margin_by_city.csv").open(encoding="utf-8",newline="") as f:
        city=list(csv.DictReader(f))
    city.sort(key=lambda r:float(r["night_contribution_margin_per_order_inr"]))
    q6=a["Q6_contribution_margin_per_order_night_day"]
    freq=e["night_orders_per_assigned_user"]
    cm=e["night_variable_contribution_margin_per_assigned_user"]
    full=e["night_fully_loaded_contribution_margin_per_assigned_user"]
    conv=e["conversion_to_at_least_one_night_order"]
    aov=e["night_order_gmv_aov"]
    weeks=e["weekly_night_order_frequency_effect"]
    OUT.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(OUT),pagesize=A4)
    c.setTitle("Zippto Night Owl | Final analysis report")
    y=page(c,"CFO decision memo",1,"Decision brief  |  Launch analysis through 23 November 2026")
    y=cards(c,[("Night margin / order",inr(q6["night_contribution_margin_per_delivered_order_inr"],2)),
               ("Order frequency lift",f'{freq["percent_lift"]:.2f}%'),
               ("Variable margin / user",inr(cm["difference"],2))],y)
    y=section(c,"Decision","Pause broad expansion of the free-delivery subsidy. Review Hyderabad and Gurugram night economics, then test a targeted waiver or minimum basket threshold. Keep the service decision separate from the subsidy decision.",y)
    y=section(c,"01  Night operations","29,343 delivered night orders generated "+inr(q6["night_contribution_margin_per_delivered_order_inr"],2)+" per order, versus "+inr(q6["day_contribution_margin_per_delivered_order_inr"],2)+" during the day. Store costs of "+inr(q6["night_fixed_store_cost_total_inr"])+" cover 912 enabled store nights, including 16 with no deliveries.",y)
    y=section(c,"02  Experiment trade-off",f'Free delivery increased night orders per assigned customer by {freq["percent_lift"]:.2f}% (95% interval {freq["ci95_low"]:.3f} to {freq["ci95_high"]:.3f} additional orders per customer). Variable contribution fell by {inr(abs(cm["difference"]),2)} per assigned customer. Conversion and basket value showed no clear lift.',y)
    y=section(c,"03  Durability","The estimated difference fell from "+f'{weeks[0]["difference"]*1000:.1f}'+" additional orders per 1,000 assigned customers in week 1 to approximately zero in week 8. Weekly results are exploratory and cannot establish novelty as the cause.",y)
    y=section(c,"Next decision and risks","Review rider and store costs by city and hour. Randomize a targeted offer and use contribution per assigned customer as the primary outcome. Track service and conversion. Costs exclude marketing and corporate overhead. Using 56 rather than 57 store dates gives about −₹24.36 per night order.",y)
    c.showPage()
    y=page(c,"Night operations",2,"City economics and service comparison  |  Since launch")
    y=cards(c,[("Night orders","29,343"),("Night order share",f'{a["Q3_share_night_orders_since_launch_pct"]:.2f}%'),
               ("Night repeat rate",f'{a["Q8_night_repeat_rate"]["night_repeat_rate_pct"]:.2f}%')],y)
    y=label(c,"Contribution per night order by city",y)
    y=text(c,"All four cities are below break-even on the supplied cost definition. Bars show the size of the loss per delivered order.",38,y,W-76,SMALL)-12
    for row in city:
        value=float(row["night_contribution_margin_per_order_inr"])
        c.setFillColor(INK)
        c.setFont("NightBold",10)
        c.drawString(38,y-11,row["city"])
        c.setFillColor(LINE)
        c.roundRect(145,y-13,265,9,4,fill=1,stroke=0)
        c.setFillColor(RED)
        c.roundRect(145,y-13,265*abs(value)/60,9,4,fill=1,stroke=0)
        c.setFillColor(INK)
        c.drawRightString(W-38,y-11,inr(value,2))
        y-=25
    y-=12
    y=label(c,"Night versus day",y)
    q4,q5,q9=a["Q4_aov_gmv_night_day"],a["Q5_on_time_pct_night_day"],a["Q9_refund_rate_night_day"]
    rows=[("Gross order value",inr(q4["night_aov_gmv_inr"],2),inr(q4["day_aov_gmv_inr"],2)),
          ("On-time delivery",f'{q5["night_on_time_pct"]:.2f}%',f'{q5["day_on_time_pct"]:.2f}%'),
          ("Refunded GMV share",f'{q9["night_refund_rate_pct"]:.2f}%',f'{q9["day_refund_rate_pct"]:.2f}%'),
          ("Contribution / order",inr(q6["night_contribution_margin_per_delivered_order_inr"],2),inr(q6["day_contribution_margin_per_delivered_order_inr"],2))]
    for i,(name,night,day) in enumerate([("Measure","Night","Day")]+rows):
        c.setFillColor(PALE if i==0 else WHITE)
        c.rect(38,y-23,W-76,23,fill=1,stroke=0)
        c.setFillColor(INK)
        c.setFont("NightBold" if i==0 else "Night",10)
        for x,value in [(44,name),(272,night),(408,day)]:
            c.drawString(x,y-15,value)
        y-=24
    y-=15
    y=section(c,"Interpretation","Night service is more often on time, but baskets are smaller and refund share is higher. The 85.72% repeat rate refers to 7,687 of 8,968 customers with at least two night orders in the observed launch period. These operational comparisons are descriptive.",y)
    c.showPage()
    y=page(c,"Experiment evidence",3,"Customer-level assignment  |  42,000 assigned customers")
    y=label(c,"Free delivery minus control",y)
    y=text(c,"Frequency and contribution use all assigned customers, including those with zero night orders. Intervals are approximate 95% confidence intervals.",38,y,W-76,SMALL)-10
    for title,summary in [
        ("Night order frequency",f'{freq["treatment_mean"]:.3f} vs {freq["control_mean"]:.3f} orders per customer; difference +{freq["difference"]:.3f} (CI {freq["ci95_low"]:.3f} to {freq["ci95_high"]:.3f}).'),
        ("Conversion",f'{conv["treatment_mean"]*100:.2f}% vs {conv["control_mean"]*100:.2f}%; difference {conv["difference"]*100:+.2f} percentage points (CI {conv["ci95_low"]*100:+.2f} to {conv["ci95_high"]*100:+.2f}).'),
        ("Night basket value",f'{inr(aov["treatment_mean"],2)} vs {inr(aov["control_mean"],2)}; difference {inr(aov["difference"],2)} (CI {inr(aov["ci95_low"],2)} to {inr(aov["ci95_high"],2)}).'),
        ("Contribution per assigned customer",f'Variable difference {inr(cm["difference"],2)} (CI {inr(cm["ci95_low"],2)} to {inr(cm["ci95_high"],2)}). Fully loaded difference {inr(full["difference"],2)} (CI {inr(full["ci95_low"],2)} to {inr(full["ci95_high"],2)}).')]:
        y=section(c,title,summary,y)
    y=label(c,"Weekly order difference per 1,000 customers",y)
    left,right,bottom,top=70,W-52,y-150,y-12
    def px(i): return left+i*(right-left)/7
    def py(v): return bottom+(v*1000+10)*(top-bottom)/50
    for tick in [-10,0,10,20,30,40]:
        yy=py(tick/1000)
        c.setStrokeColor(LINE if tick else MUTED)
        c.line(left,yy,right,yy)
        c.setFillColor(MUTED)
        c.setFont("Night",8)
        c.drawRightString(left-5,yy-3,str(tick))
    path=c.beginPath()
    path.moveTo(px(0),py(weeks[0]["ci95_high"]))
    for i,w in enumerate(weeks): path.lineTo(px(i),py(w["ci95_high"]))
    for i in reversed(range(len(weeks))): path.lineTo(px(i),py(weeks[i]["ci95_low"]))
    path.close()
    c.setFillColor(colors.HexColor("#ded8f5"))
    c.drawPath(path,fill=1,stroke=0)
    c.setStrokeColor(PURPLE)
    c.setLineWidth(2)
    for i,w in enumerate(weeks):
        if i: c.line(px(i-1),py(weeks[i-1]["difference"]),px(i),py(w["difference"]))
        c.setFillColor(PURPLE)
        c.circle(px(i),py(w["difference"]),2.7,fill=1,stroke=0)
        c.setFillColor(MUTED)
        c.setFont("Night",8)
        c.drawCentredString(px(i),bottom-12,str(w["week_index"]))
    text(c,"Shaded area shows the 95% confidence interval. Week 7 and week 8 intervals include zero. Weekly comparisons are exploratory and unadjusted for multiple testing.",38,bottom-24,W-76,SMALL)
    c.showPage()
    y=page(c,"Answers to 12 questions",4,"Query reference  |  Cleaned data and launch-period definitions")
    city_gmv=a["Q2_net_gmv_by_city_since_launch_inr"]
    answers=[
        ("Q1  Delivered orders",f'{a["Q1_delivered_orders_all_weeks"]:,} across 16 weeks'),
        ("Q2  Net GMV by city","; ".join(r["city"]+" "+inr(r["net_gmv_inr"],2) for r in city_gmv)),
        ("Q3  Night share",f'{a["Q3_share_night_orders_since_launch_pct"]:.2f}% since launch'),
        ("Q4  Gross order value",inr(q4["night_aov_gmv_inr"],2)+" night / "+inr(q4["day_aov_gmv_inr"],2)+" day"),
        ("Q5  On-time rate",f'{q5["night_on_time_pct"]:.2f}% night / {q5["day_on_time_pct"]:.2f}% day'),
        ("Q6  Contribution / order",inr(q6["night_contribution_margin_per_delivered_order_inr"],2)+" night / "+inr(q6["day_contribution_margin_per_delivered_order_inr"],2)+" day"),
        ("Q7  Weakest night city","Hyderabad, "+inr(a["Q7_worst_city_night_margin_per_order"]["night_contribution_margin_per_order_inr"],2)+" across 5,061 orders"),
        ("Q8  Night repeat rate",f'{a["Q8_night_repeat_rate"]["night_repeat_rate_pct"]:.2f}% (7,687 of 8,968 customers)'),
        ("Q9  Refund rate",f'{q9["night_refund_rate_pct"]:.2f}% night / {q9["day_refund_rate_pct"]:.2f}% day, by GMV'),
        ("Q10  Duplicates removed",f'{audit["total_duplicate_rows_removed"]:,} rows'),
        ("Q11  Raw UTC timestamps",f'{audit["raw_utc_stamped_rows"]:,} rows'),
        ("Q12  Night order frequency",f'{freq["treatment_mean"]:.4f} free / {freq["control_mean"]:.4f} control per assigned customer')]
    for title,value in answers:

        p=Paragraph(title,ParagraphStyle("row",parent=SMALL,fontName="NightBold",textColor=INK))
        _,h=p.wrap(145,H)
        p.drawOn(c,38,y-h)
        bottom_y=text(c,value,193,y,W-231,SMALL)
        y=min(y-h,bottom_y)-12
        c.setStrokeColor(LINE)
        c.line(38,y+6,W-38,y+6)
    text(c,"Since launch begins 28 September 2026 at 00:00 IST. Night is 00:00 to 03:59 IST. SQL definitions are in sql/answers.sql.",38,y-4,W-76,SMALL)
    c.showPage()
    y=page(c,"Methods and reconciliation",5,"Audit trail  |  Definitions, assumptions and reproducibility")
    y=cards(c,[("Raw rows",f'{audit["raw_rows"]:,}'),("Delivered orders",f'{audit["clean_status_counts"]["DELIVERED"]:,}'),
               ("Assigned customers","42,000")],y)
    y=section(c,"Cleaning and time zones",f'{audit["raw_rows"]:,} raw rows minus {audit["exact_duplicate_rows_removed"]:,} exact duplicates and {audit["semantic_duplicate_rows_removed"]:,} mirrored duplicates leaves {audit["rows_after_deduplication"]:,}. Excluding {audit["test_rows_removed"]:,} test rows leaves {audit["rows_after_test_removal"]:,} records, including {audit["clean_status_counts"]["REFUNDED"]:,} refunds and {audit["clean_status_counts"]["CANCELLED"]:,} cancellations. All cleaned refunds link to delivered orders. UTC timestamps are converted to IST; app timestamps are treated as IST.',y)
    y=section(c,"Cost definitions","Net GMV subtracts linked refunds. AOV uses gross GMV per delivered order. Net revenue uses 22% of GMV after discounts plus delivery fees, with refund adjustments. Contribution subtracts rider and packaging costs. Night contribution also subtracts ₹2,300 per enabled store night across 57 calendar dates. The final date is partial, so the 56-date sensitivity is also reported.",y)
    y=section(c,"Experiment checks",f'Free delivery had {e["free_delivery_users"]:,} assigned customers and control had {e["control_users"]:,}. The sample-ratio check gives p = {e["sample_ratio_mismatch_p_value_approx"]:.3f}. Prelaunch orders per assigned customer were 3.408 versus 3.414. Frequency comparisons include customers with zero orders. Fully loaded costs are allocated across orders and zero-order store nights as documented in the analysis.',y)
    y=section(c,"Reproduce and review",'Run python src/analyze_challenge.py, then python src/build_answer_db.py and python src/build_dashboard.py. The SQL is in sql/answers.sql. Website source is in dashboard/ and docs/. The packaged Tableau workbook and aggregate CSV are in dashboard/. AI-assisted code was checked against SQL outputs; a misspelled packaging cost column was caught during review.',y)
    text(c,'<link href="https://github.com/Lalittt21/zippto-night-owl" color="#087d77">Open the project repository</link>',38,y,W-76,SMALL)
    c.showPage()
    c.save()
    print(OUT)

if __name__=="__main__":
    main()




