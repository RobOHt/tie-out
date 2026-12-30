from core import Doc, rep

# ------------------------------------------------------------------ 07
d = Doc("07", "pellwater-working-capital-peg", "Pellwater Pipe Supply Co. - Working Capital Peg Memo", css="""
body { font: 10pt/1.38 'Courier New', Courier, monospace; color: #111; }
h1 { font-size: 13pt; margin: 0 0 8pt; text-transform: uppercase; }
h2 { font-size: 10.6pt; margin: 12pt 0 4pt; text-decoration: underline; }
.memo { border-top: 1px solid #000; border-bottom: 1px solid #000; padding: 6pt 0; margin-bottom: 10pt; white-space: pre-line; }
p { margin: 0 0 7pt; }
table { font-size: 9.2pt; margin: 4pt 0 6pt; } caption { text-align: left; padding-bottom: 3pt; }
th { border-top: 1px solid #000; border-bottom: 1px solid #000; padding: 3pt 4pt; font-weight: normal; }
td { padding: 1.8pt 4pt; } tr.t td { border-top: 1px dashed #000; font-weight: bold; }
.foot { font-size: 8.6pt; }
""")
MON = ["November 2024", "December", "January 2025", "February", "March", "April", "May", "June", "July", "August", "September", "October"]
d.define("""
ar[1-12] k = 2418000 ; 2302000 ; 2187000 ; 2205000 ; 2341000 ; 2496000 ; 2588000 ; 2674000 ; 2709000 ; 2655000 ; 2611000 ; 2573000
iv[1-12] k = 3104000 ; 3187000 ; 3262000 ; 3351000 ; 3408000 ; 3377000 ; 3290000 ; 3215000 ; 3168000 ; 3122000 ; 3090000 ; 3076000
ap[1-12] -k = 1987000 ; 1904000 ; 1876000 ; 1990000 ; 2144000 ; 2201000 ; 2178000 ; 2133000 ; 2096000 ; 2044000 ; 2019000 ; 1998000
nw[1-12] k = ar@+iv@-ap@
a12 k = mean(nw{1-12})
a6 k = mean(nw{7-12})
hi k = mx(nw{1-12})
lo k = mn(nw{1-12})
diff dk = a6-a12
res dk = 140000
adjp dk = a12-res
peg dk = 3500000
sales dk = 24960000
cogs dk = 18220000
dso f1 = ar12/sales*365
dio f1 = iv12/cogs*365
pct p1 = a12/sales
cap k = 2380000
cai k = 3150000
cal k = 1965000
cn k = cap+cai-cal-res
short dk = peg-cn
col dk = 50000
red dk = short-col
base dk = 15400000
fin dk = base-red
""")
F = '<div class="foot">Privileged and confidential. Page {{p}} of {{np}}.</div>'
d.page("""
<h1>Memorandum</h1>
<div class="memo">TO:      Deal team, Project Elbow
FROM:    Transaction Services, Haverly Stroud LLP
DATE:    November 24, 2025
RE:      Pellwater Pipe Supply Co. - working capital peg</div>
<h2>1. Recommendation</h2>
<p>Set the peg at [[peg]] thousand. All dollar amounts in this memo are in thousands.</p>
<h2>2. Why a peg is needed</h2>
<p>The price of [[base]] thousand assumes that Pellwater comes with enough receivables and stock, net of payables, to run normally. Pellwater sells pipe, valves and fittings to plumbing contractors from two counters in Grand Rapids and Holland, Michigan. Stock builds ahead of the spring and receivables follow in the summer, so a single month end is a poor guide.</p>
<h2>3. Monthly balances</h2>
@t
c| Net working capital by month (in thousands)
h| Month end | Receivables | Inventory | Payables and accruals | Net working capital
""" + rep("r| ^1 | [[ar@]] | [[iv@]] | [[ap@]] | [[nw@]]", MON) + """
t| 12-month average | | | | [[a12]]
t| Last 6 months | | | | [[a6]]
@end
<p>Cash, bank debt, income taxes and a receivable from the owner's brother are left out of every month. The definition is the one in Schedule C of the draft purchase agreement.</p>
""" + F)
d.page("""
<h2>4. What the numbers show</h2>
<p>Net working capital ranged from [[lo~dk]] in November 2024 to [[hi~dk]] in July 2025. The two did not peak together: inventory was highest in March and receivables in July.</p>
<p>On sales of [[sales]] for the twelve months to October 2025, the twelve-month average is [[pct]] of sales. At October 31, receivables stood at [[dso]] days of sales and inventory at [[dio]] days of cost of sales, the latter based on cost of sales of [[cogs]]. Both use a 365-day year and the balance at the end of October rather than an average.</p>
<h2>5. The seller's position</h2>
<p>The seller's accountants suggested the last six months, which gives [[a6~dk]]. The buyer's first draft used twelve months, [[a12~dk]]. It is unusual to see a seller propose the higher number, since a higher peg is harder to meet. We think the seller simply took the most recent months and has not noticed that they leave out the whole of the winter, when balances are lower. The gap between the two averages is [[diff]].</p>
<h2>6. Obsolete stock</h2>
<p>Our count found cast-iron fittings with no sales in over two years. We propose a reserve of [[res]]. It applied throughout the period, so we deduct the same amount from the average and from the closing balance. This leaves the comparison unaffected as long as both sides treat it alike.</p>
<p>Twelve-month average less the reserve is [[adjp]]. We rounded this to [[peg]] for the agreement. The rounding is deliberate and favors the seller slightly.</p>
<h2>7. How the adjustment works</h2>
<p>The draft agreement has a collar of [[col]] on either side of the peg. Inside the collar nothing is paid. Outside it, only the part beyond the collar is paid.</p>
""" + F)
d.page("""
<h2>8. Illustration at closing</h2>
<p>Closing is planned for December 31, 2025. Management's forecast for that date gives the following.</p>
@t
c| Forecast at December 31, 2025 (in thousands)
h| | Amount
r| Receivables | [[cap]]
r| Inventory | [[cai]]
r| Payables and accruals | [[cal~-k]]
r| Reserve for obsolete stock | [[res~-k]]
t| Net working capital as defined | [[cn]]
r| Peg | [[peg~k]]
t| Shortfall | [[short~-k]]
r| Collar | [[col~k]]
t| Reduction in price | [[red~-k]]
r| Price before adjustment | [[base~k]]
t| Price after adjustment | [[fin~k]]
@end
<p>On this forecast the buyer would pay [[red]] less, and the price would be [[fin]]. The figure will move with the actual balances. Every dollar of shortfall beyond the collar reduces the price by a dollar.</p>
<h2>9. Points to settle before signing</h2>
<p>(a) Whether customer deposits on special orders count as payables. They are included in the table above.</p>
<p>(b) Who prepares the closing statement, and how many days the other side has to object. We suggest 60 and 30.</p>
<p>(c) Supplier rebates. Pellwater books them when received, usually in February. We left them out because they are not in Schedule C.</p>
""" + F)
D07 = d

# ------------------------------------------------------------------ 08
d = Doc("08", "fescue-loam-buyer-comparison", "Fescue & Loam Grounds Care Inc. - Comparison of offers", css="""
body { font: 10.8pt/1.5 'Palatino Linotype', Palatino, 'Book Antiqua', serif; color: #23291f; }
h1 { font-size: 19pt; font-weight: normal; color: #3d6b2c; margin: 0 0 2pt; } .by { font-style: italic; margin: 0 0 14pt; }
h2 { font-size: 12.5pt; color: #3d6b2c; margin: 14pt 0 5pt; }
p { margin: 0 0 8pt; }
table { font-family: Verdana, Geneva, sans-serif; font-size: 7.9pt; margin: 5pt 0 9pt; border: 1px solid #9db68f; }
th { background: #dfead8; padding: 5pt 6pt; } td { padding: 4pt 6pt; border-top: 1px solid #d5e0ce; }
tr.t td { font-weight: bold; } tr.s td { background: #f3f7f0; font-style: italic; }
.foot { font-size: 8.4pt; color: #6d7a65; text-align: right; }
""")
d.define("""
eb d = 1620000
cash[1,2,3,4] d = 6900000 ; 5785000 ; 5587500 ; 7290000
note2 d = 890000
note3 d = 1862500
earn1 d = 1200000
roll2 d = 2225000
hl1 d = cash1+earn1
hl2 d = cash2+note2+roll2
hl3 d = cash3+note3
hl4 d = cash4
mu[1-4] x2 = hl@/eb
cp[1-4] p0 = cash@/hl@
pn p0 = 0.90
pe p0 = 0.50
pr p0 = 0.75
ex1 d = cash1+pe*earn1
ex2 d = cash2+pn*note2+pr*roll2
ex3 d = cash3+pn*note3
ex4 d = cash4
debt d = 1140000
f1 p1 = 0.04
f2 p1 = 0.02
lim d = 5000000
fee[1-4] d = lim*f1+(hl@-lim)*f2
net[1-4] d = cash@-debt-fee@
sh1 p0 = 0.50
sh2 p0 = 0.30
sh3 p0 = 0.20
ps1 d = net1*sh1
ps2 d = net1*sh2
ps3 d = net1*sh3
g1 d = net1-net2
g2 d = hl2-hl1
""".replace("hl4 d = cash4\n", "hl4 d = cash4\n").replace("ex4 d = cash4\n", "ex4 d = cash4\n"))
F = '<div class="foot">Prepared for the shareholders by Willet &amp; Crane M&amp;A Advisers, Red Deer &nbsp;|&nbsp; {{p}}</div>'
d.page("""
<h1>Four offers, side by side</h1>
<p class="by">Memo to the shareholders of Fescue &amp; Loam Grounds Care Inc., October 7, 2025</p>
<p>Four written offers came in by last Friday&rsquo;s deadline. The highest price on paper is Buyer B&rsquo;s. The most money on closing day is Buyer D&rsquo;s. We think Buyer A&rsquo;s deserves your most serious attention, and this memo explains why.</p>
<h2>Who they are</h2>
<p><b>Buyer A</b> is a landscaping company from the Lower Mainland that wants a base in Alberta. It has bought six businesses since 2019. <b>Buyer B</b> is a private equity fund building a group of outdoor-services companies; it wants you to keep a stake. <b>Buyer C</b> is an individual with a bank commitment and a good management background, but no experience in this trade. <b>Buyer D</b> is your competitor in Lethbridge. You know that owner better than we do.</p>
<h2>What each one put on the table</h2>
<p>All amounts are in Canadian dollars. Multiples use adjusted EBITDA of [[eb]] for the year ended March 31, 2025, the figure that went to every buyer.</p>
@t
h| | Buyer A | Buyer B | Buyer C | Buyer D
r| Cash on closing | *cash:1-4
r| Vendor note | \u2013 | [[note2]] | [[note3]] | \u2013
r| Earn-out, at maximum | [[earn1]] | \u2013 | \u2013 | \u2013
r| Shares in the buyer&rsquo;s group | \u2013 | [[roll2]] | \u2013 | \u2013
t| Headline price | *hl:1-4
r| Multiple of adjusted EBITDA | *mu:1-4
r| Cash on closing as % of headline | *cp:1-4
@end
<p>Buyer B&rsquo;s headline is [[g2]] above Buyer A&rsquo;s. But more than a third of it is not cash.</p>
""" + F)
d.page("""
<h2>What the promises might be worth</h2>
<p>A dollar promised is worth less than a dollar paid. To compare the offers on one scale we counted cash in full, vendor notes at [[pn]] of face value, Buyer A&rsquo;s earn-out at [[pe]] of its maximum, and shares in Buyer B&rsquo;s group at [[pr]]. These percentages are our judgement, not a calculation. The earn-out depends on renewing two municipal contracts. The shares cannot be sold until the fund sells the whole group, probably in five years or so.</p>
@t
h| | Buyer A | Buyer B | Buyer C | Buyer D
t| Value after our discounts | *ex:1-4
@end
<p>Buyer B still leads on this scale, by a smaller margin than some of you expected, and Buyer C drops to last. If you would rather give the shares no value at all, Buyer B falls to the bottom of the list. How you feel about those shares is really the decision.</p>
<h2>What you would take home on the day</h2>
<p>The company&rsquo;s bank debt of [[debt]] is repaid from the cash on closing. So is our own fee, which is [[f1]] of the first [[lim]] of headline price and [[f2]] of anything above that. The fee is calculated on the headline price, so the maximum earn-out is counted even though it may not be paid. We will refund the difference if it is not.</p>
@t
h| | Buyer A | Buyer B | Buyer C | Buyer D
r| Cash on closing | *cash:1-4
r| Bank debt | [[debt~-d]] | [[debt~-d]] | [[debt~-d]] | [[debt~-d]]
r| Our fee | *fee:1-4~-d
t| Net cash on closing, before tax | *net:1-4
@end
<p>Income tax is not deducted. Your accountants are working on that, and the answer will differ for each of you.</p>
""" + F)
d.page("""
<h2>Why we lean toward Buyer A</h2>
<p>Buyer A gives you [[g1]] more on closing day than Buyer B. It asks for no vendor note, so you are not lending money to the person who now runs your company. It has closed six deals and did not try to change terms late in the last two, according to the sellers we called. And the earn-out, if it pays, would be on top.</p>
<p>Under Buyer A&rsquo;s offer the net cash of [[net1]] would be divided according to your shareholdings:</p>
@t
h| Shareholder | Holding | Net cash, Buyer A
r| Founder | [[sh1]] | [[ps1]]
r| Operations partner | [[sh2]] | [[ps2]]
r| Family trust | [[sh3]] | [[ps3]]
@end
<h2>What speaks against it</h2>
<p>Buyer D would pay more cash on the day, with nothing left to chance. If certainty matters most, D is the better offer. We rank it second because D has not shown us proof of funds and wants to see your customer list before signing anything binding. We advise against that.</p>
<p>Buyer B would suit a shareholder who wants to stay in the business and can wait. If the three of you see this differently, it may be possible to arrange for only one of you to hold shares. We have not asked.</p>
<h2>What we need from you</h2>
<p>Please tell us by October 17 whether we may give Buyer A sixty days of exclusivity. Before we do, we would ask A to raise the cash portion and to spell out how the municipal contracts will be measured. We would keep B warm in the meantime.</p>
""" + F)
D08 = d

# ------------------------------------------------------------------ 09
d = Doc("09", "tidewhelk-dcf-summary", "Tidewhelk Software Inc. - Discounted cash flow summary", neg="minus", times="\u00d7", css="""
body { font: 9.8pt/1.45 'Century Gothic', Futura, Verdana, sans-serif; color: #14213d; }
h1 { font-size: 16pt; margin: 0; } .d { color: #7a7f8c; margin: 2pt 0 12pt; font-size: 9pt; }
h2 { font-size: 11pt; margin: 13pt 0 5pt; padding-left: 7pt; border-left: 4px solid #2a9d8f; }
p { margin: 0 0 7pt; }
table { font-size: 8.7pt; margin: 4pt 0 8pt; } caption { text-align: left; font-size: 8.2pt; color: #7a7f8c; padding-bottom: 3pt; }
th { color: #2a9d8f; border-bottom: 1px solid #2a9d8f; padding: 3pt 4pt; } td { padding: 3pt 4pt; }
tr.t td { border-top: 1px solid #14213d; font-weight: bold; }
.big { display: flex; gap: 12pt; margin: 8pt 0; } .big div { flex: 1; background: #eef7f6; padding: 9pt; } .big b { font-size: 15pt; display: block; }
.foot { font-size: 7.6pt; color: #7a7f8c; border-top: 1px solid #d5d8de; }
""")
d.define("""
rev25 k = 3480000
rev[26,27,28,29,30] k = 4070000 ; 4690000 ; 5300000 ; 5880000 ; 6400000
eb[26,27,28,29,30] k = 690000 ; 920000 ; 1170000 ; 1400000 ; 1590000
cca[26,27,28,29,30] k = 90000 ; 95000 ; 100000 ; 105000 ; 110000
t p0 = 0.29
tax[26,27,28,29,30] -k = t*(eb@-cca@)
inv[26,27,28,29,30] -k = 150000 ; 160000 ; 165000 ; 170000 ; 175000
cf[26,27,28,29,30] k = eb@-tax@-inv@
r p0 = 0.19
y[26,27,28,29,30] f1 = 0.5 ; 1.5 ; 2.5 ; 3.5 ; 4.5
df[26,27,28,29,30] f4 = rnd(1/(1+r)**y@,4)
pv[26,27,28,29,30] k = cf@*df@
spv k = tot(pv{26-30})
g p0 = 0.03
cap p0 = r-g
nx k = cf30*(1+g)
tv k = nx/cap
ptv k = tv*df30
ev k = spv+ptv
tsh p0 = ptv/ev
cagr_ p1 = cagr(rev25,rev30,5)
m26 p1 = eb26/rev26
m30 p1 = eb30/rev30
eb25 k = 540000
xe x1 = ev/eb25
xr x1 = ev/rev25
rl p0 = 0.17
rh p0 = 0.23
pl k = 1684000
tl k = 1973000
evl k = pl+tl
ph k = 2618000
th k = 3305000
evh k = ph+th
wl p0 = 0.25
wb p0 = 0.50
wh p0 = 0.25
wev k = wl*evl+wb*ev+wh*evh
cash k = 410000
eqv k = wev+cash
""")
F = '<div class="foot">Tidewhelk Software Inc. | DCF summary as at December 31, 2025 | Lanyard Reef Corporate Finance, Halifax | {{p}} of {{np}}</div>'
d.page("""
<h1>Tidewhelk Software Inc.</h1><p class="d">Discounted cash flow summary \u2013 valuation date December 31, 2025 \u2013 Canadian dollars</p>
<div class="big"><div><b>[[wev~mm2]]</b>enterprise value, weighted across three scenarios</div><div><b>[[ev~mm2]]</b>enterprise value, base case</div><div><b>[[r]]</b>discount rate, base case</div></div>
<p>Tidewhelk sells appointment and records software to veterinary clinics by annual subscription. It had revenue of [[rev25~mm2]] and EBITDA of [[eb25~mm2]] in 2025 and no debt. Management gave us a five-year forecast in three versions. We discounted each at a rate that suits it and weighted the results.</p>
<h2>Main assumptions, base case</h2>
<p><b>Growth.</b> Revenue rises from [[rev25~mm2]] in 2025 to [[rev30~mm2]] in 2030, which is [[cagr_]] a year on a compound basis. Growth slows each year as the Atlantic market fills up.</p>
<p><b>Margin.</b> EBITDA improves from [[m26]] of revenue in 2026 to [[m30]] in 2030. Most of the gain comes from spreading support staff over more clinics.</p>
<p><b>Tax.</b> We used the combined Nova Scotia general rate of [[t]]. The small business deduction was ignored because a typical buyer would not qualify for it.</p>
<p><b>Timing.</b> Cash arrives through the year rather than at the end of it, so flows are discounted from the middle of each year.</p>
<p><b>After 2030.</b> Cash flow grows at [[g]] a year without end.</p>
<h2>Why three discount rates</h2>
<p>The stretch forecast assumes entry into the United States, which has not been tried. A buyer would want a higher return for taking that risk, so we used [[rh]]. The cautious forecast assumes that Tidewhelk keeps its present clinics and adds few others; we used [[rl]] because those cash flows are close to contracted. The base case sits between the two at [[r]]. The rates differ on purpose.</p>
""" + F)
d.page("""
<h1>Base case</h1><p class="d">Years ending December 31</p>
@t; p=26,27,28,29,30
c| Canadian dollars, in thousands
h| | 2026 | 2027 | 2028 | 2029 | 2030
r| Revenue | *rev
r| EBITDA | *eb
r| Income tax (note 1) | *tax
r| Capital spending and working capital | *inv
t| Free cash flow | *cf
r| Years from valuation date | *y
r| Discount factor at [[r]] | *df
t| Present value | *pv
@end
<p>Note 1. Tax is [[t]] of EBITDA less capital cost allowance. The allowance is [[cca26~dk]], [[cca27~dk]], [[cca28~dk]], [[cca29~dk]] and [[cca30~dk]] thousand in the five years. Discount factors are rounded to four decimals before use.</p>
<h2>Terminal value</h2>
<p>Free cash flow in 2030, grown by one year at [[g]], is [[nx~dk]] thousand. Divided by [[cap]], the discount rate less growth, it gives a terminal value of [[tv~dk]] thousand. We applied the same factor as for the 2030 cash flow, [[df30]], and not a five-year factor, because the later cash flows also arrive in the middle of their years.</p>
@t
c| Enterprise value, base case (in thousands)
h| | C$
r| Present value of 2026 to 2030 cash flows | [[spv]]
r| Present value of terminal value | [[ptv]]
t| Enterprise value | [[ev]]
@end
<p>The terminal value makes up [[tsh]] of the total. The enterprise value equals [[xr]] 2025 revenue and [[xe]] 2025 EBITDA. Columns may not add due to rounding.</p>
""" + F)
d.page("""
<h1>Scenarios and conclusion</h1><p class="d">Present values for the cautious and stretch cases are taken from the full model, which management holds</p>
@t
c| In thousands of Canadian dollars
h| | Cautious | Base | Stretch
r| Discount rate | [[rl]] | [[r]] | [[rh]]
r| Present value of 2026 to 2030 cash flows | [[pl]] | [[spv]] | [[ph]]
r| Present value of terminal value | [[tl]] | [[ptv]] | [[th]]
t| Enterprise value | [[evl]] | [[ev]] | [[evh]]
r| Weight | [[wl]] | [[wb]] | [[wh]]
@end
<p>The stretch case has the highest value even though it is discounted at the highest rate, because its cash flows are much larger.</p>
<h2>Conclusion</h2>
<p>The weighted enterprise value is [[wev~dk]] thousand. Tidewhelk held cash of [[cash~dk]] thousand and had no debt at the valuation date, which gives an equity value of [[eqv~dk]] thousand. We treated all of the cash as surplus. Subscriptions are billed yearly in advance, and one could argue that some of the cash belongs to customers who have not yet been served; a buyer may well raise this.</p>
<h2>What would change the answer</h2>
<p>The value is most sensitive to clinic churn after 2028 and to the discount rate. We have not included a sensitivity table here. It is in the model, along with the monthly subscription data that supports the revenue forecast.</p>
<p>We did not audit the forecast. Actual results will differ from it, and the differences may be material.</p>
""" + F)
D09 = d
DOCS = [D07, D08, D09]
