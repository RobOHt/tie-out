from core import Doc, rep

# ------------------------------------------------------------------ 16
d = Doc("16", "basaltic-offer-letter", "Offer to purchase - Basaltic Climbing Gyms, LLC", css="""
body { font: 10.4pt/1.5 Verdana, Geneva, sans-serif; font-size: 9.5pt; color: #1c1c1c; }
.lh { border-left: 8px solid #d1495b; padding-left: 12pt; margin-bottom: 16pt; } .lh b { font-size: 15pt; } .lh span { color: #666; }
h2 { font-size: 10pt; margin: 13pt 0 4pt; color: #d1495b; }
p { margin: 0 0 7pt; }
table { font-size: 8.6pt; margin: 4pt 0 9pt; } th { text-align: left; background: #fbeaec; padding: 4pt 6pt; } td { padding: 3.4pt 6pt; border-bottom: 1px solid #f0d5d9; }
tr.t td { font-weight: bold; border-bottom: 2px solid #d1495b; }
.foot { font-size: 7.6pt; color: #888; }
""")
d.define("""
r1 d = 742000
r2 d = 681500
r3 d = 318000
pre d = 96000
own d = 120000
half -d = own/2
a1 d = r1-half
a2 d = r2-half
a3 d = r3+pre
rt d = r1+r2+r3
at d = a1+a2+a3
m1 x1 = 6.0
m2 x1 = 4.0
mat d = a1+a2
v1 d = mat*m1
v2 d = a3*m2
ev d = v1+v2
bl x2 = ev/at
bk d = 1835000
le d = 264300
pp d = 386400
pf p0 = 0.50
pd_ d = pp*pf
ca d = 241700
eq d = ev-bk-le-pd_+ca
ro p0 = 0.20
rov d = eq*ro
es p1 = 0.075
esc d = ev*es
cl d = eq-rov-esc
s1 p0 = 0.60
s2 p0 = 0.40
c1 d = cl*s1
c2 d = cl*s2
mem i = 4870
due d = 74
dy d = mem*due*12
ex i = 45
ind d = 50000
""")
F = '<div class="foot">Larchmere Active Holdings LP &middot; Denver &middot; offer letter, page {{p}} of {{np}}</div>'
d.page("""
<div class="lh"><b>Larchmere Active Holdings LP</b><br><span>Denver, Colorado</span></div>
<p>February 3, 2026</p>
<p>To the two members of Basaltic Climbing Gyms, LLC</p>
<p>We enjoyed our visits to Golden, Fort Collins and Pueblo and would like to make you an offer. What follows is a proposal, not a contract. Only sections 6 and 7 bind us both once this letter is countersigned.</p>
<h2>1. Offer in brief</h2>
<p>We would acquire all membership interests in Basaltic for an enterprise value of <b>[[ev]]</b>. After the debts described in section 3, we estimate that the interests are worth [[eq]]. You would keep part of that invested with us.</p>
<h2>2. How we valued the gyms</h2>
<p>We started with your EBITDA by gym for calendar 2025, after head-office costs, and made two changes. Pueblo opened in March 2025 and bore start-up costs before it had any members; we added those back. Neither of you takes a full salary, so we deducted [[own]], the cost of a hired operations head, and charged half to each of the two older gyms.</p>
@t
h| | Golden | Fort Collins | Pueblo | All gyms
r| EBITDA as you reported it | [[r1]] | [[r2]] | [[r3]] | [[rt]]
r| Start-up costs | | | [[pre]] | [[pre]]
r| Operations head | [[half]] | [[half]] | | [[own~-d]]
t| EBITDA used in this offer | [[a1]] | [[a2]] | [[a3]] | [[at]]
@end
<p>Golden and Fort Collins have been open for more than five years. We value them at [[m1]] their combined [[mat]], which is [[v1]]. Pueblo has less than a year of history, and we value it at [[m2]], or [[v2]]. For all three together the offer works out to [[bl]] EBITDA. We did not choose that last number; it follows from the other two.</p>
<p>Your dues are the core of the business. At year end you had [[mem]] members paying an average of [[due]] a month, equal to [[dy]] a year at that level. Day passes, gear and coaching come on top.</p>
""" + F)
d.page("""
<h2>3. From enterprise value to what you receive</h2>
@t
h| Estimated at a closing on March 31, 2026 | Amount
r| Enterprise value | [[ev]]
r| Bank loan to be repaid | [[bk~-d]]
r| Leases on climbing walls and fitness equipment | [[le~-d]]
r| Prepaid annual memberships, at [[pf]] | [[pd_~-d]]
r| Cash left in the accounts | [[ca]]
t| Value of the interests | [[eq]]
r| Reinvested by you in Larchmere, [[ro]] | [[rov~-d]]
r| Held in escrow | [[esc~-d]]
t| Paid to you at closing | [[cl]]
@end
<p>Members who paid for a year in advance are owed the rest of their year. The balance was [[pp]] at December 31. We counted half of it as debt because serving one more climber costs you much less than the dues that climber paid.</p>
<p>The escrow is [[es]] of enterprise value. It would be released after fifteen months, less any valid claims. We would not make a claim for anything smaller than [[ind]] in total.</p>
<p>You told us that you own the company in the proportions [[s1]] and [[s2]]. The payment at closing would be split the same way: [[c1]] and [[c2]].</p>
""" + F)
d.page("""
<h2>4. Your continuing stake</h2>
<p>The amount reinvested would buy units in Larchmere at the price our other investors paid in our most recent round. The units carry the same rights as theirs. We expect to hold the business for four to six years, and we cannot promise any return.</p>
<h2>5. Conditions</h2>
<p>We need to see the wall inspection reports, the waivers and claims history, and the three leases. The landlord in Fort Collins must agree to the change of owner. Our investors have already committed the money, and we do not need a lender.</p>
<h2>6. Time to complete our work</h2>
<p>You agree not to negotiate with anyone else for [[ex]] days from the date you countersign.</p>
<h2>7. Privacy and expenses</h2>
<p>Each party keeps this letter to itself and its professional advisers, and pays its own expenses whether or not we close.</p>
<p>If you would like to go ahead, countersign below by February 17. If something here does not sit well with you, call us before you say no.</p>
<p style="margin-top:14pt">For Larchmere Active Holdings LP ______________________</p>
<p>Agreed, members of Basaltic Climbing Gyms, LLC ______________________ &nbsp; ______________________</p>
""" + F)
D16 = d

# ------------------------------------------------------------------ 17
d = Doc("17", "ravenna-flat-cim-financials", "Ravenna Flat Cabinetry Ltd. - Information Memorandum, Part D", css="""
body { font: 10pt/1.46 Optima, Candara, 'Gill Sans', sans-serif; color: #24323d; }
h1 { font-size: 21pt; margin: 0 0 2pt; color: #1f4e5f; font-weight: normal; } .rule { border-top: 1px solid #1f4e5f; border-bottom: 3px solid #1f4e5f; height: 4px; margin: 4pt 0 12pt; }
h2 { font-size: 12pt; color: #1f4e5f; margin: 13pt 0 4pt; }
p { margin: 0 0 7pt; }
.sb { display: flex; gap: 18pt; } .sb > div:first-child { flex: 2.2; } .sb > div:last-child { flex: 1; border-left: 2px solid #cfe0e6; padding-left: 12pt; font-size: 9pt; color: #456; }
table { font-size: 9pt; margin: 3pt 0 8pt; } caption { text-align: left; font-style: italic; padding-bottom: 2pt; }
th { border-top: 1px solid #1f4e5f; border-bottom: 1px solid #1f4e5f; padding: 3pt 4pt; } td { padding: 2.4pt 4pt; }
tr.t td { border-top: 1px solid #9ab; font-weight: bold; } tr.s td { color: #1f4e5f; font-style: italic; padding-top: 5pt; }
.foot { font-size: 8pt; color: #789; text-align: right; }
""")
d.define("""
rv[24,25,26] k = 11640000 ; 12385000 ; 13500000
ma[24,25,26] -k = 4889000 ; 5140000 ; 5590000
la[24,25,26] -k = 2910000 ; 3084000 ; 3350000
oh[24,25,26] -k = 2395000 ; 2466000 ; 2580000
eb[24,25,26] k = rv@-ma@-la@-oh@
bo[24,25] k = 180000 ; 180000
er25 k = 74000
ae24 k = eb24+bo24
ae25 k = eb25+bo25+er25
gr[25,26] p1 = rv@/rv#-1
em[24,25,26] p1 = eb@/rv@
am[24,25] p1 = ae@/rv@
h1a k = 6010000
h1b k = 6375000
h1c k = 6742000
x1a k = 921000
x1b k = 1028000
x1c k = 1083000
cal k = h1b+h1c
cax k = x1b+x1c
gc p1 = h1c/h1a-1
ca[24,25] k = 512000 ; 688000
ar[24,25] k = 1480000 ; 1602000
iv[24,25] k = 1205000 ; 1264000
pr[24,25] k = 61000 ; 58000
pe[24,25] k = 2240000 ; 2118000
ta[24,25] k = ca@+ar@+iv@+pr@+pe@
ap[24,25] k = 840000 ; 902000
de[24,25] k = 655000 ; 731000
tx[24,25] k = 96000 ; 112000
lo[24,25] k = 1310000 ; 1045000
eq[24,25] k = ta@-ap@-de@-tx@-lo@
wc[24,25] k = ar@+iv@+pr@-ap@-de@-tx@
b1 k = 3610000
b2 k = 1480000
b3 k = 830000
bt k = b1+b2+b3
bs1 p0 = b1/bt
bs2 p0 = b2/bt
bs3 p0 = b3/bt
bst p0 = bs1+bs2+bs3
bh p1 = (h1c+bt)/rv26
""")
F = '<div class="foot">Ravenna Flat Cabinetry Ltd. &mdash; Information Memorandum &mdash; Part D, sheet {{p}}</div>'
d.page("""
<h1>Part D: The numbers</h1><div class="rule"></div>
<div class="sb"><div>
<p>Ravenna Flat Cabinetry Ltd. builds kitchen and bathroom cabinets in Steinbach, Manitoba. Most of its work is for apartment builders; the rest is for custom homes, schools and clinics. This part covers the two most recent fiscal years, the current budget, and the first half of the current year.</p>
<p>Sales reached [[rv25~mm1]] in fiscal 2025, [[gr25]] above the year before. Adjusted EBITDA was [[ae25~mm2]].</p>
</div><div><p>The fiscal year ends June 30. &ldquo;Fiscal 2025&rdquo; is July 2024 to June 2025. Tables are in thousands of Canadian dollars.</p></div></div>
<h2>D.1 Operating results</h2>
@t; p=24,25,26
c| Thousands of Canadian dollars
h| Fiscal year to June 30 | 2024 actual | 2025 actual | 2026 budget
r| Sales | *rv
r| Materials | *ma
r| Shop labour | *la
r| Overhead, excluding depreciation | *oh
t| EBITDA | *eb
r| Bonus paid to the owner | *bo:24,25 | not budgeted
r| Consultants, new shop software | \u2013 | [[er25]] | \u2013
t| Adjusted EBITDA | *ae:24,25 | [[eb26]]
s| Ratios
r| Growth in sales | \u2013 | *gr:25,26
r| EBITDA as % of sales | *em
r| Adjusted EBITDA as % of sales | *am:24,25 | [[em26]]
@end
<p>The owner&rsquo;s bonus is a distribution of profit in all but name. The owner&rsquo;s regular salary is in line with the market and has not been touched. The shop software went live in February 2025, and the consultants have left. The budget contains no items of this kind, which is why EBITDA and adjusted EBITDA are the same in the last column. It does allow for a second estimator and a plant superintendent, both to be hired, and so the budgeted margin is below the adjusted margin of fiscal 2025.</p>
<p>The budget is management&rsquo;s target. It was set as a round figure of [[rv26~mm1]] in May 2025 and has not been changed since.</p>
""" + F)
d.page("""
<h1>Part D: The numbers</h1><div class="rule"></div>
<h2>D.2 Half years and calendar 2025</h2>
<p>Some buyers prefer calendar years. The figures below allow the conversion: calendar 2025 is made up of the second half of fiscal 2025 and the first half of fiscal 2026.</p>
@t
c| Thousands of Canadian dollars; half years are unaudited
h| | Sales | Adjusted EBITDA
r| July to December 2024 | [[h1a]] | [[x1a]]
r| January to June 2025 | [[h1b]] | [[x1b]]
r| July to December 2025 | [[h1c]] | [[x1c]]
t| Calendar 2025 | [[cal]] | [[cax]]
@end
<p>The first two lines make up fiscal 2025 and match D.1. The last two make up calendar 2025. All three should not be added together. Sales from July to December 2025 were [[gc]] above those of the same months in 2024.</p>
<h2>D.3 Work in hand</h2>
<p>At December 31, 2025, signed orders not yet delivered stood at [[bt~mm2]]. All of it is due before the end of June 2026.</p>
@t
c| Thousands of Canadian dollars
h| Signed orders at December 31, 2025 | Amount | Share
r| Apartment builders | [[b1]] | [[bs1]]
r| Custom homes | [[b2]] | [[bs2]]
r| Schools and clinics | [[b3]] | [[bs3]]
t| All orders | [[bt]] | [[bst]]
@end
<p>Sales for the half year already completed plus these orders cover [[bh]] of the budget for fiscal 2026.</p>
<h2>D.4 Capacity</h2>
<p>The plant works one full shift and a partial second one. Management believes that the present equipment could support about $16 million of sales, a figure based on the panel saw, which is the slowest step. This has not been tested independently.</p>
""".replace("about $16 million", "about [[capx]]") + F)
d.define("capx mm0 = 16000000")
d.page("""
<h1>Part D: The numbers</h1><div class="rule"></div>
<h2>D.5 Balance sheet</h2>
@t; p=24,25
c| Thousands of Canadian dollars
h| At June 30 | 2024 | 2025
r| Cash | *ca
r| Accounts receivable | *ar
r| Inventory | *iv
r| Prepaid expenses | *pr
r| Equipment and leasehold improvements, net | *pe
t| Total assets | *ta
r| Accounts payable | *ap
r| Customer deposits | *de
r| Income taxes payable | *tx
r| Bank term loan | *lo
r| Shareholder&rsquo;s equity | *eq
t| Total liabilities and equity | *ta
@end
<p>Builders and homeowners pay a deposit when they order. These deposits, [[de25~K]] at June 30, 2025, finance a good part of the inventory. Working capital other than cash and debt was therefore modest: [[wc25~dk]] thousand at that date and [[wc24~dk]] thousand a year earlier. It is made up of receivables, inventory and prepaid expenses, less payables, deposits and income taxes.</p>
<p>The bank loan is being paid down on schedule. A sale would trigger repayment.</p>
<h2>D.6 Sources and limits</h2>
<p>Fiscal 2024 and 2025 were reviewed by the company&rsquo;s accountants, who have not examined the adjustments or the half-year figures. Portage Quill Advisory assembled this part from company records. Neither the company nor Portage Quill promises that it is complete, and a purchaser must rely on its own inspection and on the contract of sale.</p>
""" + F)
D17 = d

# ------------------------------------------------------------------ 18
d = Doc("18", "gullwater-credit-paper", "Gullwater Haulage Ltd. - Refinancing paper", cur="$", css="""
body { font: 10.7pt/1.46 Garamond, 'EB Garamond', 'Times New Roman', serif; font-size: 11pt; color: #161616; }
.t1 { display: grid; grid-template-columns: 1.5in 1fr; border: 1px solid #161616; margin-bottom: 12pt; } .t1 div { padding: 3pt 7pt; border-bottom: 1px solid #ccc; } .t1 div:nth-child(odd) { background: #eee; }
h1 { font-size: 16pt; margin: 0 0 8pt; font-variant: small-caps; } h2 { font-size: 12pt; margin: 12pt 0 4pt; font-variant: small-caps; }
p { margin: 0 0 7pt; } table { font-size: 10pt; margin: 4pt 0 8pt; }
th { padding: 3pt 5pt; border-bottom: 1px solid #161616; font-weight: normal; font-style: italic; } td { padding: 2.4pt 5pt; }
tr:nth-child(odd) td { background: #f6f6f6; } tr.t td { font-weight: bold; border-top: 1px solid #161616; background: none !important; }
.foot { font-size: 8.8pt; color: #555; text-align: center; }
""")
d.define("""
ln d = 2900000
rt p2 = 0.0685
n i = 5
pr n = ln/n
op1 n = ln
in1 n = op1*rt
cl1 n = op1-pr
in2 n = cl1*rt
cl2 n = cl1-pr
in3 n = cl2*rt
cl3 n = cl2-pr
in4 n = cl3*rt
cl4 n = cl3-pr
in5 n = cl4*rt
inx n = in1+in2+in3+in4+in5
xl d = 2214600
nt i = 3
tp d = 182000
tt d = nt*tp
fp p2 = 0.0075
fe d = ln*fp
wk d = ln-xl-tt-fe
tr_ i = 34
trv d = 88000
tl i = 51
tlv d = 31500
f1 d = tr_*trv
f2 d = tl*tlv
fv d = f1+f2
ltv p1 = ln/fv
rv[24,25] n = 12640000 ; 12180000
eb[24,25] n = 2145000 ; 1962000
tx[24,25] -n = 188000 ; 141000
mc[24,25] -n = 640000 ; 655000
cf[24,25] n = eb@-tx@-mc@
od[24,25] n = 731400 ; 742900
cv[24,25] x2 = cf@/od@
le n = 96000
nd n = pr+in1+le
cn x2 = cf25/nd
cm x2 = 1.25
fu d = 3410000
fup p0 = fu/rv25
sc p0 = 0.70
ri p0 = 0.15
fi d = fu*ri
fnet d = fi*(1-sc)
cs d = cf25-fnet
cst x2 = cs/nd
hd d = cf25-cm*nd
li d = 4870000
tw d = 2260000
dw f2 = li/tw
dwm f2 = 2.75
""".replace("op1 n = ln\nin1 n = op1*rt\ncl1 n = op1-pr", "in1 n = ln*rt\ncl1 n = ln-pr"))
F = '<div class="foot">Coteau Plains Credit Union, business lending, Regina \u2014 sheet {{p}} of {{np}}</div>'
d.page("""
<h1>Gullwater Haulage Ltd. \u2014 refinancing paper</h1>
<div class="t1"><div>Borrower</div><div>Gullwater Haulage Ltd., Moose Jaw, Saskatchewan</div><div>Request</div><div>Term loan of [[ln]] (Canadian dollars)</div><div>Rate and term</div><div>[[rt]] fixed; [[n]] years; equal yearly principal</div><div>Security</div><div>First charge on all tractors and trailers; general security agreement</div><div>Date</div><div>January 19, 2026</div></div>
<h2>Purpose</h2>
<p>Gullwater hauls grain, fertilizer and lumber across the Prairies. It has been a member since 2011. The family that owns it has agreed to sell to its long-time general manager later this year and wants the equipment debt put in order first. The loan would pay out the present lender, who is owed [[xl]], and buy [[nt]] new tractors at [[tp]] each, [[tt]] in all. Our fee of [[fp]], or [[fe]], is taken from the advance. That leaves [[wk]] for working capital.</p>
<h2>Repayment</h2>
<p>Principal is repaid once a year. Interest is charged on the balance at the start of each year.</p>
@t
h| Year | Opening balance | Principal | Interest | Closing balance
r| 1 | [[ln~n]] | [[pr]] | [[in1]] | [[cl1]]
r| 2 | [[cl1]] | [[pr]] | [[in2]] | [[cl2]]
r| 3 | [[cl2]] | [[pr]] | [[in3]] | [[cl3]]
r| 4 | [[cl3]] | [[pr]] | [[in4]] | [[cl4]]
r| 5 | [[cl4]] | [[pr]] | [[in5]] | nil
t| Total | | [[ln~n]] | [[inx]] |
@end
""" + F)
d.page("""
<h2>Security</h2>
<p>A dealer valued the fleet in December at wholesale prices. The [[tr_]] tractors average [[trv]], or [[f1]], and the [[tl]] trailers average [[tlv]], or [[f2]]. Together they are worth [[fv]]. The loan is [[ltv]] of that value. The new tractors are not in the valuation; including them would lower the percentage.</p>
<h2>Can the business carry it?</h2>
@t; p=24,25
h| Years ended December 31, $ | 2024 | 2025
r| Freight revenue | *rv
r| EBITDA | *eb
r| Income tax | *tx
r| Replacement of tires, engines and older units | *mc
t| Cash available to lenders | *cf
r| Payments made to lenders and lessors | *od
t| Coverage | *cv
@end
<p>Coverage slipped in 2025 with a poor lentil and canola harvest in the south. The 2025 figures are from draft statements.</p>
<p>Under the new loan, first-year payments are principal of [[pr~d]], interest of [[in1~d]] and yard leases of [[le~d]], for a total of [[nd~d]]. On 2025 cash flow, coverage would be [[cn]]. This is lower than in either of the last two years because the new loan is larger than the old one and is repaid quickly. Interest falls each year, so coverage improves even if earnings stand still.</p>
<p>We would require coverage of at least [[cm]]. On the 2025 figures that leaves room for cash flow to drop by [[hd]], which is not much.</p>
""" + F)
d.page("""
<h2>Fuel</h2>
<p>Diesel cost [[fu]] in 2025, or [[fup]] of revenue. Fuel surcharges recover about [[sc]] of any increase, with a lag of a month or so. If diesel rose by [[ri]], the bill would go up by [[fi]] and Gullwater would absorb [[fnet]]. Cash available to lenders would drop to [[cs]] and coverage to [[cst]], below our minimum. We therefore propose to test the covenant once a year and to allow the owners to cure a breach by putting in cash.</p>
<h2>Balance sheet</h2>
<p>Total liabilities were [[li]] at the end of 2025 against tangible net worth of [[tw]], a ratio of [[dw]] to 1. The ratio will rise somewhat with this loan, as part of it is new borrowing. We suggest a ceiling of [[dwm]] to 1.</p>
<h2>What we like and what we do not</h2>
<p>Gullwater has never missed a payment to us or, as far as we can tell, to anyone else. The general manager has run daily operations for nine years. Drivers stay: average service is over six years.</p>
<p>On the other side, two grain companies give Gullwater about half its loads, the harvest is beyond anyone&rsquo;s control, and the change of owner is still to come. We have not seen the terms of the sale. If the buyer borrows to pay the family, that debt must rank behind ours, and we want the right to approve it.</p>
<h2>Recommendation</h2>
<p>We recommend the loan on the terms above, with personal guarantees from the present owners until the sale closes and from the general manager afterwards. The file should come back to committee before the change of ownership.</p>
""" + F)
D18 = d
DOCS = [D16, D17, D18]
