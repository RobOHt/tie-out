from core import Doc, rep

# ------------------------------------------------------------------ 19
d = Doc("19", "cedarholt-valuation-report", "Cedarholt Survey and Geomatics, Inc. - Appraisal of 6,000 shares", css="""
body { font: 10.7pt/1.5 'Times New Roman', Times, serif; color: #101010; }
h1 { font-size: 17pt; text-align: center; margin: 60pt 0 6pt; } .c { text-align: center; }
h2 { font-size: 11.5pt; text-transform: uppercase; letter-spacing: 0.05em; margin: 14pt 0 6pt; }
h3 { font-size: 11pt; margin: 10pt 0 3pt; } p { margin: 0 0 8pt; }
table { font-size: 9.8pt; margin: 5pt 0 10pt; } caption { font-weight: bold; padding-bottom: 4pt; }
th { border-top: 2px solid #101010; border-bottom: 1px solid #101010; padding: 3pt 6pt; } td { padding: 2.5pt 6pt; }
tr.t td { border-top: 1px solid #101010; } table { border-bottom: 2px solid #101010; }
table.nar { width: 74%; margin-left: 13%; }
.foot { font-size: 8.8pt; text-align: center; }
.fn { font-size: 8.8pt; border-top: 1px solid #999; padding-top: 4pt; line-height: 1.35; }
sup { line-height: 0; }
""")
d.define("""
rv[23,24,25] n = 5918000 ; 6204000 ; 6531000
eb[23,24,25] n = 702000 ; 781000 ; 846000
av d = mean(eb{23-25})
se d = 820000
em[01,02,03,04,05,06,07,08,09,10] x1 = 3.4 ; 3.9 ; 4.1 ; 4.4 ; 4.6 ; 4.9 ; 5.0 ; 5.5 ; 5.9 ; 6.8
rm[01,02,03,04,05,06,07,08,09,10] x2 = 0.52 ; 0.41 ; 0.48 ; 0.66 ; 0.60 ; 0.57 ; 0.81 ; 0.70 ; 0.97 ; 0.74
eq1 x1 = q1(em{01-10})
emd x1 = med(em{01-10})
eq3 x1 = q3(em{01-10})
rq1 x2 = q1(rm{01-10})
rmd x2 = med(rm{01-10})
rq3 x2 = q3(rm{01-10})
ms x1 = 4.7
rs x2 = 0.60
v1 d = se*ms
v2 d = rv25*rs
w1 p0 = 0.75
w2 p0 = 0.25
vm d = w1*v1+w2*v2
dep n = 95000
ebit n = se-dep
t p0 = 0.27
tx -n = ebit*t
cx -n = 105000
wc -n = 28000
fcf n = ebit-tx+dep-cx-wc
k p0 = 0.17
g p0 = 0.03
cr p0 = k-g
f1 n = fcf*(1+g)
hy f1 = 0.5
adj f4 = rnd((1+k)**hy,4)
vi d = f1/cr*adj
wt p0 = 0.50
ev n = wt*vm+(1-wt)*vi
debt -n = 540000
cash n = 265000
eqv n = ev-debt+cash
sh n = 48000
ps d2 = eqv/sh
dc p0 = 0.10
dm p0 = 0.20
p1_ d2 = ps*(1-dc)
p2_ d2 = p1_*(1-dm)
cd p0 = 1-(1-dc)*(1-dm)
con d2 = 54
blk n = 6000
bp p1 = blk/sh
val d = con*blk
""")
F = '<div class="foot">{{p}}</div>'
types = ["Land surveying, Idaho", "Survey and mapping, Washington", "Civil drafting, Utah", "Land surveying, Colorado", "Geotechnical field services, Oregon",
         "Construction staking, Nevada", "Aerial mapping, California", "Survey and civil design, Montana", "Lidar and mapping, Arizona", "Survey and civil design, Washington"]
d.page("""
<h1>Appraisal of [[blk]] Common Shares of<br>Cedarholt Survey and Geomatics, Inc.</h1>
<p class="c">Salem, Oregon<br>As of December 31, 2025</p>
<p class="c" style="margin-bottom:40pt">Report date: March 27, 2026</p>
<h2>Purpose and conclusion</h2>
<p>One of the founders of Cedarholt Survey and Geomatics, Inc. (&ldquo;Cedarholt&rdquo;) intends to give [[blk]] shares to a family trust. We were engaged to appraise those shares for federal gift tax reporting. The standard of value is fair market value: the price at which the shares would change hands between a willing buyer and a willing seller, neither being compelled to act and both having reasonable knowledge of the relevant facts.</p>
<p>The shares are [[bp]] of the [[sh]] outstanding. They carry one vote each and give their holder no power to direct the company, declare dividends or force a sale. The value we arrive at therefore reflects discounts for lack of control and lack of marketability.</p>
<p>In our opinion the fair market value of the shares was <b>[[con]] per share</b>, or <b>[[val]]</b> for the block.</p>
<p style="margin-top:20pt">Wickiup Appraisal Associates, Eugene, Oregon</p>
""" + F)
d.page("""
<h2>The company and its earnings</h2>
<p>Cedarholt measures land. Its crews set property corners, map road corridors and stake out construction for counties, utilities and developers across the Willamette Valley. It employs 41 people. Revenue comes from several hundred small jobs a year, and no client matters much by itself.</p>
@t; p=23,24,25
c| Exhibit 1. Selected results, years ended December 31 ($)
h| | 2023 | 2024 | 2025
r| Revenue | *rv
r| EBITDA, normalized<sup>1</sup> | *eb
@end
<p>The simple average of the three years of normalized EBITDA is [[av]]. The latest year is higher, but a county road program that ended in November contributed to it. We settled on ongoing EBITDA of [[se]], which lies between the average and the 2025 figure. For revenue, where the road program made little difference, we used the 2025 amount.</p>
<p class="fn"><sup>1</sup> Normalized for officer pay above market and, in 2023, for a settled boundary claim. The company&rsquo;s accountant supplied both amounts; the workpapers are in our file.</p>
""" + F)
d.page("""
<h2>Market approach</h2>
<p>We found ten sales of private surveying and mapping firms that closed between 2021 and 2025. Exhibit 2 gives the multiples as published by the database. The database does not disclose the prices themselves.</p>
@t; l=2
c| Exhibit 2. Private transactions
h| No. | Business | Price to EBITDA | Price to revenue
""" + "\n".join("r| %d | %s | [[em%02d]] | [[rm%02d]]" % (i, t, i, i) for i, t in enumerate(types, 1)) + """
t| | First quartile | [[eq1]] | [[rq1]]
r| | Median | [[emd]] | [[rmd]]
r| | Third quartile | [[eq3]] | [[rq3]]
@end
<p class="fn">Quartiles are found by ranking the ten values and interpolating between neighbors, as most spreadsheet programs do. The table is in order of the EBITDA multiple.</p>
<p>The two columns rank the firms differently, because margins differ. Cedarholt is a mid-sized, steady firm with ordinary margins, and we see it slightly below the middle of the group. We chose [[ms]] EBITDA and [[rs]] revenue.</p>
@t nar
c| Exhibit 3. Market approach
h| | EBITDA | Revenue
r| Measure | [[se]] | [[rv25~d]]
r| Multiple | [[ms]] | [[rs]]
r| Indicated value | [[v1]] | [[v2]]
r| Weight | [[w1]] | [[w2]]
t| Weighted value | | [[vm]]
@end
""" + F)
d.page("""
<h2>Income approach</h2>
<p>We capitalized one year of free cash flow available to lenders and shareholders together.</p>
@t nar
c| Exhibit 4. Income approach ($)
h| | Amount
r| Ongoing EBITDA | [[se~n]]
r| Depreciation | [[dep~-n]]
t| Taxable operating profit | [[ebit]]
r| Federal and Oregon tax at [[t]] | [[tx]]
r| Depreciation added back | [[dep]]
r| Capital expenditures | [[cx]]
r| Growth in working capital | [[wc]]
t| Free cash flow | [[fcf]]
r| Next year, after growth of [[g]] | [[f1]]
@end
<p>The weighted average cost of capital, developed in Appendix B to this report, is [[k]]. Less long-term growth of [[g]], the capitalization rate is [[cr]]. Since cash comes in evenly over the year, the result is multiplied by one plus the cost of capital to the power of one-half, or [[adj]] ([[hy]] being half a year). The income approach indicates [[vi]]. Amounts are carried forward unrounded and shown to the nearest dollar.</p>
""" + F)
d.page("""
<h2>From enterprise value to value per share</h2>
<p>The two approaches agree well. We gave each a weight of [[wt]].</p>
@t nar
c| Exhibit 5. Value per share on a controlling, marketable basis ($)
h| | Amount
r| Enterprise value, weighted | [[ev]]
r| Interest-bearing debt | [[debt]]
r| Cash | [[cash]]
t| Value of all shares | [[eqv]]
r| Shares outstanding | [[sh]]
t| Value per share | [[ps]]
@end
<h2>Discounts</h2>
<p><b>Lack of control.</b> The holder of [[bp]] cannot change how Cedarholt is run. We applied [[dc]], bringing the value to [[p1_]] per share.</p>
<p><b>Lack of marketability.</b> There is no market for the shares, and the shareholders&rsquo; agreement gives the others a right of first refusal. We applied [[dm]], bringing the value to [[p2_]].</p>
<p>The second discount is taken from the amount left after the first. Together they come to [[cd]], and not to the 30% one gets by adding them.</p>
<p>We rounded to [[con]] a share. For [[blk]] shares the value is [[val]].</p>
<h2>Assumptions and signature</h2>
<p>We toured the office and one job site in January 2026, spoke with three officers, and read the financial statements, tax returns, leases and insurance policies for the years shown. We accepted this information as correct. Events after December 31, 2025 were considered only so far as they were known or knowable on that date.</p>
<p>Our work follows Revenue Ruling 59-60 and the Uniform Standards of Professional Appraisal Practice. We have no interest in Cedarholt, present or planned. The appraisal is good only for the date and the use stated on the first page.</p>
<p>Appendix A (statement of qualifications) and Appendix B (cost of capital) are bound separately.</p>
""".replace("the 30% one gets", "the [[ads]] one gets") + F)
d.define("ads p0 = dc+dm")
D19 = d

# ------------------------------------------------------------------ 20
d = Doc("20", "ferncastle-earnout-explained", "Ferncastle Learning Systems, Inc. - How the earn-out works", css="""
body { font: 10.4pt/1.52 'Avenir Next', Avenir, 'Segoe UI', Arial, sans-serif; color: #26282c; }
h1 { font-size: 22pt; line-height: 1.15; margin: 0 0 4pt; color: #0b6e4f; } .d { color: #777; margin: 0 0 14pt; }
h2 { font-size: 12pt; margin: 14pt 0 4pt; color: #0b6e4f; } p { margin: 0 0 7pt; }
table { font-size: 9.2pt; margin: 5pt 0 9pt; } th { border-bottom: 2px solid #0b6e4f; padding: 4pt; text-align: left; } td { padding: 3.6pt 4pt; border-bottom: 1px solid #dfe8e4; }
tr.t td { font-weight: 700; color: #0b6e4f; } .q { background: #eef6f2; padding: 8pt 12pt; margin: 8pt 0; }
.foot { font-size: 8pt; color: #888; }
""")
d.define("""
fl d = 4200000
md d = 5000000
tp d = 6000000
ra p0 = 0.60
rb p0 = 0.90
t1 d = (md-fl)*ra
t2 d = (tp-md)*rb
cap d = t1+t2
nh p0 = 1.00
nl p0 = 0.90
fr p0 = 0.80
op1 d = 4015000
nw1 d = 742000
ex1 d = 386000
co1 -d = 94000
ch1 -d = 211000
cl1 d = op1+nw1+ex1-co1-ch1
nw2 d = 815000
ex2 d = 402000
co2 -d = 120000
ch2 -d = 395000
cl2 d = cl1+nw2+ex2-co2-ch2
nr1 p1 = (op1+ex1-co1-ch1)/op1
nr2 p1 = (cl1+ex2-co2-ch2)/cl1
g1 d = (cl1-fl)*ra
g2a d = (cl2-md)*rb
g2 d = t1+g2a
e2 d = g2*fr
n2 d = e2-g1
a[1,2,3,4] d = 4100000 ; 4900000 ; 5540000 ; 6200000
pa2 d = (a2-fl)*ra
pa3 d = t1+(a3-md)*rb
pr[1,2,3,4] p0 = 0.20 ; 0.35 ; 0.30 ; 0.15
xw2 d = pa2*pr2
xw3 d = pa3*pr3
xw4 d = cap*pr4
xp d = xw2+xw3+xw4
prt p0 = tot(pr{1-4})
dr p0 = 0.13
yr f2 = 2.25
fv d = xp/(1+dr)**yr
up d = 11600000
""")
F = '<div class="foot">Tamarack Hollow Advisors, Boston &nbsp;&ndash;&nbsp; for the sellers of Ferncastle &nbsp;&ndash;&nbsp; {{p}}</div>'
d.page("""
<h1>How your earn-out works</h1>
<p class="d">For the sellers of Ferncastle Learning Systems, Inc., January 2026</p>
<p>You sold Ferncastle on December 31, 2025 for [[up]] in cash plus an earn-out of up to [[cap]]. The contract language is precise but hard going. This note walks through it with numbers. If the two ever disagree, the contract wins.</p>
<h2>What is measured</h2>
<p>Annual recurring revenue, or ARR: the yearly value of all signed subscriptions to Ferncastle&rsquo;s workplace compliance courses on a given day. It is counted twice, on December 31, 2026 and December 31, 2027. One-time content projects do not count.</p>
<h2>What it pays</h2>
@t; l=1
h| ARR on the day | Earned on each dollar in the band | Most the band can pay
r| Up to [[fl]] | nothing | nothing
r| [[fl]] to [[md]] | [[ra]] | [[t1]]
r| [[md]] to [[tp]] | [[rb]] | [[t2]]
r| Above [[tp]] | nothing more | nothing more
t| Maximum | | [[cap]]
@end
<h2>The loyalty test</h2>
<p>The buyer does not want growth that comes only from new customers while old ones leave. So the amount earned is multiplied by a factor that depends on net revenue retention: the ARR from customers you had at the start of the year, measured again at the end of the year, divided by what it was at the start.</p>
<p>At [[nh]] or better, you keep everything. From [[nl]] up to [[nh]], you keep [[fr]]. Under [[nl]], you earn nothing for that measurement date.</p>
<h2>The second date is not a second helping</h2>
<p>At the end of 2027 the formula is run again from the start, and what you were paid for 2026 is subtracted. You can never be asked to give money back.</p>
""" + F)
d.page("""
<h2 style="margin-top:0">A worked example</h2>
<p>These numbers are made up, apart from the starting ARR of [[op1]], which is the actual figure on the day of the sale.</p>
@t
h| | 2026 | 2027
r| ARR at the start of the year | [[op1]] | [[cl1]]
r| New customers | [[nw1]] | [[nw2]]
r| Existing customers buying more | [[ex1]] | [[ex2]]
r| Existing customers buying less | [[co1]] | [[co2]]
r| Customers lost | [[ch1]] | [[ch2]]
t| ARR at the end of the year | [[cl1]] | [[cl2]]
r| Net revenue retention | [[nr1]] | [[nr2]]
@end
<p><b>End of 2026.</b> ARR of [[cl1]] is in the first paying band. You earn [[ra]] of the part above [[fl]], or [[g1]]. Retention passed the test, so you keep all of it.</p>
<p><b>End of 2027.</b> ARR of [[cl2]] fills the first band, worth [[t1]], and reaches into the second, where it earns [[g2a]]. That makes [[g2]]. Retention was only [[nr2]], so you keep [[fr]], or [[e2]]. You already have [[g1]], and the check is for the difference: [[n2]].</p>
<div class="q">Note that new customers do not count in the retention figure. In 2027 of the example, ARR grew nicely and the loyalty test was still missed, because more old customers left.</div>
<h2>When you get paid</h2>
<p>The buyer has 75 days after each December 31 to send its count. You have 20 days to question it. Payment follows within 10 days after that. Disputes over ARR go to an accounting firm that neither side has used in the past three years.</p>
""" + F)
d.page("""
<h2 style="margin-top:0">What is it worth today?</h2>
<p>For your financial planning, we made a rough estimate. We looked at four possible outcomes for ARR at the end of 2027 and guessed how likely each is. We assumed the loyalty test is met in all of them and, to be cautious, that everything is paid at the end.</p>
@t
h| Outcome | ARR, end of 2027 | Earn-out | Chance | Earn-out times chance
r| Hardly any growth | [[a1]] | nothing | [[pr1]] | nothing
r| Slow growth | [[a2]] | [[pa2]] | [[pr2]] | [[xw2]]
r| As in the example | [[a3]] | [[pa3]] | [[pr3]] | [[xw3]]
r| Strong growth | [[a4]] | [[cap]] | [[pr4]] | [[xw4]]
t| Average, weighted by chance | | | [[prt]] | [[xp]]
@end
<p>The money would arrive about [[yr]] years after the sale. Using a discount rate of [[dr]] a year, [[xp]] then is worth [[fv]] now. That is the number we would write down, and it is well under half of the maximum. Do not make any plans that depend on the maximum.</p>
<p>The third outcome shows [[pa3]], where the worked example paid [[e2]] over two dates on the same ARR. The difference is the loyalty test: here we assumed that it is met.</p>
<h2>Things to watch</h2>
<p><b>Discounts.</b> The buyer may bundle Ferncastle courses with its own products. The contract says that ARR is then split by list price. Ask for the list price each quarter.</p>
<p><b>Timing of renewals.</b> A renewal that is late by a week can fall on the wrong side of December 31. The contract allows 30 days&rsquo; grace for renewals, but not for new customers.</p>
<p><b>Your own jobs.</b> The earn-out does not depend on your staying with the company. For tax purposes that matters, and your tax adviser should confirm that the payments will be treated as part of the sale price and not as wages.</p>
<p>We are happy to go through this again when the first count arrives in March 2027.</p>
""" + F)
D20 = d

# ------------------------------------------------------------------ 21
d = Doc("21", "greyfield-seasonal-peg", "Greyfield Planter Co. Ltd. - Setting the working capital target", neg="minus", css="""
body { font: 10.5pt/1.5 'Goudy Old Style', 'Hoefler Text', Georgia, serif; color: #1f1a17; }
h1 { font-size: 16pt; margin: 0 0 3pt; } .m { font-size: 9.6pt; color: #6b5e54; border-bottom: 1px solid #6b5e54; padding-bottom: 7pt; margin-bottom: 12pt; }
h2 { font-size: 11.5pt; font-style: italic; font-weight: normal; margin: 13pt 0 4pt; color: #7a3e1d; }
p { margin: 0 0 8pt; } table { font: 8.7pt/1.4 Arial, Helvetica, sans-serif; margin: 5pt 0 10pt; }
caption { text-align: left; padding-bottom: 3pt; color: #6b5e54; } th { background: #efe6de; padding: 4pt 5pt; } td { padding: 3pt 5pt; }
tr.t td { border-top: 1px solid #7a3e1d; font-weight: bold; } .foot { font-size: 8.6pt; color: #6b5e54; }
""")
d.define("""
ar[1-8] k = 1912000 ; 2745000 ; 968000 ; 611000 ; 2034000 ; 2918000 ; 1027000 ; 648000
iv[1-8] k = 2486000 ; 1204000 ; 1395000 ; 2118000 ; 2640000 ; 1282000 ; 1473000 ; 2251000
ap[1-8] -k = 1378000 ; 1015000 ; 594000 ; 902000 ; 1451000 ; 1083000 ; 632000 ; 957000
nw[1-8] k = ar@+iv@-ap@
a24 k = mean(nw{1-4})
a25 k = mean(nw{5-8})
s24 dk = 9870000
s25 dk = 10460000
gs p1 = s25/s24-1
gm p1 = nw5/nw1-1
up p0 = 0.05
raw dk = nw5*(1+up)
tgt dk = 3385000
gap dk = tgt-a25
car k = 2110000
civ k = 2745000
cpa -k = 1498000
cnw k = car+civ-cpa
dif k = cnw-tgt
pr dk = 8950000
pf dk = pr+dif
wind dk = cnw-a25
esc dk = 150000
""")
F = '<div class="foot">Sorrel Bay Transaction Advisers, Guelph \u2013 {{p}} of {{np}}</div>'
d.page("""
<h1>Greyfield Planter Co. Ltd.: setting the working capital target</h1>
<div class="m">For counsel to the purchaser &nbsp;|&nbsp; January 16, 2026 &nbsp;|&nbsp; Thousands of Canadian dollars throughout</div>
<p>You asked for a paragraph to drop into the share purchase agreement. The paragraph is at the end. Before that we explain why it does not use an annual average, as most agreements do, since the vendor&rsquo;s counsel is likely to ask.</p>
<h2>A business with two seasons</h2>
<p>Greyfield makes resin planters and raised garden beds in Fergus, Ontario. It builds stock all winter, ships to garden centres from March to June, and collects over the summer. Working capital at the end of March is far higher than at the end of September.</p>
@t; p=1-8
c| Working capital at each quarter end, in thousands
h| | Mar 2024 | Jun 2024 | Sep 2024 | Dec 2024 | Mar 2025 | Jun 2025 | Sep 2025 | Dec 2025
r| Receivables | *ar
r| Inventory | *iv
r| Payables | *ap
t| Working capital | *nw
@end
<p>The average of the four quarter ends was [[a24]] in 2024 and [[a25]] in 2025. We left out cash, the bank line, income taxes and the shareholder loan. HST is included in payables.</p>
<h2>Why the average misleads here</h2>
<p>Closing is set for March 31, 2026, right at the seasonal peak. If the target were the 2025 average, the purchaser would be handed a company with much more than the target and would have to pay for the excess, although that excess is simply what Greyfield needs in any March. On the vendor&rsquo;s forecast for closing, shown on the next page, the extra payment would come to [[wind]].</p>
<p>The fair comparison for a March closing is another March.</p>
""" + F)
d.page("""
<h2>From last March to this March</h2>
<p>Working capital was [[nw5~dk]] in March 2025, up [[gm]] from March 2024. Sales grew [[gs]] from calendar 2024 to calendar 2025, from [[s24]] to [[s25]]. The two moved roughly together, which is what one would hope to see.</p>
<p>Spring orders booked by January 9 are running about [[up]] ahead of last year. We raised the March 2025 balance by that percentage, which gives [[raw]], and rounded up to [[tgt]]. That is [[gap]] above the 2025 average.</p>
<h2>What the vendor&rsquo;s forecast implies</h2>
@t
c| Vendor&rsquo;s forecast for March 31, 2026, in thousands
h| | Amount
r| Receivables | [[car]]
r| Inventory | [[civ]]
r| Payables | [[cpa]]
t| Working capital | [[cnw]]
r| Target | [[tgt~k]]
t| Under target | [[dif]]
r| Purchase price in the letter of intent | [[pr~k]]
t| Price after the adjustment | [[pf~k]]
@end
<p>There is no tolerance band: any difference, however small, moves the price. We would keep it that way. At this time of year Greyfield&rsquo;s balances change by more in a single week than any band the parties might agree on, and a band invites one side to aim for its edge.</p>
<h2>If closing is delayed</h2>
<p>The target holds for a closing between March 24 and April 7. If it moves to the end of June, the starting point should be the June 2025 balance of [[nw6~dk]], raised by the same percentage. We have not calculated that figure for you because the order book will have changed by then. A closing in the autumn would need a target far below the spring level, and we would want to be consulted.</p>
""" + F)
d.page("""
<h2>Suggested wording</h2>
<p style="margin-left:24pt">&ldquo;<b>Target Working Capital</b>&rdquo; means [[tgt]] thousand. If Closing Working Capital is greater than Target Working Capital, the Purchase Price is increased by the difference. If Closing Working Capital is less than Target Working Capital, the Purchase Price is reduced by the difference. The Vendor shall deliver an estimate three Business Days before Closing, and the Purchase Price paid at Closing shall be based on that estimate. The Purchaser shall deliver a final statement within 75 days after Closing.</p>
<p style="margin-left:24pt">An amount of [[esc]] thousand shall be withheld from the Purchase Price and placed in escrow until the final statement is settled. It secures only the adjustment under this section.</p>
<h2>Three things the wording leaves open</h2>
<p><b>Slow stock.</b> Last season&rsquo;s terracotta colour did not sell. The vendor carries it at cost. We suggest a schedule that sets a value for each discontinued line before closing, since arguing about it afterwards costs more than the planters are worth.</p>
<p><b>Volume rebates.</b> Two garden centre chains earn rebates on their spring purchases. The accrual at March 31 is an estimate. State in the agreement how it is made.</p>
<p><b>Early payers.</b> The vendor could offer customers a discount for paying before closing. That would turn receivables into cash, which the vendor keeps. The agreement should forbid any change in credit terms before closing.</p>
<h2>Where the numbers come from</h2>
<p>Quarter-end balances are from the company&rsquo;s internal statements. We agreed those for December 2024 and December 2025 to the inventory counts and to bank-confirmed receivables listings. The other six dates were not tested. Averages and differences are calculated before rounding, so a difference may be out by one in the last digit.</p>
""" + F)
D21 = d
DOCS = [D19, D20, D21]
