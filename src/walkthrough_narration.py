"""Narration for the five-minute Zippto Night Owl video."""
SCENES = [
    {
        "title": "The Night Owl decision",
        "subtitle": "Can midnight delivery create sustainable value?",
        "sentences": [
            "Zippto launched grocery delivery between midnight and four in the morning.",
            "We asked whether night orders cover operating costs and whether free delivery creates value.",
            "Across twenty nine thousand three hundred forty three night orders, margin averaged minus twenty five rupees and sixty two paise.",
            "Our recommendation is to pause broad subsidy expansion and test a targeted offer."
        ]
    },
    {
        "title": "Cleaning the order data",
        "subtitle": "A traceable audit from raw rows to delivered orders",
        "sentences": [
            "The source contained three hundred forty thousand two hundred forty nine raw order rows.",
            "We removed one thousand one hundred thirty three exact duplicates and two thousand five hundred sixty nine mirrored duplicates.",
            "After excluding nine hundred test rows, we retained three hundred sixteen thousand nine hundred eighty one delivered orders.",
            "Refunds were linked back to original delivered orders, and every cleaned refund matched."
        ]
    },
    {
        "title": "Classifying local time",
        "subtitle": "Normalize timestamps before applying the night window",
        "sentences": [
            "Legacy point of sale timestamps are in UTC, while app timestamps use local Indian time.",
            "The analysis converts legacy timestamps to Indian time before assigning the night or day band.",
            "For example, twenty hundred UTC becomes one thirty in the morning on the next local date.",
            "Night runs from midnight inclusive to four in the morning exclusive."
        ]
    },
    {
        "title": "Night economics by city",
        "subtitle": "All four cities have negative night contribution",
        "sentences": [
            "Night contribution averaged minus twenty five rupees and sixty two paise per delivered order.",
            "Day contribution averaged plus ninety four rupees and eighty eight paise per order.",
            "Hyderabad was weakest at minus fifty six rupees and forty nine paise, followed closely by Gurugram.",
            "The calculation includes rider, packaging and night store costs, with linked refund adjustments."
        ]
    },
    {
        "title": "Service and cost assumptions",
        "subtitle": "Better punctuality does not guarantee profitability",
        "sentences": [
            "Night deliveries were on time eighty point three one percent of the time, compared with sixty six point five eight percent by day.",
            "Night baskets averaged four hundred seventy five rupees, versus five hundred seventy five rupees during the day.",
            "We charged all nine hundred twelve enabled store nights, including sixteen without deliveries.",
            "Using fifty six rather than fifty seven service dates still leaves night contribution negative."
        ]
    },
    {
        "title": "The free delivery experiment",
        "subtitle": "Compare customers by their assigned group",
        "sentences": [
            "The experiment assigned forty two thousand customers to free delivery or control.",
            "Free delivery had twenty one thousand ninety eight assigned customers, and control had twenty thousand nine hundred two.",
            "We include customers with zero night orders in both groups when calculating order frequency.",
            "The assignment split and prelaunch order balance were consistent with the planned comparison."
        ]
    },
    {
        "title": "More orders, lower margin",
        "subtitle": "The subsidy increased frequency but reduced contribution",
        "sentences": [
            "Free delivery increased night order frequency by fourteen point eight five percent.",
            "Customers averaged zero point seven four seven night orders with free delivery, versus zero point six five in control.",
            "Variable contribution fell by twelve rupees and seventy three paise per assigned customer.",
            "Conversion and average basket value showed no clear improvement in this experiment."
        ]
    },
    {
        "title": "The effect over time",
        "subtitle": "Read the weekly estimate alongside its uncertainty",
        "sentences": [
            "The weekly chart shows additional night orders per one thousand assigned customers.",
            "The purple line is the estimated difference, and the shaded area is the approximate ninety five percent confidence interval.",
            "The estimated difference fell from about twenty nine orders in week one to nearly zero in week eight.",
            "These weekly comparisons are exploratory and do not establish novelty as the cause."
        ]
    },
    {
        "title": "AI assistance and verification",
        "subtitle": "Trace the results back to code and checks",
        "sentences": [
            "AI assisted with drafting Python, SQL, dashboard layouts and documentation.",
            "The analysis uses the supplied cost sheet and the challenge definitions to calculate the metrics.",
            "We ran all twelve SQL queries and checked twenty four values against the Python results.",
            "The review note also records a packaging column spelling error that was corrected."
        ]
    },
    {
        "title": "The recommended next test",
        "subtitle": "Use contribution as the primary decision metric",
        "sentences": [
            "Pause broad expansion of the free delivery subsidy and review costs in Hyderabad and Gurugram.",
            "Test a targeted fee waiver or minimum basket threshold with randomized assignment.",
            "Measure contribution per assigned customer, while monitoring conversion and service performance.",
            "The report documents assumptions and limitations, including excluded overhead and uncertainty about longer term behavior."
        ]
    }
]

