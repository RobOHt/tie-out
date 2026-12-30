from core import Doc, rep

# ------------------------------------------------------------------ 22
d = Doc("22", "cumberwick-closing-funds", "Cumberwick Moving and Storage, Inc. - Funding and closing-day payments", css="""
body { font: 10pt/1.45 'Franklin Gothic Book', 'Arial Narrow', Arial, sans-serif; color: #222; }
h1 { font-size: 18pt; margin: 0; text-transform: uppercase; } .d { margin: 0 0 12pt; color: #b35c00; font-size: 10.5pt; }
h2 { font-size: 11.5pt; margin: 14pt 0 4pt; background: #222; color: #fff; padding: 3pt 8pt; }
p { margin: 0 0 7pt; } table { font-size: 9.6pt; margin: 0 0 8pt; }
th { padding: 4pt 8pt; border-bottom: 1px solid #222; } td { padding: 3.2pt 8pt; border-bottom: 1px solid #ddd; }
tr.t td { font-weight: bold; background: #f5e9da; } tr.s td { color: #b35c00; font-weight: bold; padding-top: 7pt; }
.foot { font-size: 8pt; color: #777; }
""")
d.define("""
biz d = 4650000
wh d = 1900000
wk d = 200000
lf d = 96400
cc d = 58600
us d = biz+wh+wk+lf+cc
pa p0 = 0.75
pb p0 = 0.80
pn p0 = 0.10
la d = biz*pa
lb d = wh*pb
sn d = biz*pn
inv d = 1000000
buy d = us-la-lb-sn-inv
so d = la+lb+sn+inv+buy
eqt d = inv+buy
eqp p1 = eqt/us
min p0 = 0.10
o1 p1 = buy/eqt
o2 p1 = inv/eqt
gross d = biz+wh
pay d = 684200
ep p0 = 0.05
es d = biz*ep
bp p0 = 0.04
bf d = biz*bp
net d = gross-sn-pay-es-bf
lat d = net+es+sn
ra p2 = 0.1025
rb p2 = 0.071
na i = 120
nb i = 300
ma d = pmt(la,ra/12,na)
mb d = pmt(lb,rb/12,nb)
mt d = ma+mb
yt d = mt*12
eb d = 1240000
sal d = 130000
av d = eb-sal
cv x2 = av/yt
mu f2 = biz/eb
rr p1 = 0.06
ri d = sn*rr
""")
F = '<div class="foot">Prepared by Sweetgum Hollow Business Brokers, Chattanooga, for both sides of the closing. Version of March 6, 2026. Page {{p}} of {{np}}.</div>'
d.page("""
<h1>Cumberwick Moving and Storage, Inc.</h1>
<p class="d">Where the money comes from and where it goes &ndash; closing March 20, 2026</p>
<p>Two assets change hands on the same day: the moving and storage business in Knoxville, Tennessee, and the warehouse it occupies, which the seller owns personally. Each has its own price and its own loan. This paper puts both in one place so that the title company, the bank and the parties are working from the same numbers.</p>
<h2>Money needed</h2>
@t
r| Price of the business | [[biz]]
r| Price of the warehouse | [[wh]]
r| Operating cash for the buyer&rsquo;s first months | [[wk]]
r| Loan fees | [[lf]]
r| Legal, title and appraisal | [[cc]]
t| Total | [[us]]
@end
<h2>Money provided</h2>
@t
s| Borrowed
r| Bank loan A, for the business: [[pa]] of its price | [[la]]
r| Bank loan B, for the warehouse: [[pb]] of its price | [[lb]]
r| Note to the seller: [[pn]] of the price of the business | [[sn]]
s| Put in by the owners
r| Two outside investors, together | [[inv]]
r| The buyer | [[buy]]
t| Total | [[so]]
@end
<p>The buyer&rsquo;s own cash is whatever is still missing after everything else, which is why it is not a round number. Owners&rsquo; cash is [[eqt]], or [[eqp]] of the total. The bank asks for at least [[min]].</p>
<p>The business and the warehouse are held in one new company. It will belong [[o1]] to the buyer and [[o2]] to the investors, in line with the cash each puts in.</p>
""" + F)
d.page("""
<h2>What the seller receives on the day</h2>
@t
r| Price of the business and the warehouse | [[gross]]
r| Note taken instead of cash | [[sn~-d]]
r| Seller&rsquo;s own bank, loan paid off | [[pay~-d]]
r| Held by the escrow agent for one year: [[ep]] of the business price | [[es~-d]]
r| Our commission: [[bp]] of the business price | [[bf~-d]]
t| Wired to the seller | [[net]]
@end
<p>No commission is charged on the warehouse. If the escrow is released in full and the note is paid, the seller will have received [[lat]] before income tax, plus interest on the note at [[rr]], which is [[ri]] a year until the principal is repaid.</p>
<h2>What the buyer pays afterwards</h2>
@t
h| | Loan A | Loan B
r| Amount | [[la]] | [[lb]]
r| Yearly rate | [[ra]] | [[rb]]
r| Number of monthly payments | [[na]] | [[nb]]
t| Monthly payment | [[ma]] | [[mb]]
@end
<p>The two payments add up to [[mt]] a month and [[yt]] a year, calculated to the cent and shown to the dollar. No payment of any kind is made on the seller&rsquo;s note in the first year; interest for that year is added to the final payment.</p>
<p>In 2025 the business earned [[eb]] before interest, taxes, depreciation, amortization and the seller&rsquo;s pay. The buyer plans to draw a salary of [[sal]]. The remaining [[av]] is [[cv]] the yearly loan payments. No warehouse rent is deducted from these earnings, because the seller never charged the business any.</p>
<p>The business price is [[mu]] times the 2025 figure. Buyers who quote a multiple after a manager&rsquo;s salary will get a higher number from the same facts.</p>
<h2>Before the wires go out</h2>
<p>The seller&rsquo;s bank must confirm its payoff amount within two days of closing, since interest is added daily. The escrow agreement needs the investors&rsquo; signatures as well as the buyer&rsquo;s. Customer goods in storage are not the company&rsquo;s property, and the inventory of stored lots should be signed by both sides on the morning of the 20th.</p>
""" + F)
D22 = d

# ------------------------------------------------------------------ 23
d = Doc("23", "tannersworth-bid-review", "Tannersworth Analytical, Inc. - Review of final bids", css="""
body { font: 9.9pt/1.44 Georgia, serif; color: #1a2230; }
.cols { column-count: 2; column-gap: 24pt; } .cols p { text-align: justify; }
h1 { font: bold 17pt Arial, Helvetica, sans-serif; margin: 0 0 3pt; } .d { font: 8.8pt Arial, sans-serif; color: #5c6b80; margin: 0 0 12pt; border-bottom: 1px solid #1a2230; padding-bottom: 6pt; }
h2 { font: bold 10.5pt Arial, Helvetica, sans-serif; margin: 12pt 0 4pt; } p { margin: 0 0 7pt; }
table { font: 8.3pt/1.35 Arial, Helvetica, sans-serif; margin: 5pt 0 10pt; } caption { font-weight: bold; text-align: left; padding-bottom: 3pt; }
th { border-top: 1.5px solid #1a2230; border-bottom: 1px solid #1a2230; padding: 4pt; font-weight: normal; vertical-align: bottom; } td { padding: 4pt; border-bottom: 1px solid #dde2ea; }
tr.t td { font-weight: bold; } .foot { font: 8pt Arial, sans-serif; color: #5c6b80; }
""")
d.define("""
eb k = 2870000
c1 k = 15750000
e1 k = 1750000
c2 k = 13580000
r2 k = 3880000
n2 k = 1940000
c3 k = 9660000
n3 k = 6440000
h1 k = c1+e1
h2 k = c2+r2+n2
h3 k = c3+n3
m1 x1 = h1/eb
m2 x1 = h2/eb
m3 x1 = h3/eb
s1 p0 = c1/h1
s2 p0 = c2/h2
s3 p0 = c3/h3
dr p0 = 0.10
i2 p0 = 0.08
i3 p0 = 0.06
y2 i = 3
y3 i = 5
due2 k = n2*(1+i2*y2)
pn2 k = due2/(1+dr)**y2
pay3 k = pmt(n3,i3,y3)
pn3 k = pay3*(1-(1+dr)**(-y3))/dr
hc p0 = 0.30
rv2 k = r2*(1-hc)
pe1 k = e1/(1+dr)
v1 k = c1+pe1
v2 k = c2+rv2+pn2
v3 k = c3+pn3
w[1-5] p0 = 0.35 ; 0.25 ; 0.20 ; 0.10 ; 0.10
a[1-5] i = 8 ; 9 ; 8 ; 5 ; 7
b[1-5] i = 9 ; 6 ; 7 ; 7 ; 8
g[1-5] i = 6 ; 5 ; 4 ; 10 ; 9
wt p0 = tot(w{1-5})
ta f2 = sp(w{1-5},a{1-5})
tb f2 = sp(w{1-5},b{1-5})
tg f2 = sp(w{1-5},g{1-5})
gapv k = v2-v1
gaph k = h2-h1
""")
F = '<div class="foot">Privileged &ndash; prepared at the request of counsel &ndash; Oriel Vance &amp; Co., Pittsburgh &ndash; {{p}}/{{np}}</div>'
d.page("""
<h1>Tannersworth Analytical, Inc.: review of final bids</h1>
<p class="d">Report to the special committee of the board &nbsp;/&nbsp; December 2, 2025 &nbsp;/&nbsp; US dollars in thousands</p>
<div class="cols"><p>Three final bids for Tannersworth, which tests water, soil and air samples at laboratories in Allentown and Erie, Pennsylvania, were received on November 21. This report sets them out on a common footing, scores them against the criteria the committee adopted in September, and gives our recommendation.</p><p>The bidders are Northmost Testing Corporation, a national laboratory chain (&ldquo;Northmost&rdquo;); Brackenmoor Partners Fund III, a private equity fund (&ldquo;Brackenmoor&rdquo;); and a group of eleven senior employees backed by a regional bank (the &ldquo;Employees&rdquo;). All three accept the same purchase agreement apart from the points noted in section 4.</p></div>
<h2>1. Terms</h2>
@t
c| Table A. Face amounts, $ in thousands
h| Bidder | Cash at closing | Escrow, one year | Shares in buyer | Seller note | Total bid | Multiple of EBITDA | Cash share of bid
r| Northmost | [[c1]] | [[e1]] | \u2013 | \u2013 | [[h1]] | [[m1]] | [[s1]]
r| Brackenmoor | [[c2]] | \u2013 | [[r2]] | [[n2]] | [[h2]] | [[m2]] | [[s2]]
r| Employees | [[c3]] | \u2013 | \u2013 | [[n3]] | [[h3]] | [[m3]] | [[s3]]
@end
<p>EBITDA is the adjusted figure of [[eb]] for the twelve months to August 31, 2025. All bids are for the whole company, free of debt and cash.</p>
<p>Brackenmoor&rsquo;s note runs for [[y2]] years at [[i2]] simple interest, with everything due at the end. The Employees&rsquo; note is repaid in [[y3]] equal annual payments covering principal and interest at [[i3]].</p>
<h2>2. What the bids are worth now</h2>
<p>To put cash and promises on one scale, we discounted later payments at [[dr]] a year. That rate is above the interest on either note, so both notes are worth less than their face amount. The escrow is discounted for one year on the assumption that it is released in full. Shares in Brackenmoor&rsquo;s holding company were reduced by [[hc]] because they cannot readily be sold; that percentage is an estimate on our part.</p>
""" + F)
d.page("""
@t
c| Table B. Present value, $ in thousands
h| Bidder | Cash at closing | Escrow | Shares | Seller note | Present value | Bid at face
r| Northmost | [[c1]] | [[pe1]] | \u2013 | \u2013 | [[v1]] | [[h1]]
r| Brackenmoor | [[c2]] | \u2013 | [[rv2]] | [[pn2]] | [[v2]] | [[h2]]
r| Employees | [[c3]] | \u2013 | \u2013 | [[pn3]] | [[v3]] | [[h3]]
@end
<p>Brackenmoor will owe [[due2~dk]] at the end of its note, interest included. The Employees&rsquo; yearly payment works out to [[pay3~dk]]. Amounts are calculated to the dollar and may not add due to rounding.</p>
<p>At face value Brackenmoor is ahead of Northmost by [[gaph~dk]]. In present value the lead shrinks to [[gapv~dk]], and it would disappear altogether if the shares were reduced by about half instead of [[hc]].</p>
<h2>3. Scores</h2>
<p>The committee gave each criterion a weight. We scored each bid from 1 to 10, and two members of the committee reviewed the scores.</p>
@t
c| Table C. Scores out of ten
h| Criterion | Weight | Northmost | Brackenmoor | Employees
r| Value to shareholders | [[w1]] | [[a1]] | [[b1]] | [[g1]]
r| Certainty of closing | [[w2]] | [[a2]] | [[b2]] | [[g2]]
r| Cash at closing | [[w3]] | [[a3]] | [[b3]] | [[g3]]
r| Treatment of staff | [[w4]] | [[a4]] | [[b4]] | [[g4]]
r| Continuity for clients | [[w5]] | [[a5]] | [[b5]] | [[g5]]
t| Weighted score | [[wt]] | [[ta]] | [[tb]] | [[tg]]
@end
<p>Northmost scores best overall although it is not first on value. It has the money on hand, needs no lender, and has bought two laboratories in the state without regulatory trouble. Brackenmoor&rsquo;s lender has yet to finish its credit review.</p>
<p>The Employees come first on treatment of staff and on continuity, and last on everything else. Their bank has made its loan conditional on each of the eleven signing a personal guarantee, and we understand that two have not.</p>
""" + F)
d.page("""
<h2>4. Points on which the agreements differ</h2>
<div class="cols"><p><b>Accreditation.</b> Northmost wants the right to walk away if either laboratory loses its state accreditation before closing. Neither is under review. We think the request is fair.</p><p><b>Erie.</b> Northmost has not promised to keep the Erie laboratory open beyond 2027. This is the main reason for its low score on treatment of staff. Counsel may wish to ask for a severance commitment.</p><p><b>Old claims.</b> Brackenmoor asks the shareholders to stand behind any claim over test results issued before closing, without a time limit. The other two accept the usual three years.</p><p><b>Management.</b> Brackenmoor needs the chief executive and the laboratory director to sign employment contracts and to take part of their proceeds in shares. Both are willing.</p></div>
<h2>5. Recommendation</h2>
<p>We recommend that the committee grant Northmost thirty days to complete its confirmatory work, on condition that it (a) commits to severance terms for Erie and (b) cuts the escrow or shortens it to six months. Northmost&rsquo;s bid is worth [[v1~dk]] today, and [[s1]] of its face amount is paid at closing.</p>
<p>If Northmost refuses both conditions, Brackenmoor is a sound alternative, provided that its lender has given a final commitment by then. We do not advise going further with the Employees&rsquo; bid, though the committee may want to tell them so in person.</p>
<h2>6. Reliance</h2>
<p>We assumed that what the bidders told us about their resources is true, and we checked it only by reading the letters from their banks. We did not consider the tax position of individual shareholders. This is not an opinion that any bid is fair from a financial point of view. If the committee wants one, it should be ordered separately.</p>
""" + F)
D23 = d

# ------------------------------------------------------------------ 24
d = Doc("24", "blackwharf-asset-or-share-sale", "Blackwharf Press Ltd. - Shares or assets", css="""
body { font: 10.8pt/1.55 'Century Schoolbook', 'New Century Schoolbook', Georgia, serif; color: #1c1c1c; }
h1 { font-size: 18pt; margin: 0 0 2pt; } .d { font-style: italic; margin: 0 0 14pt; } h2 { font-size: 12pt; margin: 14pt 0 5pt; }
p { margin: 0 0 8pt; } table { font-size: 9.7pt; margin: 6pt 0 10pt; border-top: 2px solid #1c1c1c; border-bottom: 2px solid #1c1c1c; }
th { padding: 4pt 5pt; border-bottom: 1px solid #1c1c1c; } td { padding: 3pt 5pt; } tr.t td { font-weight: bold; border-top: 1px solid #888; }
.foot { font-size: 8.6pt; border-top: 1px solid #888; padding-top: 4pt; } .note { font-size: 9pt; line-height: 1.4; }
""")
d.define("""
as_ d = 3900000
shp d = 3700000
ar n = 410000
iv n = 95000
eq n = 640000
gwl n = as_-ar-iv-eq
ucc n = 255000
oc d = 1480000
rec n = eq-ucc
ex d = 1250000
gn d = shp-ex
cgr p2 = 0.2675
stx d = gn*cgr
snet d = shp-stx
r1 p0 = 0.11
hf p0 = 0.50
tg d = gwl*hf
r2 p2 = 0.5067
rfr p2 = 0.3067
t1 d = rec*r1
t2 d = tg*r2
left d = as_-t1-t2
rf d = tg*rfr
dist d = left+rf
cda d = gwl*hf
div d = dist-cda
dvr p2 = 0.4889
dtx d = div*dvr
anet d = dist-dtx
gap d = snet-anet
dpr d = as_-shp
sk p1 = snet/shp
ap p1 = anet/as_
""")
F = '<div class="foot">Copperline Tax &amp; Transaction Services, Victoria \u2014 page {{p}} of {{np}}</div>'
d.page("""
<h1>Blackwharf Press: sell the shares or the assets?</h1>
<p class="d">Notes for our meeting of February 11, 2026, prepared for the owner</p>
<p>You own all the shares of Blackwharf Press Ltd., a commercial printer in Burnaby, British Columbia. The buyer has given you a choice: [[as_]] for the assets of the business, or [[shp]] for the shares. The offer for the assets is higher by [[dpr]]. This note shows why, even so, the shares are likely to leave you better off.</p>
<p>We used the highest personal tax brackets, since the sale will put you there. We assumed that the shares qualify for the lifetime capital gains exemption and that you have not used any of it. We left out the alternative minimum tax and our own fees. The company will have paid its bills and its bank loan before the sale, and its remaining cash is just enough to do that, so nothing else has to be counted.</p>
<h2>If you sell the shares</h2>
<p>Your cost for the shares was one hundred dollars, which we ignore. The gain is therefore the full [[shp]]. We used an exemption of [[ex]] and ignored the indexing that applies from 2026. That leaves [[gn]] to be taxed. In your bracket, capital gains are taxed at [[cgr]], and the tax is [[stx]]. You keep [[snet]].</p>
<h2>If the company sells its assets</h2>
<p>This takes two steps. The company sells and pays tax. Then it pays out what is left to you, and you pay tax. The first step begins with dividing the price among the assets.</p>
@t
h| Asset | Price ($) | Tax cost ($) | How the difference is taxed
r| Receivables | [[ar]] | same as price | nothing to tax
r| Paper and ink | [[iv]] | same as price | nothing to tax
r| Presses and bindery equipment | [[eq]] | [[ucc]] | business income
r| Goodwill and customer list | [[gwl]] | nil | capital gain
t| Total | [[as_~n]] | |
@end
<p>The equipment cost [[oc]] in all when it was bought. Depreciation claimed for tax has brought its tax cost down to [[ucc~d]]. The buyer is paying more than that but less than the original cost, so the difference of [[rec~d]] is recaptured depreciation and is taxed as ordinary business income.</p>
""" + F)
d.page("""
<h2>Step one: the company&rsquo;s tax</h2>
<p>We assumed that the recaptured depreciation of [[rec~d]], together with the company&rsquo;s other income for the year, falls within the small business limit. It is then taxed at [[r1]], or [[t1]].</p>
<p>The goodwill was built up over the years and cost the company nothing. Only [[hf]] of the gain, [[tg]], is taxable. It counts as investment income and is taxed at [[r2]], or [[t2]]. Part of this tax, equal to [[rfr]] of the taxable gain, is refunded when the company pays taxable dividends. That refund is [[rf]].</p>
@t
h| The company | $
r| Price of the assets | [[as_]]
r| Tax on recaptured depreciation | [[t1~-d]]
r| Tax on the capital gain | [[t2~-d]]
t| Left after tax | [[left]]
r| Refund on paying dividends | [[rf]]
t| Available to pay to you | [[dist]]
@end
<h2>Step two: your tax</h2>
<p>The untaxed half of the capital gain, [[cda]], can be paid to you free of tax through the capital dividend account. It happens to equal the taxable half because the inclusion rate is one-half; they are different things. The rest, [[div]], is an ordinary taxable dividend. At [[dvr]] the tax is [[dtx]].</p>
<h2>Side by side</h2>
@t
h| | Shares | Assets
r| Price | [[shp]] | [[as_]]
r| Tax paid by the company, less refund | \u2013 | [[ctx~-d]]
r| Tax paid by you | [[stx~-d]] | [[dtx~-d]]
t| In your hands | [[snet]] | [[anet]]
r| Share of the price you keep | [[sk]] | [[ap]]
@end
<p>Selling the shares leaves you [[gap]] ahead, in spite of the lower price.</p>
""" + F)
d.define("ctx d = t1+t2-rf")
d.page("""
<h2>Why the buyer pays more for assets</h2>
<p>A buyer of assets can write off what it pays for the presses and the goodwill. A buyer of shares takes over the old tax cost. It also takes over the company&rsquo;s past, including any claims from customers and the lease on the building. The [[dpr]] between the two offers is the buyer&rsquo;s own estimate of what this is worth to it. We have not checked it.</p>
<h2>What could change the picture</h2>
<p><b>The exemption.</b> It is worth [[exv]] to you, being [[ex]] at [[cgr]]. If the shares turned out not to qualify, the share sale would still come out ahead, but by far less. To qualify, nearly all of the company&rsquo;s assets must be in use in the business at the time of sale. The rental condominium that the company owned until last summer needs a closer look, because there is also a test covering the two years before the sale.</p>
<p><b>Leaving money in the company.</b> We assumed that everything is paid out at once. If you left part of it in the company and drew it over several years in lower brackets, the asset sale would look better. On its own that is unlikely to close the gap.</p>
<p><b>Family.</b> If your spouse or children held shares, each might have an exemption. It is too late to arrange that for this sale without tax risk, and we do not suggest it.</p>
<h2>What we suggest</h2>
<p>Take the share offer as the basis for negotiation. Be ready to give the buyer firm promises about the company&rsquo;s past, with an amount held back for a year if necessary, since that is what worries most buyers of shares. If the buyer insists on assets, ask for a price that makes up the difference, and let us work out how much that is; it is more than [[gap]], because the extra would be taxed as well.</p>
<p class="note">The rates quoted are those we understand to apply to 2026 for a resident of British Columbia and for a Canadian-controlled private corporation. Amounts are in Canadian dollars. They are calculated without rounding and shown to the nearest dollar. This note is for discussion; please do not act on it until we have confirmed the figures in writing.</p>
""" + F)
d.define("exv d = ex*cgr")
D24 = d
DOCS = [D22, D23, D24]
