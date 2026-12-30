from core import Doc, rep

# ------------------------------------------------------------------ 04
d = Doc("04", "nettwyn-quality-of-earnings", "Nettwyn Managed Systems, LLC - Quality of Earnings Summary", css="""
body { font: 9.4pt/1.38 Calibri, Candara, Arial, sans-serif; color: #1a1a1a; }
.top { display: flex; justify-content: space-between; border-bottom: 3px solid #234f8a; padding-bottom: 4pt; margin-bottom: 10pt; font-size: 8.4pt; color: #234f8a; }
h1 { font-size: 17pt; margin: 0 0 2pt; color: #234f8a; }
h2 { font-size: 11.5pt; margin: 12pt 0 4pt; color: #234f8a; }
p { margin: 0 0 6pt; }
table { font-size: 8.8pt; margin: 3pt 0 6pt; }
th { background: #234f8a; color: #fff; padding: 3pt 5pt; font-weight: normal; }
td { padding: 2.2pt 5pt; }
tr:nth-child(even) td { background: #f3f6fb; }
tr.t td { border-top: 1px solid #234f8a; border-bottom: 1px solid #234f8a; font-weight: bold; background: #e4ebf6 !important; }
tr.s td { font-weight: bold; color: #234f8a; background: #fff !important; }
ol { margin: 0 0 6pt 16pt; padding: 0; } li { margin-bottom: 3pt; }
.foot { font-size: 7.8pt; color: #666; }
""")
d.define("""
rev[23,24,25] n = 8214600 ; 9087300 ; 9642800
ni[23,24,25] n = 742300 ; 861500 ; 918200
int[23,24,25] n = 61400 ; 57900 ; 49300
tax[23,24,25] n = 24600 ; 27300 ; 28900
dep[23,24,25] n = 213700 ; 228400 ; 236100
eb[23,24,25] n = ni@+int@+tax@+dep@
own[23,24,25] n = 148000 ; 152000 ; 156000
mov24 n = 87600
mov25 n = 12400
voi23 n = 43200
voi24 n = 18900
ma23 n = eb23+own23+voi23
ma24 n = eb24+own24+mov24+voi24
ma25 n = eb25+own25+mov25
cut[23,24,25] n = -31500 ; -22700 ; -64300
lab[23,24,25] n = -38000 ; -46500 ; -71200
cre24 n = -9800
cre25 n = -27600
da23 n = ma23+cut23+lab23
da24 n = ma24+cut24+lab24+cre24
da25 n = ma25+cut25+lab25+cre25
mg[23,24,25] p1 = da@/rev@
dd d = ma25-da25
ddp p1 = dd/ma25
ms n = 5978500
pj n = 2121400
hw n = rev25-ms-pj
gms n = 3407700
gpj n = 763700
ghw n = 185100
gt n = gms+gpj+ghw
pms p1 = gms/ms
ppj p1 = gpj/pj
phw p1 = ghw/hw
pt p1 = gt/rev25
sms p1 = ms/rev25
mrr d = 507200
arr d = mrr*12
nc i = 186
apc d = mrr/nc
tc1 p1 = 0.084
tc10 p1 = 0.371
bk n = 10061400
loan n = 150000
stx n = 412900
van n = 23500
dar n = 184200
imp n = bk-loan-stx-van+dar
unx n = imp-rev25
unp p1 = unx/rev25
""")
H = '<div class="top"><span>Thornbeck Advisory Group LLP</span><span>Project Relay \u2013 Quality of earnings summary</span></div>'
F = '<div class="foot">Draft for discussion with the client only. TTM25 = twelve months ended September 30, 2025. US dollars. &nbsp; {{p}}/{{np}}</div>'
d.page(H + """
<h1>Nettwyn Managed Systems, LLC</h1>
<p>Summary of quality of earnings findings, November 2025</p>
<h2>Key findings</h2>
<ol>
<li>Diligence-adjusted EBITDA for TTM25 is <b>[[da25~d]]</b>, which is [[dd]] or [[ddp]] below the figure management presented ([[ma25~d]]).</li>
<li>The reduction comes from three items: revenue recognized before the work was done, help-desk wages that were capitalized, and customer credits issued after the period closed. Capitalized wages are the largest.</li>
<li>Reported revenue agrees with bank receipts to within [[unp]] after ordinary reconciling items.</li>
<li>Managed services, billed monthly under contract, are [[sms]] of revenue and earn a gross margin of [[pms]].</li>
<li>Diligence-adjusted EBITDA happens to land close to reported EBITDA of [[eb25~d]]. This is a coincidence: the add-backs and the deductions are unrelated and roughly cancel.</li>
</ol>
<h2>Scope</h2>
<p>Nettwyn provides outsourced IT support, cybersecurity monitoring and hardware resale to small and mid-sized employers in central Texas. We read the monthly trial balances, bank statements, payroll registers and the twenty largest contracts, and interviewed the controller. We did not audit or review the financial statements. The fiscal year ends on December 31; FY23 and FY24 are therefore calendar years, while TTM25 overlaps the last quarter of FY24. TTM25 should not be added to FY24.</p>
<h2>Trend</h2>
@t; p=23,24,25
h| $ | FY23 | FY24 | TTM25
r| Revenue | *rev
r| Diligence-adjusted EBITDA | *da
r| Margin | *mg
@end
<p>Margin is measured on reported revenue. Revenue has risen in each period. Adjusted EBITDA has not: TTM25 is below FY24 even though reported EBITDA is higher, because add-backs were larger in FY24 (chiefly the office move) and the deductions we propose are larger in TTM25.</p>
""" + F)
d.page(H + """
<h2>From net income to diligence-adjusted EBITDA</h2>
@t; p=23,24,25
h| $ | FY23 | FY24 | TTM25
r| Net income | *ni
r| Interest | *int
r| Texas franchise tax | *tax
r| Depreciation and amortization | *dep
t| Reported EBITDA | *eb
s| Adjustments proposed by management
r| M1. Member compensation above market | *own
r| M2. Office relocation | \u2013 | [[mov24]] | [[mov25]]
r| M3. Losses of discontinued phone line | [[voi23]] | [[voi24]] | \u2013
t| Management-adjusted EBITDA | *ma
s| Adjustments proposed by us
r| D1. Prepaid support blocks recognized early | *cut
r| D2. Help-desk wages capitalized as software | *lab
r| D3. Customer credits issued after period end | \u2013 | [[cre24]] | [[cre25]]
t| Diligence-adjusted EBITDA | *da
@end
<p><b>M1.</b> Two members draw salaries as chief executive and head of sales. Management compared them with survey data for firms of similar size. We tested the survey and accept the adjustment.</p>
<p><b>M2.</b> Nettwyn moved offices in May 2024 and booked most of the cost by August. A few cabling and disposal invoices were disputed and only booked in February 2025, which is why a small amount falls in TTM25.</p>
<p><b>M3.</b> The hosted phone line was closed in June 2024.</p>
<p><b>D1.</b> Customers buy blocks of support hours in advance. Nettwyn records the whole amount as revenue on the invoice date. We moved the unused hours to the periods in which they were used. The effect grew in TTM25 because more blocks were sold late in the period.</p>
<p><b>D2.</b> Part of the help desk&rsquo;s payroll was capitalized as development of an internal ticketing tool. The time records do not support this.</p>
<p><b>D3.</b> Credits for missed service levels relate to work invoiced in the period and belong there.</p>
""" + F)
d.page(H + """
<h2>Revenue and margin by stream, TTM25</h2>
@t
h| $ | Revenue | Gross profit | Gross margin
r| Managed services | [[ms]] | [[gms]] | [[pms]]
r| Projects | [[pj]] | [[gpj]] | [[ppj]]
r| Hardware and licenses resold | [[hw]] | [[ghw]] | [[phw]]
t| Total | [[rev25]] | [[gt]] | [[pt]]
@end
<p>Contracted monthly recurring revenue stood at [[mrr]] in September 2025, or [[arr]] on an annual basis, across [[nc]] contracts. The average contract is worth [[apc]] a month. Annualized recurring revenue is a little higher than managed services revenue for TTM25 because contracts were added during the period; the two are measured differently and need not agree.</p>
<h2>Customer concentration</h2>
<p>The largest customer, a hospital district, was [[tc1]] of TTM25 revenue. The ten largest together were [[tc10]]. Contracts with eight of the ten can be ended by the customer on ninety days&rsquo; notice.</p>
<h2>Proof of cash, TTM25</h2>
@t
h| | $
r| Deposits per bank statements | [[bk]]
r| Less: loan from a member | [[loan~-n]]
r| Less: sales tax collected for the state | [[stx~-n]]
r| Less: sale of service vans | [[van~-n]]
r| Add: increase in accounts receivable | [[dar]]
t| Revenue implied by cash receipts | [[imp]]
r| Revenue per general ledger | [[rev25]]
t| Unexplained difference | [[unx]]
@end
<p>The difference is [[unp]] of revenue and is not a concern. The revenue above is as recorded in the ledger, before adjustment D1.</p>
<h2>Matters for the purchase agreement</h2>
<ol>
<li>Treat unused prepaid support hours as a debt-like item. The buyer will have to deliver them.</li>
<li>Obtain a specific indemnity for sales tax on hardware shipped outside Texas, where Nettwyn is not registered.</li>
<li>Define EBITDA for any earn-out on the diligence-adjusted basis used here.</li>
</ol>
""" + F)
D04 = d

# ------------------------------------------------------------------ 05
d = Doc("05", "tolmie-row-letter-of-intent", "Letter of Intent - Tolmie Row Signworks Ltd.", css="""
body { font: 11.2pt/1.55 'Times New Roman', Times, serif; color: #000; }
p { margin: 0 0 10pt; }
.lh { text-align: center; margin-bottom: 20pt; letter-spacing: 0.08em; } .lh b { font-size: 15pt; }
.foot { text-align: center; font-size: 9.5pt; }
.sig { display: flex; gap: 40pt; margin-top: 20pt; } .sig div { flex: 1; border-top: 1px solid #000; padding-top: 4pt; font-size: 10pt; }
""")
d.define("""
rep_ d = 1106400
sal d = 132600
con d = 45000
adj d = rep_+sal+con
mult f2 = 4.25
price d = adj*mult
vp p0 = 0.15
hp p0 = 0.05
vtb d = price*vp
hb d = price*hp
cash d = price-vtb-hb
cp p0 = cash/price
dep d = 100000
bal d = cash-dep
bank d = 2600000
eqy d = cash-bank
ir p1 = 0.06
npay i = 4
inst d = vtb/npay
int1 d = vtb*ir
bal2 d = vtb-inst
int2 d = bal2*ir
wct d = 640000
band d = 25000
wcx d = 672000
up d = wcx-wct
pct p0 = 0.40
cap d = 200000
eocap d = 400000
need d = adj+cap/pct
maxp d = price+eocap
maxm f2 = maxp/adj
rentm d = 14200
renty d = rentm*12
sf i = 14000
psf d2 = renty/sf
exc i = 75
""")
d.page("""
<div class="lh"><b>BENCH &amp; ALDER HOLDINGS LTD.</b><br>Nanaimo, British Columbia</div>
<p>September 18, 2025</p>
<p>PRIVATE AND CONFIDENTIAL</p>
<p>The Shareholders<br>Tolmie Row Signworks Ltd.<br>Victoria, British Columbia</p>
<p>Dear Sirs and Mesdames:</p>
<p>Thank you for the time you have given us over the summer. This letter sets out the terms on which Bench &amp; Alder Holdings Ltd. would buy all of the shares of Tolmie Row Signworks Ltd. Apart from the paragraphs on exclusivity, confidentiality and costs, it is not binding on either side. All sums are in Canadian dollars.</p>
<p><b>1. How we reached the price.</b> Your financial statements for the year ended June 30, 2025 show earnings before interest, taxes, depreciation and amortization of [[rep_]]. You told us that the founders&rsquo; pay exceeds what a hired manager would earn by [[sal]], and that a consulting contract, on which the company spent [[con]] in the year, has ended and will not be renewed. We accept both points. Adding them back gives adjusted earnings of [[adj]]. We propose to pay [[mult]] times that figure, which is [[price]]. The price assumes the company is delivered free of cash and debt and with a normal level of working capital.</p>
<p><b>2. How the price would be paid.</b> We would pay [[cash]], or [[cp]] of the price, in cash at closing. That sum includes a deposit of [[dep]], payable to your solicitors in trust when the definitive agreement is signed, so that [[bal]] would remain to be paid on the closing date. A further [[vp]] of the price, [[vtb]], would be left outstanding as a vendor take-back loan. The remaining [[hp]], being [[hb]], would be held in escrow for twelve months against claims under your representations and warranties.</p>
""" + '<div class="foot">- {{p}} -</div>')
d.page("""
<p><b>3. Vendor loan.</b> The loan would carry interest at [[ir]] a year and be repaid in [[npay]] equal annual instalments of principal of [[inst]], the first falling due on the first anniversary of closing. Interest would be paid yearly on the balance outstanding during the year. The first interest payment would therefore be [[int1]]. After the first instalment the balance would stand at [[bal2]], and the second interest payment would be [[int2]]. The loan would rank behind our bank and could be repaid early without penalty.</p>
<p><b>4. Our financing.</b> Our bank has indicated in writing that it would lend [[bank]] toward the cash payable at closing. The other [[eqy]] would come from our own resources and is available now. The offer is not conditional on any other financing. Sums in this letter are rounded to the nearest dollar.</p>
<p><b>5. Working capital.</b> We have assumed working capital of [[wct]], which you tell us is the average for the past year. If working capital at closing is within [[band]] of that target, above or below, the price does not change. If it falls outside that range, the price moves dollar for dollar by the whole difference from the target, not only by the excess over the range. By way of example, working capital of [[wcx]] at closing would raise the price by [[up]].</p>
<p><b>6. Additional payment.</b> We recognize that the contract with the transit authority, if you win it, would lift earnings above the level on which our price is based. For each of the two years after closing we would pay you [[pct]] of the amount by which EBITDA exceeds [[adj]], up to [[cap]] a year and [[eocap]] in all. To earn the full amount for a year, EBITDA in that year would have to reach [[need]]. If both annual maximums were earned, the total consideration would be [[maxp]], or [[maxm]] times the adjusted earnings in paragraph 1. We mention that figure for completeness. It is not our price, and the additional payment may turn out to be nil.</p>
<p><b>7. Premises.</b> We understand that the shop belongs to one of you personally. We would sign a new five-year lease at closing at a rent of [[rentm]] a month, or [[renty]] a year, plus property taxes and utilities. On [[sf]] square feet that comes to [[psf]] a square foot, which we believe is a fair market rent. No adjustment for rent has been made in paragraph 1 because the present rent is the same.</p>
""" + '<div class="foot">- {{p}} -</div>')
d.page("""
<p><b>8. The founders.</b> We would ask both founders to remain full time for six months and to be available two days a week for a further six. They would be paid a market salary while full time. Each would agree not to compete on Vancouver Island for three years.</p>
<p><b>9. Our review.</b> We would like to begin with the customer contracts, the installation safety records, and the ageing of receivables. We expect our review to take about eight weeks. We will not speak to staff, customers or suppliers without your consent.</p>
<p><b>10. Exclusivity.</b> For [[exc]] days after you sign this letter you would not solicit or negotiate any other offer for the company or its assets. This paragraph is binding.</p>
<p><b>11. Confidentiality and costs.</b> Neither of us will disclose the existence or terms of this letter except to our advisers and lenders. Each side bears its own costs. This paragraph is binding.</p>
<p><b>12. Closing.</b> We are aiming for a closing on December 15, 2025. The definitive agreement would contain the representations, warranties and indemnities usual in a purchase of this size, and your liability under them, other than for title, tax and fraud, would be limited to the amount held in escrow under paragraph 2.</p>
<p>If these terms are acceptable, please sign and return a copy of this letter by September 30, 2025, after which it will lapse. We admire what you have built and would be glad to carry it on.</p>
<p>Yours truly,</p>
<div class="sig"><div>Bench &amp; Alder Holdings Ltd.<br>Per: Authorized signatory</div><div>Accepted for the shareholders of Tolmie Row Signworks Ltd.<br>Date:</div></div>
""" + '<div class="foot">- {{p}} -</div>')
D05 = d

# ------------------------------------------------------------------ 06
d = Doc("06", "marrowby-sources-and-uses", "Marrowby Car Wash Group - Sources and Uses", neg="minus", css="""
body { font: 9.8pt/1.4 'Gill Sans', 'Gill Sans MT', Optima, Arial, sans-serif; color: #202020; }
h1 { font-size: 18pt; margin: 0; } .sub { color: #a4431c; margin: 0 0 10pt; border-bottom: 1px solid #a4431c; padding-bottom: 6pt; }
h2 { font-size: 11pt; margin: 12pt 0 4pt; color: #a4431c; }
.two { display: flex; gap: 20pt; } .two > div { flex: 1; }
table { font-size: 9.2pt; margin: 2pt 0 6pt; } caption { text-align: left; font-size: 8.4pt; color: #666; padding-bottom: 2pt; }
th { border-bottom: 1.5px solid #202020; padding: 3pt 3pt; } td { padding: 2.6pt 3pt; }
tr.t td { border-top: 1px solid #202020; border-bottom: 3px double #202020; font-weight: bold; }
p { margin: 0 0 6pt; } .foot { font-size: 8pt; color: #777; }
""")
d.define("""
cars[1-4] n = 118400 ; 104900 ; 87300 ; 71600
eb[1-4] k = 742000 ; 651000 ; 483000 ; 344000
carst n = tot(cars{1-4})
ebt k = tot(eb{1-4})
epc[1-4] d2 = eb@/cars@
epct d2 = ebt/carst
mult x1 = 6.4
price k = ebt*mult
senx x1 = 3.5
sen k = ebt*senx
snp p0 = 0.10
sn k = price*snp
roll k = 1500000
cost k = 486000
feep p1 = 0.015
fee k = sen*feep
work k = 350000
tun k = 900000
uses k = price+cost+fee+work+tun
spon k = uses-sen-sn-roll
srcs k = sen+sn+roll+spon
u1 p1 = price/uses
u2 p1 = cost/uses
u3 p1 = fee/uses
u4 p1 = work/uses
u5 p1 = tun/uses
ut p1 = u1+u2+u3+u4+u5
s1 p1 = sen/srcs
s2 p1 = sn/srcs
s3 p1 = roll/srcs
s4 p1 = spon/srcs
st p1 = s1+s2+s3+s4
lev x2 = (sen+sn)/ebt
own p1 = spon/(spon+roll)
owr p1 = roll/(spon+roll)
r1 p2 = 0.0825
r2 p2 = 0.05
i1 k = sen*r1
i2 k = sn*r2
amp p0 = 0.07
am k = sen*amp
ds k = i1+i2+am
mcx k = 240000
txd k = 210000
cfa k = ebt-mcx-txd
dscr x2 = cfa/ds
dn p0 = 0.10
ebd k = ebt*(1-dn)
cfd k = ebd-mcx-txd
dsd x2 = cfd/ds
cov x2 = 1.20
""")
F = '<div class="foot">Halfmoon Tunnel Partners \u2013 internal financing note, January 2026 \u2013 page {{p}} of {{np}}. Amounts are calculated in dollars and shown in thousands; columns may not add due to rounding.</div>'
d.page("""
<h1>Marrowby Car Wash Group</h1><p class="sub">Sources and uses at closing</p>
<p>Halfmoon Tunnel Partners proposes to buy four express tunnel sites near Macon and Warner Robins, Georgia. The seller will reinvest part of the proceeds. This note shows how the purchase is funded, who owns what afterwards, and whether the cash flow carries the debt.</p>
<div class="two"><div>
@t
c| Uses ($ in thousands)
h| | $ | %
r| Purchase price | [[price]] | [[u1]]
r| Fifth-site land deposit and equipment | [[tun]] | [[u5]]
r| Legal, diligence and title costs | [[cost]] | [[u2]]
r| Cash left in the business | [[work]] | [[u4]]
r| Lender fee | [[fee]] | [[u3]]
t| Total uses | [[uses]] | [[ut]]
@end
</div><div>
@t
c| Sources ($ in thousands)
h| | $ | %
r| Senior term loan | [[sen]] | [[s1]]
r| Seller note | [[sn]] | [[s2]]
r| Seller reinvestment | [[roll]] | [[s3]]
r| Halfmoon equity | [[spon]] | [[s4]]
r| &nbsp; | |
t| Total sources | [[srcs]] | [[st]]
@end
</div></div>
<h2>How each line was set</h2>
<p><b>Purchase price.</b> [[mult]] trailing EBITDA of [[ebt~m2]], or [[price~m2]]. <b>Senior loan.</b> [[senx]] the same EBITDA. The lender charges a fee of [[feep]] of the loan. <b>Seller note.</b> [[snp]] of the purchase price, subordinated to the senior loan. <b>Seller reinvestment.</b> [[roll~m1]] of the proceeds goes back into the new holding company on the same terms as our own money. <b>Halfmoon equity.</b> The balancing figure.</p>
<h2>The sites</h2>
@t
c| Trailing twelve months to November 2025
h| Site | Cars washed | EBITDA ($ in thousands) | EBITDA per car ($)
r| Riverside | [[cars1]] | [[eb1]] | [[epc1]]
r| Houston Lake | [[cars2]] | [[eb2]] | [[epc2]]
r| Pio Nono | [[cars3]] | [[eb3]] | [[epc3]]
r| Gray Highway | [[cars4]] | [[eb4]] | [[epc4]]
t| Total | [[carst]] | [[ebt]] | [[epct]]
@end
<p>Gray Highway opened in 2023 and is still building its membership base. The average per car in the last row is total EBITDA over total cars, not the average of the four figures above it.</p>
""" + F)
d.page("""
<h1>Marrowby Car Wash Group</h1><p class="sub">Ownership and debt capacity</p>
<h2>Ownership after closing</h2>
<p>Common equity consists of our check of [[spon~m2]] and the seller&rsquo;s [[roll~m2]]. We will hold [[own]] and the seller [[owr]]. Management options are not included; a pool will be agreed after closing and will dilute both holders equally.</p>
<h2>Leverage</h2>
<p>The senior loan is [[senx]] EBITDA. Adding the seller note brings total debt to [[lev]].</p>
<h2>First-year debt service</h2>
@t
c| $ in thousands
h| | Base case | EBITDA down [[dn]]
r| EBITDA | [[ebt]] | [[ebd]]
r| Maintenance capital expenditures | [[mcx~-k]] | [[mcx~-k]]
r| Tax distributions | [[txd~-k]] | [[txd~-k]]
t| Cash available for debt service | [[cfa]] | [[cfd]]
r| Senior interest at [[r1]] | [[i1]] | [[i1]]
r| Seller note interest at [[r2]] | [[i2]] | [[i2]]
r| Senior principal, [[amp]] of the original loan | [[am]] | [[am]]
t| Debt service | [[ds]] | [[ds]]
t| Coverage | [[dscr]] | [[dsd]]
@end
<p>Interest is worked out on opening balances, which overstates it slightly because the senior loan amortizes monthly. Tax distributions are held constant in the downside, although lower profit would reduce them.</p>
<p>The senior lender requires coverage of at least [[cov]]. The base case clears it comfortably, and a [[dn]] fall in EBITDA leaves a thin but positive cushion. The seller note pays interest only until the senior loan is repaid.</p>
<h2>Points still open</h2>
<p>The environmental report on the Pio Nono reclaim tank is due on January 23. The lender has asked for an appraisal of the four parcels, which are being purchased with the business. If the fifth site does not go ahead, uses and our equity both fall by [[tun~m1]], and the debt figures above do not change.</p>
""" + F)
D06 = d
DOCS = [D04, D05, D06]
