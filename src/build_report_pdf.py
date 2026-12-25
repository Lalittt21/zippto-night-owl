"""Generate the submission report. Requires ReportLab."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "Zippto Night Owl Report.pdf"
FONT_DIR = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Night", str(FONT_DIR / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("NightBold", str(FONT_DIR / "segoeuib.ttf")))
pdfmetrics.registerFontFamily("Night", normal="Night", bold="NightBold", italic="Night", boldItalic="NightBold")
W, H = A4
INK, MUTED, TEAL, NAVY, PALE = map(colors.HexColor, ["#193039", "#52676d", "#087d77", "#102b36", "#e7f1ed"])
BODY = ParagraphStyle("body", fontName="Night", fontSize=10.5, leading=15, textColor=INK, alignment=TA_LEFT)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=9, leading=12)
WHITE = ParagraphStyle("white", parent=BODY, textColor=colors.white)


def para(c, text, x, y, width, style=BODY):
    p = Paragraph(text, style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, y - height)
    return y - height


def heading(c, section, page):
    c.setFillColor(NAVY)
    c.rect(0, H - 75, W, 75, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#a6e5d3"))
    c.setFont("NightBold", 9)
    c.drawString(38, H - 24, "INDIA AI OPEN  /  DATA ANALYST")
    c.setFillColor(colors.white)
    c.setFont("NightBold", 21)
    c.drawString(38, H - 53, section)
    c.setStrokeColor(PALE)
    c.line(38, 35, W - 38, 35)
    c.setFillColor(MUTED)
    c.setFont("Night", 8)
    c.drawString(38, 22, "Zippto Night Owl  |  Launch analysis  |  IST")
    c.drawRightString(W - 38, 22, str(page))
    return H - 95


def label(c, text, y):
    c.setFillColor(TEAL)
    c.setFont("NightBold", 12)
    c.drawString(38, y - 12, text)
    return y - 20


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("Zippto Night Owl Report")
    y = heading(c, "CFO decision memo", 1)
    y = para(c, "<b>Decision</b>  Keep the night service under review and pause broad expansion of the free delivery subsidy. Prioritize Hyderabad for a cost and service review, then test a targeted offer or minimum basket threshold.", 38, y, W - 76)
    y = label(c, "Evidence for the decision", y - 20)
    for title, text in [
        ("01  Night economics", "Across 29,343 delivered night orders since launch, contribution averaged −₹25.62 per order versus +₹94.88 during the day. Hyderabad was the weakest city at −₹56.49 per night order. Night store costs totalled ₹2,097,600 across 912 enabled store nights, including 16 without deliveries."),
        ("02  Free delivery", "Night orders per assigned user rose from 0.650 to 0.747, a 14.85% lift. The difference was 0.097 orders per user, with a 95% confidence interval of 0.067 to 0.126. Variable contribution fell by ₹12.73 per assigned user, with a 95% interval from −₹14.35 to −₹11.12. Conversion and AOV showed no clear lift."),
        ("03  Effect over time", "The frequency difference was about 0.029 orders per user in week 1 and near zero in week 8. This pattern is consistent with a fading response. It does not establish novelty as the cause."),
    ]:
        y = para(c, "<b>" + title + "</b>", 38, y, W - 76)
        y = para(c, text, 38, y - 3, W - 76) - 13
    y = label(c, "Next decision", y)
    y = para(c, "Review rider and store costs by city and hour. Randomize a targeted fee waiver or basket threshold, with contribution per assigned user as the primary outcome. Track service and conversion alongside it.", 38, y, W - 76) - 14
    y = label(c, "Risks and assumptions", y)
    para(c, "The supplied cost sheet excludes marketing and corporate overhead. Store costs cover 57 calendar dates through the last observed date. Using 56 dates gives about −₹24.36 per night order. Longer term behavior remains uncertain.", 38, y, W - 76, SMALL)
    c.showPage()
    y = heading(c, "Answers to 12 questions", 2)
    y = para(c, "Cleaned delivered orders. Since launch means 28 September 2026 onward. Night is 00:00 to 03:59 IST. Query numbers refer to the repository SQL.", 38, y, W - 76, SMALL) - 12
    answers = [
        ("Q1  Delivered orders", "316,981 across 16 weeks"),
        ("Q2  Net GMV by city", "Bengaluru ₹32,123,771.74 · Mumbai ₹29,164,027.49 · Gurugram ₹17,017,372.66 · Hyderabad ₹16,815,852.52"),
        ("Q3  Night share", "16.89% since launch"),
        ("Q4  AOV", "Night ₹475.08 · Day ₹575.30"),
        ("Q5  On time", "Night 80.31% · Day 66.58%"),
        ("Q6  Contribution per order", "Night −₹25.62 · Day +₹94.88"),
        ("Q7  Weakest night city", "Hyderabad −₹56.49 per order across 5,061 orders"),
        ("Q8  Night repeat rate", "85.72% · 7,687 of 8,968 night customers placed at least two orders"),
        ("Q9  Refund rate", "Night 2.72% · Day 1.81%"),
        ("Q10  Duplicate rows", "3,702 removed"),
        ("Q11  Raw UTC rows", "102,224"),
        ("Q12  Experiment frequency", "Free delivery 0.7467 · Control 0.6501 night orders per assigned user · Lift 14.85%"),
    ]
    for title, value in answers:
        c.setFillColor(PALE)
        c.roundRect(38, y - 17, 150, 17, 4, fill=1, stroke=0)
        c.setFillColor(INK)
        c.setFont("NightBold", 8.5)
        c.drawString(43, y - 12, title)
        bottom = para(c, value, 198, y - 1, W - 236, SMALL)
        y = min(y - 22, bottom - 7)
    c.showPage()
    y = heading(c, "Evidence and methods", 3)
    for title, text in [
        ("Data quality", "The raw file contained 340,249 rows. We removed 1,133 exact duplicates and 2,569 mirrored duplicates, then 900 test rows. The resulting 335,647 rows include 316,981 delivered orders. City aliases were standardized and UTC timestamps converted to IST. All 10,005 cleaned refund rows linked to delivered orders."),
        ("Unit economics", "Net GMV subtracts linked refunds. AOV uses gross GMV per delivered order. Contribution uses 22% of GMV after discounts plus delivery fees, less rider and packaging costs, with refund adjustments. Night costs include ₹2,300 per enabled store per night, even when no order was delivered."),
        ("Experiment design", "Assignment was at customer level. The free delivery group had 21,098 users and control had 20,902. The sample ratio check gave p = 0.339. Prelaunch orders per assigned user were balanced at 3.408 versus 3.414. All assigned users, including those with zero night orders, enter the frequency comparison."),
        ("Additional effects", "Night conversion was 21.53% versus 21.18%, a difference of 0.35 percentage points with a 95% interval from −0.43 to +1.14. AOV differed by ₹0.99 with a 95% interval from −₹4.21 to +₹6.19. Weekly intervals use an approximate normal method and are exploratory."),
        ("Reproducibility", "The repository contains the SQL for Q1 to Q12, Python cleaning and analysis, the dashboard data and the AI review note. The SQL and Python results were reconciled. AI helped draft code and documentation. A misspelled packaging cost column was caught and corrected during review."),
    ]:
        y = label(c, title, y)
        y = para(c, text, 38, y, W - 76) - 15
    url = "https://github.com/Lalittt21/zippto-night-owl"
    para(c, '<link href="' + url + '" color="#087d77">Open the project repository</link>', 38, y, W - 76, SMALL)
    c.showPage()
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()
