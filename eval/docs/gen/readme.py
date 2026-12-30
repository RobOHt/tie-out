"""Writes README.md: counts are read from the finished HTML, page counts are the <section> pages (checked against PDF with pdf.sh)."""
import glob
import os
import re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = {
"01": ("Valuation report, HVAC contractor, Ontario", "Reported and normalized EBITDA side by side; weights 1, 2, 3; selected EBITDA $985,000 next to a weighted average of $985,150; selected 4.5x against a median of 4.6x (even number of deals); selected rate 18.0% against a computed 18.2%; conclusion rounded to $4,100,000; two methods 0.7% apart."),
"02": ("CIM financial section, bakery, Ohio (thousands)", "Fiscal year ends in September, twelve months to December equal calendar 2025; top five customers do not add to sales; growth and CAGR are both 9.1%; printed columns miss by 1 (rounding note); mix adds to 99.9 but prints 100.0%; reported and adjusted EBITDA."),
"03": ("Teaser, dental laboratory, Arizona (1 page)", "Average price $164 and capital spending $164,000 are unrelated; rounded side panel repeats table figures; 58% digital share is an approximate figure."),
"04": ("Quality of earnings summary, IT services, Texas", "Three EBITDA definitions; diligence-adjusted EBITDA nearly equals reported EBITDA by coincidence; TTM overlaps FY24; adjusted EBITDA falls while reported rises; annualized recurring revenue differs from TTM revenue; small unexplained cash difference."),
"05": ("Letter of intent, sign maker, British Columbia (pure prose)", "Threshold band where the whole difference counts, not the excess; deposit is inside the closing cash; maximum price 4.56 times against the 4.25 offered; balance off by $1 from the rounded instalment (note)."),
"06": ("Sources and uses, car washes, Georgia (thousands)", "Average per car is total over total, not the mean of the rows; prose in $M, table in thousands; equity is a balancing figure; downside holds tax constant on purpose."),
"07": ("Working capital peg memo, plumbing wholesaler, Michigan (thousands)", "Peg rounded to 3,500 from 3,513; twelve-month and six-month averages; collar pays only the excess; dollar signs on figures that are in thousands; payables shown in brackets."),
"08": ("Buyer comparison memo, landscaping, Alberta", "Highest headline is not the most cash; fee charged on headline including the earn-out; discount percentages are judgement; recommendation is neither the top price nor the top cash."),
"09": ("DCF summary, clinic software, Nova Scotia", "Scenario rates 17/19/23% differ for a stated reason; terminal value uses the 4.5-year factor; weighted value $4.90M near base value $5.00M; stretch and cautious values come from a model outside the document; sum of present values off by 1 (note)."),
"10": ("Asset or stock sale with price allocation, auto body, Nebraska", "Total gain is the same in both structures but the tax differs; allocation total exceeds the cash price by the payables; original cost of equipment is not its tax basis; gross-up is more than the tax difference."),
"11": ("Lender credit summary, machine shop, Wisconsin", "Revolver counted as drawn in leverage and as full in collateral; lending value $8,544K almost equals debt of $8,540,000; fiscal year ends in March; other lender's note included on purpose."),
"12": ("Earn-out schedule, marketing agency, Quebec (contract style)", "Straight-line payment between threshold and target; catch-up equals a missed year only by circumstance; year with result above target still pays the maximum; examples are illustrations, not forecasts."),
"13": ("Quality of earnings review, food distributor, Quebec (thousands)", "Same rebate added in one year and deducted in the next; company EBITDA rises while corrected EBITDA falls; fiscal quarters are not calendar quarters; only two customers listed; columns off by 1 (note)."),
"14": ("Teaser, boatyard and marina, Nova Scotia (1 page)", "Price range in $M and multiple range show the same digits; appraised land is included in the range, not added; EBITDA deliberately not adjusted; occupied slips rounded to a whole number."),
"15": ("DCF with value per share, device components, Minnesota (thousands)", "Exit value discounted 5.0 years, last cash flow 4.5; selected 13.5% against a computed 13.6%; printed factors rounded, values from unrounded factors; per share on diluted count; entry multiple above exit multiple; sensitivity grid."),
"16": ("Offer letter with price table, climbing gyms, Colorado", "Two multiples, blended 5.52x is a result and not chosen; one adjustment raises and one lowers EBITDA; half of prepaid dues counted as debt; escrow on enterprise value, reinvestment on equity value."),
"17": ("CIM financial section, cabinet maker, Manitoba (thousands)", "Three half years listed, only two make calendar 2025; budget column has no add-backs, so both EBITDA lines agree; budget margin below last year's adjusted margin; round budget figure; balance sheet."),
"18": ("Lender refinancing paper, trucking, Saskatchewan", "Coverage lower under the new loan for a stated reason; loan-to-value leaves out the new tractors; stress case below the minimum on purpose; loan proceeds split with a remainder."),
"19": ("Share appraisal, survey firm, Oregon", "Two discounts of 10% and 20% make 28%, not 30%; quartiles by interpolation; multiples given without prices; $54.00 rounded from $54.22; selected EBITDA between average and latest; two approaches close together."),
"20": ("Earn-out explainer, training software, Massachusetts", "Second payment is net of the first; same revenue pays $966,000 in one place and $772,800 in another (retention test); probability-weighted value is not any one outcome; made-up example figures."),
"21": ("Working capital target memo, planters, Ontario (thousands)", "Seasonal target is above the annual average on purpose; no band; target rounded to 3,385; sales growth 6.0% near working capital growth 6.7%; differences off by 1 (note); dollar signs on thousands."),
"22": ("Funding and closing-day payments, moving company, Tennessee", "Two prices and two loans; commission and escrow on the business price only; cash wired is not the total received; multiple before a manager's salary, coverage after it; buyer's cash is a balancing figure."),
"23": ("Review of final bids, testing laboratory, Pennsylvania (thousands)", "Best score is not the highest value; notes worth less than face value because the discount rate exceeds the note rate; simple interest on one note, level payments on the other; weighted scores."),
"24": ("Share or asset sale, printer, British Columbia", "Lower price leaves more after tax; taxable and untaxed halves of the gain are equal but different things; refundable tax; exemption worth stated separately from the gap."),
}
rows, tot = [], [0, 0, 0]
for p in sorted(glob.glob(os.path.join(ROOT, "html", "*.html"))):
    t = open(p, encoding="utf-8").read()
    n = os.path.basename(p)[:2]
    c = [len(re.findall('data-k="%s"' % k, t)) for k in ("input", "derived", "restated")]
    tot = [a + b for a, b in zip(tot, c)]
    rows.append("| %s | %s | %d | %d | %d | %d | %s |" % (n, D[n][0], t.count("<section"), *c, D[n][1]))
head = "| No. | Type | Pages | Input | Derived | Restated | Honest traps (nothing is wrong) |\n|---|---|---|---|---|---|---|\n"
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("""# Test documents: valuations and sales of small private companies

24 invented documents that are internally correct. Set A is 01 to 12, set B is 13 to 24. Each set holds one document of each of the
twelve types. Companies, advisers and buyers are made up. The names were not checked against company registers.

Letter size, one `<section>` per printed page, no scripts, no external files.

## Marking

`<span data-n="key" data-k="input|derived|restated" data-from="key1,key2">$605,000</span>`

- `input`: given. Selected, rounded by choice or judged figures are inputs too.
- `derived`: can be recomputed from the figures in `data-from`.
- `restated`: the same figure again; `data-from` names the first full-precision print. Keys end in `__r1`, `__r2`.

The sign may differ between a figure and its restatement, e.g. (510) in a column of deductions and $510,000 in prose.
Values are carried unrounded and rounded only for printing, half up. Documents where this makes a printed sum miss by one say so.
Contract clause numbers, dates, years and incidental counts (days, staff, shops) are not wrapped.

## Set A

""" + head + "\n".join(rows[:12]) + "\n\n## Set B\n\n" + head + "\n".join(rows[12:]) + """

Totals: %d input, %d derived, %d restated.

## Commands

    python3 gen/build.py               write html/ (modules a1-a4 are set A, b1-b4 set B)
    python3 gen/verify.py              independent check from the printed values; -v shows the rule used for each figure
    python3 gen/verify.py --mutate     how often the check would accept a figure that is 3%% off
    sh gen/pdf.sh DIR [NN]             print to PDF with a local headless Chromium and compare page counts
    python3 gen/readme.py              rewrite this file

`verify.py` shares no code with the generator. For most figures it searches simple rules (sums, ratios, growth, averages, quartiles, present
values, loan payments) and requires that all listed sources are used. %d figures have a formula written by hand in `verify_formulas.py`.
A match shows that a printed figure follows from its listed sources. It does not prove that the wording around it is right; the text was
reread separately. Low-precision figures (4.5x, 7%%) naturally accept small shifts.
""" % (*tot, 24))
