from core import Doc, rep

# ------------------------------------------------------------------ 13
d = Doc("13", "verchaleur-earnings-review", "Distributions Verchaleur inc. - Earnings review", neg="minus", css="""
body { font: 9.6pt/1.42 'Helvetica Neue', Helvetica, Arial, sans-serif; color: #2b2b2b; }
.k { font-size: 8pt; letter-spacing: 0.14em; text-transform: uppercase; color: #9a7b1f; }
h1 { font-size: 24pt; font-weight: 300; margin: 0 0 10pt; }
h2 { font-size: 13pt; font-weight: 300; margin: 14pt 0 5pt; border-top: 1px solid #d9c98f; padding-top: 8pt; }
p { margin: 0 0 7pt; }
table { font-size: 8.8pt; margin: 4pt 0 8pt; } caption { text-align: right; font-size: 8pt; color: #888; }
th { font-weight: 600; padding: 4pt 5pt; border-bottom: 1px solid #9a7b1f; } td { padding: 3.2pt 5pt; border-bottom: 1px solid #f0ead6; }
tr.t td { font-weight: 600; background: #fbf7ea; }
.card { display: flex; gap: 14pt; border-bottom: 1px solid #eee; padding: 5pt 0; } .card div:first-child { width: 1.6in; font-weight: 600; } .card div:last-child { flex: 1; }
.foot { font-size: 7.8pt; color: #999; }
""")
d.define("""
s[24,25] k = 22847300 ; 24613800
gp[24,25] k = 5141600 ; 5316200
ox[24,25] -k = 3702400 ; 3745900
eb[24,25] k = gp@-ox@
rb[24,25] k = 86400 ; -86400
fx[24,25] k = -41700 ; -112600
sp_[24,25] k = -58000 ; -60500
cl25 k = 94800
rt[24,25] k = 72000 ; 72000
ne24 k = eb24+rb24+fx24+sp_24+rt24
ne25 k = eb25+rb25+fx25+sp_25+cl25+rt25
gs p1 = s25/s24-1
ge p1 = eb25/eb24-1
gn p1 = ne25/ne24-1
gm[24,25] p1 = gp@/s@
nm[24,25] p1 = ne@/s@
qs[1,2,3,4] k = 5612400 ; 6988700 ; 5704300 ; 6308400
e[1,2,3,4] k = 318200 ; 541900 ; 262600 ; 354900
qm[1,2,3,4] p1 = e@/qs@
cs[1,2,3] k = 11248600 ; 7935100 ; 5430100
cg[1,2,3] k = 2474700 ; 1976000 ; 865500
cm[1,2,3] p1 = cg@/cs@
bk k = 1240000
ls k = 318500
dv k = 200000
it k = 88700
ca -k = 462300
nd k = bk+ls+dv+it-ca
c1 p0 = 0.19
c2 p0 = 0.12
c3 p0 = 0.05
rm d = 21000
rmk d = 15000
rdy d = (rm-rmk)*12
""")
d.page("""
<div class="k">Earnings review &middot; Fiscal 2025 &middot; Confidential</div>
<h1>Distributions Verchaleur inc.</h1>
<p>Verchaleur imports and distributes cheese, charcuterie, dry goods and beverages to specialty grocers and restaurants from a refrigerated warehouse in Laval, Quebec. Its fiscal year ends on August 31. You asked us whether the earnings shown to you by the owner are a sound basis for pricing. In our view they need correcting, and once corrected they tell a different story.</p>
<h2>The short version</h2>
<p>The company&rsquo;s own statements show EBITDA going up by [[ge]] in fiscal 2025. After our corrections, EBITDA slipped by [[gn~-p1]]. We saw no sign of dishonesty. A supplier rebate was booked in the wrong year, which made 2024 look worse and 2025 look better, and a weaker euro produced exchange gains that will not come back every year.</p>
@t; p=24,25
c| Canadian dollars, in thousands
h| Years ended August 31 | 2024 | 2025
r| Sales | *s
r| Gross profit | *gp
r| Gross margin | *gm
r| Operating expenses before depreciation | *ox
t| EBITDA according to the company | *eb
r| Supplier rebate moved to the year it was earned | *rb
r| Exchange gains on euro purchases | *fx
r| Pay for the owner&rsquo;s spouse, who works without salary | *sp_
r| Spoiled stock, cooler failure, net of insurance | \u2013 | [[cl25]]
r| Warehouse rent above market | *rt
t| Corrected EBITDA | *ne
r| Corrected EBITDA as % of sales | *nm
@end
<p>Sales did grow, by [[gs]]. Most of that came from price increases passed on from European producers, and so gross margin narrowed.</p>
<div class="foot">Numbers come from ledgers kept to the dollar and are rounded one by one, so a column may be out by one in the last digit. Page {{p}} of {{np}}</div>
""")
d.page("""
<div class="k">What we corrected</div>
<h2 style="border:0;padding-top:0">Five items</h2>
<div class="card"><div>Supplier rebate</div><div>A French cheese cooperative pays a volume rebate each autumn for the year just finished. Verchaleur normally records it at the year end but overlooked it in August 2024, so the fiscal 2024 rebate was entered in October 2024, inside fiscal 2025. We moved it back. The same amount leaves one year and enters the other, so the two years together are unchanged.</div></div>
<div class="card"><div>Exchange gains</div><div>Verchaleur pays for its imports in euros and books the gain or loss when the invoice is settled. We took out the gains of both years. We did not try to estimate what a normal year would bring, because the average over a long period should be close to nil.</div></div>
<div class="card"><div>Unpaid work</div><div>The owner&rsquo;s spouse runs accounts payable four days a week for no pay. A buyer would have to hire someone. This correction reduces earnings.</div></div>
<div class="card"><div>Cooler failure</div><div>One cooler broke down over a weekend in July 2025. The amount shown is what was left after the insurer paid. The compressor has been replaced.</div></div>
<div class="card"><div>Rent</div><div>The warehouse is owned by the owner&rsquo;s holding company, which charges [[rm]] a month. Two brokers put a fair rent at about [[rmk]]. The excess is [[rdy]] a year. The adjustment holds only if the lease is rewritten at the lower rent before closing.</div></div>
<h2>Where the profit is made</h2>
@t
c| Fiscal 2025, Canadian dollars, in thousands
h| Category | Sales | Gross profit | Margin
r| Cheese and charcuterie | [[cs1]] | [[cg1]] | [[cm1]]
r| Dry goods | [[cs2]] | [[cg2]] | [[cm2]]
r| Beverages | [[cs3]] | [[cg3]] | [[cm3]]
t| Company | [[s25]] | [[gp25]] | [[gm25]]
@end
<p>Dry goods sell less than cheese but earn the best margin. Beverages earn the thinnest and take up a good part of the delivery fleet&rsquo;s weight allowance.</p>
<div class="foot">Page {{p}} of {{np}}</div>
""")
d.page("""
<div class="k">Pattern over the year, buyers, debt</div>
<h2 style="border:0;padding-top:0">Quarter by quarter</h2>
@t; p=1,2,3,4
c| Fiscal 2025, Canadian dollars, in thousands. Fiscal quarters: Q1 is September to November 2024
h| | Q1 | Q2 | Q3 | Q4 | Year
r| Sales | *qs | [[s25]]
r| Corrected EBITDA | *e | [[ne25]]
r| Margin | *qm | [[nm25]]
@end
<p>The second quarter, December to February, carries the holiday trade. It brought in over a third of the year&rsquo;s corrected EBITDA. Readers used to calendar quarters should take care: our Q2 straddles two calendar years.</p>
<h2>Customers</h2>
<p>A grocery banner with 31 stores bought [[c1]] of fiscal 2025 sales, and a restaurant buying group [[c2]]. After those two, no one reaches [[c3]]. The grocery banner reviews its suppliers every second spring and will do so again in 2027.</p>
<h2>Items to treat as debt</h2>
<p>If the price is agreed on a cash-free, debt-free basis, we would count the following at August 31, 2025.</p>
@t
c| Canadian dollars, in thousands
h| | Amount
r| Bank operating line | [[bk]]
r| Truck leases | [[ls]]
r| Dividend declared but not paid | [[dv]]
r| Income taxes owing | [[it]]
r| Cash | [[ca]]
t| Net debt | [[nd]]
@end
<h2>Our advice</h2>
<p>Price the business on corrected EBITDA for fiscal 2025, not on the company&rsquo;s figure. The gap between the two is not large, but the direction of travel matters: profit is flat to slightly down while sales are up. Ask the owner for a price list by product for the last eight quarters, so that you can see how much of the increase in producers&rsquo; prices was passed on.</p>
<p>We worked from the company&rsquo;s ledgers and spoke with its bookkeeper and its bank. This was not an audit.</p>
<p><i>Saint-Amour Lisgar, conseillers financiers, Montr\u00e9al, November 2025</i></p>
<div class="foot">Page {{p}} of {{np}}</div>
""")
D13 = d

# ------------------------------------------------------------------ 14
d = Doc("14", "project-halyard-teaser", "Project Halyard", css="""
body { font: 11pt/1.5 Baskerville, 'Libre Baskerville', Garamond, 'Times New Roman', serif; color: #111; }
h1 { font-size: 30pt; font-weight: normal; margin: 6pt 0 0; } .sub { font-style: italic; font-size: 12.5pt; margin: 0 0 14pt; }
p { margin: 0 0 9pt; }
table { font-size: 10pt; margin: 6pt 0 10pt; } td, th { padding: 3pt 6pt; font-weight: normal; } th { border-bottom: 0.5px solid #111; font-style: italic; }
tr.t td { border-top: 0.5px solid #111; }
.pair { display: flex; gap: 34pt; } .pair > div { flex: 1; }
.foot { font-size: 8.4pt; border-top: 0.5px solid #111; }
""")
d.define("""
sl i = 214
oc p0 = 0.93
occ i = rnd(sl*oc,0)
moor d = 1104000
fixr d = 1327000
stor d = 612000
fuel d = 377000
rv d = moor+fixr+stor+fuel
m1 p0 = moor/rv
m2 p0 = fixr/rv
m3 p0 = stor/rv
m4 p0 = fuel/rv
mt p0 = m1+m2+m3+m4
per d = moor/occ
eb d = 998000
mar p1 = eb/rv
rv24 d = 3186000
gro p1 = rv/rv24-1
acre f1 = 6.2
land d = 2750000
plo mm1 = 5400000
phi mm1 = 6200000
xlo x1 = plo/eb
xhi x1 = phi/eb
wait_ i = 60
""")
d.page("""
<h1>Project Halyard</h1>
<p class="sub">A working boatyard and marina on the south shore of Nova Scotia</p>
<p>The yard has hauled, repaired and stored boats on the same sheltered cove since 1961. The present owners bought it in 2004 and rebuilt the docks in 2018. They wish to retire and offer the business together with its land, [[acre]] acres with deep-water frontage.</p>
<p>In the year ended October 31, 2025, revenue was [[rv]], an increase of [[gro]] on the [[rv24]] of the year before. EBITDA was [[eb]], or [[mar]] of revenue. The owners are paid market salaries, so no adjustment has been made to that figure.</p>
<div class="pair"><div>
@t
h| Revenue, year to October 31, 2025 | $ | Share
r| Repair and refit | [[fixr~n]] | [[m2]]
r| Summer moorage | [[moor~n]] | [[m1]]
r| Winter storage | [[stor~n]] | [[m3]]
r| Fuel and chandlery | [[fuel~n]] | [[m4]]
t| Total | [[rv~n]] | [[mt]]
@end
</div><div>
<p style="margin-top:6pt">Of [[sl]] slips, [[oc]] were rented last season, or [[occ]] slips. Moorage came to [[per]] for each rented slip. A list of [[wait_]] names is waiting for the larger berths. Fuel is sold at cost plus a few cents and is best seen as a service to the other three lines.</p>
</div></div>
<p>The staff of nineteen includes six licensed technicians and a shipwright. The travel lift, bought in 2022, handles vessels up to fifty tonnes; the nearest comparable lift is two hours away by road.</p>
<p>The owners expect offers between [[plo]] and [[phi]] for the shares, free of debt. That is [[xlo]] to [[xhi]] EBITDA. The land was appraised separately at [[land]] in June 2025. It is included in the range and should not be added to it.</p>
<p>A buyer with a sales organization could add boat brokerage, which the owners have never offered. There is also room, and a permit in hand, for a second storage building.</p>
<p>Letters of interest are invited by April 17, 2026. Please do not approach the yard or its staff. The name of the business will be given to parties who sign an undertaking of confidence.</p>
<p>Gannet Ledge Capital, Halifax</p>
<div class="foot">Canadian dollars. Drawn from accountant-prepared statements that were not audited. Shares are rounded to whole percentages. The information here may change without notice, and nothing in it binds the owners.</div>
""")
D14 = d

# ------------------------------------------------------------------ 15
d = Doc("15", "larkmoor-dcf-per-share", "Larkmoor Device Components, Inc. - DCF summary", css="""
body { font: 9.7pt/1.42 'Segoe UI', Tahoma, Geneva, sans-serif; color: #20262e; }
h1 { font-size: 15pt; margin: 0 0 3pt; font-weight: 600; } .ln { height: 5px; background: linear-gradient(90deg, #5b2a86 35%, #d8c7e8 35%); margin-bottom: 10pt; }
h2 { font-size: 10.6pt; margin: 12pt 0 4pt; color: #5b2a86; }
p { margin: 0 0 6.5pt; }
table { font-size: 8.8pt; margin: 4pt 0 8pt; } caption { text-align: left; font-weight: 600; font-size: 8.6pt; padding: 2pt 0; }
th { background: #5b2a86; color: #fff; font-weight: 400; padding: 3.5pt 5pt; } td { padding: 3pt 5pt; border-bottom: 1px solid #e6def0; }
tr.t td { font-weight: 600; background: #f5f0fa; }
table.sm { width: 68%; }
.foot { font-size: 7.8pt; color: #7b7f86; display: flex; justify-content: space-between; }
""")
d.define("""
eb[1-5] k = 2410000 ; 2590000 ; 2780000 ; 2950000 ; 3090000
tx[1-5] -k = 452000 ; 489000 ; 527000 ; 561000 ; 590000
cx[1-5] -k = 380000 ; 360000 ; 350000 ; 350000 ; 360000
wc[1-5] -k = 140000 ; 110000 ; 105000 ; 90000 ; 80000
cf[1-5] k = eb@-tx@-cx@-wc@
rf p1 = 0.043
beta f2 = 1.15
erp p1 = 0.055
sz p1 = 0.035
sp0 p1 = 0.02
ke p1 = rf+beta*erp+sz+sp0
kd p1 = 0.08
tr p0 = 0.25
kn p1 = kd*(1-tr)
wd p0 = 0.25
wm p1 = (1-wd)*ke+wd*kn
r p1 = 0.135
yr[1-5] f1 = 0.5 ; 1.5 ; 2.5 ; 3.5 ; 4.5
df[1-5] f3 = (1+r)**(-yr@)
pv[1-5] k = cf@*df@
spv k = tot(pv{1-5})
xm x1 = 6.5
tv k = xm*eb5
n5 f1 = 5.0
dft f3 = (1+r)**(-n5)
ptv k = tv*dft
ev k = spv+ptv
ig p1 = (tv*r-cf5)/(tv+cf5)
loan k = 3260000
cash k = 345000
eqv k = ev-loan+cash
sh n = 1250000
op n = 90000
xp d2 = 4
opc k = op*xp
fd n = sh+op
ps d2 = (eqv+opc)/fd
eb0 k = 2260000
x0 x1 = ev/eb0
rl p1 = 0.125
rh p1 = 0.145
xl x1 = 6.0
xh x1 = 7.0
""")
grid = ""
for ri, rr in enumerate(("rl", "r", "rh")):
    for xi, xx in enumerate(("xl", "xm", "xh")):
        if rr == "r" and xx == "xm":
            continue
        grid += "s%s%s k = cf1*(1+%s)**(-yr1)+cf2*(1+%s)**(-yr2)+cf3*(1+%s)**(-yr3)+cf4*(1+%s)**(-yr4)+cf5*(1+%s)**(-yr5)+%s*eb5*(1+%s)**(-n5)\n" % (ri, xi, rr, rr, rr, rr, rr, xx, rr)
d.define(grid)
F = '<div class="foot"><span>Birchbark Lane Valuation Advisors, Duluth</span><span>{{p}}/{{np}}</span></div>'
d.page("""
<h1>Larkmoor Device Components, Inc.</h1><div class="ln"></div>
<p>Discounted cash flow summary for the board, as of December 31, 2025. The board will use it in setting the price at which shares are bought back from departing employees. Our estimate is <b>[[ps]] per share</b> on a controlling basis, before any discount for lack of marketability.</p>
<p>Larkmoor molds and assembles plastic parts for catheter and infusion pump makers at a plant near Rochester, Minnesota. EBITDA was [[eb0~mm2]] in 2025.</p>
<h2>Projected cash flow</h2>
@t; p=1-5
c| Table 1. $ in thousands, calendar years
h| Year | EBITDA | Cash taxes | Capital expenditures | Increase in working capital | Free cash flow
r| 2026 | [[eb1]] | [[tx1]] | [[cx1]] | [[wc1]] | [[cf1]]
r| 2027 | [[eb2]] | [[tx2]] | [[cx2]] | [[wc2]] | [[cf2]]
r| 2028 | [[eb3]] | [[tx3]] | [[cx3]] | [[wc3]] | [[cf3]]
r| 2029 | [[eb4]] | [[tx4]] | [[cx4]] | [[wc4]] | [[cf4]]
r| 2030 | [[eb5]] | [[tx5]] | [[cx5]] | [[wc5]] | [[cf5]]
@end
<p>The projections were adopted by the board in November. Two programs now in customer validation account for most of the increase in 2027 and 2028. Taxes come from the company&rsquo;s tax model, which allows for depreciation and the research credit, and cannot be derived from this table.</p>
<h2>Discount rate</h2>
<p>Cost of equity: a risk-free rate of [[rf]], plus a beta of [[beta]] times an equity risk premium of [[erp]], plus [[sz]] for size and [[sp0]] for dependence on a few device makers. That comes to [[ke]]. Cost of debt: [[kd]] before tax and [[kn]] after tax at [[tr]]. With debt at [[wd]] of capital, the weighted average is [[wm]]. We rounded to the nearest half point and used [[r]].</p>
""" + F)
d.page("""
<h1>Value of the business</h1><div class="ln"></div>
@t sm
c| Table 2. $ in thousands
h| Year | Years discounted | Factor at [[r]] | Present value
""" + rep("r| ^1 | [[yr@]] | [[df@]] | [[pv@]]", ["2026", "2027", "2028", "2029", "2030"]) + """
t| Sum of the five years | | | [[spv]]
r| Exit value of [[tv]] | [[n5]] | [[dft]] | [[ptv]]
t| Enterprise value | | | [[ev]]
@end
<p>Table 2 applies the factors to the free cash flows in Table 1. It was calculated with unrounded factors. Multiplying by the factors as printed gives slightly different answers.</p>
<p>The exit value is [[xm]] projected 2030 EBITDA. It is discounted for [[n5]] years and the 2030 cash flow for only [[yr5]]. This is intended. The cash flow is received over the course of 2030, but a sale at the end of the projection would bring in its price on the last day of that year.</p>
<p>As a check, an exit value of [[tv~dk]] thousand is what one would get by letting the 2030 cash flow grow at [[ig]] a year forever, with cash flows at year end and the same [[r]] rate. We consider that reasonable for a supplier to a growing industry. The enterprise value is [[x0]] 2025 EBITDA. That is higher than the exit multiple because near-term growth is faster than what comes after 2030.</p>
<h2>Sensitivity</h2>
@t sm
c| Table 3. Enterprise value, $ in thousands
h| Discount rate | Exit at [[xl]] | Exit at [[xm]] | Exit at [[xh]]
r| [[rl]] | [[s00]] | [[s01]] | [[s02]]
r| [[r]] | [[s10]] | [[ev]] | [[s12]]
r| [[rh]] | [[s20]] | [[s21]] | [[s22]]
@end
""" + F)
d.page("""
<h1>Value per share</h1><div class="ln"></div>
@t sm
c| Table 4. $ in thousands, except per share
h| | Amount
r| Enterprise value | [[ev]]
r| Bank loan and equipment notes | [[loan~-k]]
r| Cash | [[cash]]
t| Equity value | [[eqv]]
r| Cash from exercise of options | [[opc]]
@end
<p>Larkmoor has [[sh]] shares outstanding and [[op]] vested options with an exercise price of [[xp]]. Since the value per share is well above that price, we assumed all options are exercised. The [[opc~dk]] thousand they would pay in is added to equity value, and the shares they would receive bring the count to [[fd]]. Dividing gives [[ps]].</p>
<p>A quicker calculation that divides equity value by the shares now outstanding would give a higher figure. It would overstate what each holder owns.</p>
<h2>Limits of this summary</h2>
<p>This paper condenses a longer report dated February 20, 2026 and should be read with it. We did not test the projections against the order book. If either of the two validation programs fails, the board should ask us to run the model again before using the share price.</p>
<p>The discount for lack of marketability that applies to employee shares is set by the shareholders&rsquo; agreement and is not our subject here.</p>
""" + F)
D15 = d
DOCS = [D13, D14, D15]
