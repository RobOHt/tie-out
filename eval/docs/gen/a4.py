from core import Doc, rep

# ------------------------------------------------------------------ 10
d = Doc("10", "two-rivet-asset-stock-allocation", "Two Rivet Collision Centers, Inc. - Asset or stock sale", css="""
body { font: 10.4pt/1.48 Cambria, Georgia, serif; color: #1b1b1b; }
.hd { display: flex; justify-content: space-between; border-bottom: 2px solid #8a1c1c; margin-bottom: 12pt; padding-bottom: 5pt; }
.hd b { font-size: 13pt; color: #8a1c1c; }
h2 { font-size: 11.6pt; margin: 13pt 0 5pt; color: #8a1c1c; }
p { margin: 0 0 8pt; }
table { font-size: 9.1pt; margin: 4pt 0 8pt; }
th { border-bottom: 1.5px solid #8a1c1c; padding: 3pt 4pt; } td { padding: 3pt 4pt; border-bottom: 1px solid #e6dcdc; }
tr.t td { font-weight: bold; border-top: 1px solid #8a1c1c; }
.foot { font-size: 8.2pt; color: #666; } sup { line-height: 0; }
""")
d.define("""
price d = 6480000
liab d = 312000
tc d = price+liab
f3 n = 548000
f4 n = 196000
f5 n = 1420000
f6a n = 900000
f6b n = 150000
f7 n = tc-f3-f4-f5-f6a-f6b
b3 n = 548000
b4 n = 171000
b5 n = 386000
g3 n = f3-b3
g4 n = f4-b4
g5 n = f5-b5
bt n = b3+b4+b5
gt n = tc-bt
cost5 d = 2310000
ord d = g4+g5+f6b
capg d = f6a+f7
ro p0 = 0.37
rc p0 = 0.20
to d = ord*ro
tcg d = capg*rc
ta d = to+tcg
sb d = bt-liab
sg d = price-sb
ts d = sg*rc
dt d = ta-ts
gu d = dt/(1-rc)
np d = price+gu
yrs i = 15
intan d = f6a+f6b+f7
am d = intan/yrs
bt_ p0 = 0.25
sav d = am*bt_
dr p0 = 0.10
af f4 = rnd((1-(1+dr)**(-yrs))/dr,4)
pvi d = sav*af
sve d = g5*bt_
pve d = sve/(1+dr)
ben d = pvi+pve
netb d = ben-gu
na d = price-ta
ns d = price-ts
""")
F = '<div class="foot">Plover &amp; Tansley CPAs, Omaha. Federal income tax only. Nebraska tax, transaction costs and the net investment income tax are left out. Page {{p}} of {{np}}.</div>'
H = '<div class="hd"><b>Two Rivet Collision Centers, Inc.</b><span>Asset sale or stock sale?</span></div>'
d.page(H + """
<p>January 12, 2026</p>
<p>Two Rivet runs three auto body shops in the Omaha area. It has been an S corporation since it was formed, so its profits and gains are taxed to its two shareholders and there is no built-in gains tax. The buyer has offered [[price]] and prefers to buy assets. The shareholders would rather sell their stock. This paper puts numbers on the difference so that both sides can discuss it calmly.</p>
<h2>1. Allocating the price in an asset sale</h2>
<p>In an asset sale the buyer pays [[price]] in cash and takes over trade payables of [[liab]]. For tax purposes the consideration is the sum of the two, [[tc]]. Section 1060 of the Internal Revenue Code requires it to be spread over the assets in a set order of classes, with whatever remains going to goodwill. Under either structure the company&rsquo;s cash goes to the shareholders before closing, so nothing falls in Classes I and II.</p>
@t; l=2
h| Class | Asset | Fair value ($) | Tax basis ($) | Gain ($)
r| III | Receivables | [[f3]] | [[b3]] | [[g3]]
r| IV | Paint and parts | [[f4]] | [[b4]] | [[g4]]
r| V | Shop equipment and vehicles | [[f5]] | [[b5]] | [[g5]]
r| VI | Insurer program relationships | [[f6a]] | \u2013 | [[f6a]]
r| VI | Covenant not to compete | [[f6b]] | \u2013 | [[f6b]]
r| VII | Goodwill (remainder) | [[f7]] | \u2013 | [[f7]]
t| | Total | [[tc~n]] | [[bt]] | [[gt]]
@end
<p>Equipment was appraised in November. It cost [[cost5]] when bought. Because it is worth less than it cost but more than its depreciated tax basis, the whole gain on it is depreciation recapture, taxed as ordinary income. The covenant is also ordinary income to the seller. Gain on the insurer relationships and goodwill, which the company built up itself, is long-term capital gain.</p>
""" + F)
d.page(H + """
<h2>2. What the shareholders would owe</h2>
<p>We used top federal rates of [[ro]] on ordinary income and [[rc]] on long-term capital gain. Both shareholders work in the business.</p>
@t
h| | Asset sale | Stock sale
r| Ordinary income | [[ord]] | \u2013
r| Long-term capital gain | [[capg]] | [[sg]]
r| Tax on ordinary income | [[to]] | \u2013
r| Tax on capital gain | [[tcg]] | [[ts]]
t| Total federal tax | [[ta]] | [[ts]]
t| Price less federal tax | [[na]] | [[ns]]
@end
<p>In a stock sale the buyer pays the same [[price]] for the shares, and the trade payables stay in the company. The shareholders&rsquo; basis in their stock is [[sb]], which is the tax basis of the assets above, [[bt~d]], less the payables of [[liab]]. The gain is [[sg]]. That is the same total as in the asset sale, as one would expect with an S corporation whose shareholders have been there from the start. Only its character changes. The asset sale costs them [[dt]] more in tax.</p>
<h2>3. What it would take to make them whole</h2>
<p>If the buyer raises the price to cover the extra tax, the increase is itself taxed. Any increase would be added to goodwill, so the rate is [[rc]]. The gross-up is therefore [[dt]] divided by one minus [[rc]], or [[gu]], bringing the price to [[np]].</p>
<h2>4. What the buyer gains from buying assets</h2>
<p>A buyer of stock takes the company&rsquo;s old tax basis. A buyer of assets starts afresh and can deduct what it pays. We calculated two benefits, before any gross-up, assuming the buyer pays tax at a combined [[bt_]] and discounts at [[dr]].</p>
<p><b>Intangibles.</b> Classes VI and VII total [[intan]]. They are written off evenly over [[yrs]] years, or [[am]] a year, which saves [[sav]] a year in tax. At [[dr]], a dollar a year for [[yrs]] years is worth [[af]] today,<sup>1</sup> so the savings are worth [[pvi]].</p>
<p><b>Equipment.</b> The buyer&rsquo;s basis is higher than the seller&rsquo;s by the [[g5~d]] of gain in Class V. We assumed that the buyer deducts all of it in the first year, saving [[sve]], or [[pve]] when discounted for one year. We ignored the small step-up on paint and parts.</p>
""" + F)
d.page(H + """
@t
h| Present value to the buyer | $
r| Write-off of intangibles | [[pvi~n]]
r| Write-off of equipment | [[pve~n]]
t| Benefit of an asset purchase | [[ben~n]]
r| Gross-up paid to the shareholders | [[gu~-n]]
t| Net benefit after gross-up | [[netb~n]]
@end
<h2>5. Our view</h2>
<p>There is room for a deal. The benefit to the buyer, [[ben]], is about three times what the shareholders need in order to be no worse off. Even after paying the full gross-up, the buyer keeps [[netb]]. We suggest that the shareholders agree to sell assets and ask for the gross-up, and perhaps a share of the rest.</p>
<p>Two cautions. First, an asset sale means moving three shop leases, the insurer agreements and the paint supplier contract into the buyer&rsquo;s name, and each needs consent. Second, the split between equipment and goodwill matters to both sides and pulls in opposite directions: the buyer would like more in equipment, the sellers less. They must report the same allocation on Form 8594, so it should be written into the agreement.</p>
<p>If the buyer turns out to be a corporation, an election under section 338(h)(10) could give much the same tax result as an asset sale while leaving contracts in place. All shareholders would have to join in it. We can work through the numbers if there is interest.</p>
<h2>6. What we have not done</h2>
<p>We relied on the equipment appraisal and on the 2025 draft tax depreciation schedule. We did not value the insurer relationships; the buyer&rsquo;s adviser put forward the figure, and we think it is within reason. The covenant amount was negotiated.</p>
<p><sup>1</sup> The annuity factor assumes payments at the end of each year and is rounded to four decimals. Dollar amounts elsewhere are rounded to the nearest dollar and may differ by a dollar when added.</p>
""" + F)
D10 = d

# ------------------------------------------------------------------ 11
d = Doc("11", "gaskell-ridge-lender-summary", "Gaskell Ridge Machine Works, Inc. - Credit summary", css="""
body { font: 9.6pt/1.4 'Lucida Grande', 'Lucida Sans Unicode', Tahoma, sans-serif; color: #222; }
h1 { font-size: 14pt; margin: 0; background: #2f3e46; color: #fff; padding: 7pt 10pt; }
.strip { display: flex; background: #cad2c5; padding: 7pt 10pt; margin-bottom: 10pt; font-size: 8.8pt; } .strip div { flex: 1; } .strip b { display: block; font-size: 11pt; }
h2 { font-size: 10.4pt; margin: 11pt 0 4pt; text-transform: uppercase; color: #2f3e46; }
p { margin: 0 0 6pt; }
table { font-size: 8.7pt; margin: 3pt 0 7pt; border: 1px solid #84a98c; } caption { text-align: left; font-size: 8pt; padding: 0 0 2pt; color: #52796f; }
th { background: #84a98c; color: #fff; padding: 3pt 5pt; font-weight: normal; } td { padding: 2.6pt 5pt; }
tr.t td { font-weight: bold; border-top: 1px solid #84a98c; }
ul { margin: 0 0 6pt 15pt; padding: 0; } .foot { font-size: 7.8pt; color: #666; }
""")
d.define("""
rev[23,24,25] k = 17940000 ; 19260000 ; 20730000
eb[23,24,25] k = 2640000 ; 2910000 ; 3180000
mg[23,24,25] p1 = eb@/rev@
cx25 k = 510000
tx25 k = 420000
av k = eb25-cx25-tx25
tl d = 6800000
rate p2 = 0.0775
mo i = 84
pm d = pmt(tl,rate/12,mo)
an k = pm*12
rv d = 1500000
drw d = 600000
rvr p2 = 0.085
rvi k = drw*rvr
eqn d = 1140000
eqs k = 386000
ds k = an+rvi+eqs
fccr x2 = av/ds
cmin x2 = 1.20
debt d = tl+drw+eqn
lev x2 = debt/eb25
senl x2 = tl/eb25
lmax x2 = 3.25
need k = cmin*ds+cx25+tx25
cush p1 = 1-need/eb25
arg k = 3420000
ari k = 410000
are k = arg-ari
inv k = 2760000
eqp k = 3600000
re k = 2300000
a1 p0 = 0.85
a2 p0 = 0.50
a3 p0 = 0.80
a4 p0 = 0.75
l1 k = are*a1
l2 k = inv*a2
l3 k = eqp*a3
l4 k = re*a4
lt k = l1+l2+l3+l4
expo d = tl+rv+eqn
cc p0 = lt/expo
cc2 p0 = lt/debt
bb k = l1+l2
pp d = 10600000
pref d = 1500000
eqc d = pp-tl-pref
eqcp p1 = eqc/pp
top3 p0 = 0.44
""")
F = '<div class="foot">Kettle Moraine Commerce Bank \u2013 Commercial Lending \u2013 internal use. Page {{p}} of {{np}}</div>'.replace("Kettle Moraine Commerce Bank", "Drumlin Prairie Bank")
d.page("""
<h1>Credit summary: Gaskell Ridge Machine Works, Inc.</h1>
<div class="strip"><div>Term loan requested<b>[[tl]]</b></div><div>Revolver requested<b>[[rv]]</b></div><div>Coverage, FY25<b>[[fccr]]</b></div><div>Total leverage, FY25<b>[[lev]]</b></div></div>
<h2>Request</h2>
<p>The plant manager and the sales director of Gaskell Ridge, a precision machine shop in Waukesha County, Wisconsin, wish to buy the company from its retiring owner for [[pp]]. They ask us for a term loan of [[tl]] and a revolver of [[rv]], of which [[drw]] would be drawn at closing for working capital. The owner would take [[pref]] of the price in preferred shares, on which nothing is payable while our loan is outstanding. The buyers would put in the other [[eqc]], or [[eqcp]] of the price, from savings and family money. An equipment note of [[eqn]] held by another lender stays in place.</p>
<h2>Business</h2>
<p>Gaskell Ridge makes shafts, housings and valve bodies to customers&rsquo; drawings. It has 88 employees and runs two shifts. Three customers account for [[top3]] of sales; all three have bought for more than ten years, but none has a long-term contract.</p>
<h2>Results</h2>
@t; p=23,24,25
c| Fiscal years ended March 31, $ in thousands
h| | FY23 | FY24 | FY25
r| Sales | *rev
r| EBITDA, adjusted | *eb
r| Margin | *mg
@end
<p>Adjustments are limited to the owner&rsquo;s salary above that of the incoming manager. Statements are reviewed, not audited. FY25 ended on March 31, 2025. The company has given us monthly results since then, and they are running slightly ahead of the prior year, but we have not used them in the ratios.</p>
<h2>Recommendation</h2>
<p>Approve, subject to the covenants on page 3 and a key-person life policy on the plant manager. Coverage is adequate rather than generous, and collateral is thin.</p>
""" + F)
d.page("""
<h2>Debt service coverage</h2>
<p>The term loan bears a fixed [[rate]] and is repaid over [[mo]] equal monthly payments of [[pm]], covering principal and interest. Revolver interest is estimated at [[rvr]] on the [[drw]] drawn at closing.</p>
@t
c| Based on FY25, $ in thousands
h| | Amount
r| Adjusted EBITDA | [[eb25]]
r| Capital expenditures not financed | [[cx25~-k]]
r| Income taxes paid | [[tx25~-k]]
t| Cash available for debt service | [[av]]
r| Term loan, twelve payments | [[an]]
r| Revolver interest | [[rvi]]
r| Existing equipment note, principal and interest | [[eqs]]
t| Total debt service | [[ds]]
t| Fixed charge coverage | [[fccr]]
@end
<p>The minimum we would set is [[cmin]]. At that level, with the same capital spending, taxes and debt service, the company would need EBITDA of [[need~dk]] thousand. EBITDA could therefore fall by [[cush]] from FY25 before the covenant was broken.</p>
<h2>Leverage</h2>
<p>Debt at closing would be [[debt]]: the term loan, the drawn part of the revolver and the equipment note. That is [[lev]] FY25 EBITDA. The term loan alone is [[senl]]. The undrawn part of the revolver is not counted here, but it is counted in the collateral test on page 3, where we assume full use.</p>
""" + F)
d.page("""
<h2>Collateral</h2>
@t
c| $ in thousands. Receivables and inventory at March 31, 2025; equipment at orderly liquidation value; building at appraised value
h| | Value | Advance rate | Lending value
r| Receivables, gross | [[arg]] | |
r| Less over 90 days and foreign | [[ari~-k]] | |
r| Eligible receivables | [[are]] | [[a1]] | [[l1]]
r| Inventory | [[inv]] | [[a2]] | [[l2]]
r| Machinery and equipment | [[eqp]] | [[a3]] | [[l3]]
r| Building | [[re]] | [[a4]] | [[l4]]
t| Total lending value | | | [[lt]]
@end
<p>Total exposure, with the revolver fully drawn and the other lender&rsquo;s note included because it has first claim on four machines, is [[expo]]. Lending value is [[cc]] of that amount, so we would not be fully covered if the revolver were drawn to its limit. Against the debt expected at closing, [[debt]], lending value is [[cc2]]. The two figures are almost the same, which leaves no margin. Taken alone, receivables and inventory support [[bb~dk]] thousand of borrowing, well above the revolver limit.</p>
<p>Columns may not add due to rounding.</p>
<h2>Proposed covenants</h2>
<ul>
<li>Fixed charge coverage of at least [[cmin]], tested each quarter on the trailing twelve months</li>
<li>Total debt to EBITDA of no more than [[lmax]]</li>
<li>No distributions to owners other than for tax while the term loan is outstanding</li>
<li>Reviewed annual statements within 120 days and monthly receivables ageing</li>
</ul>
<h2>Main risks</h2>
<p><b>Customer concentration.</b> Losing any of the three main customers would put coverage at risk. The cushion of [[cush]] is smaller than the share of sales that these customers represent. <b>Change of leadership.</b> The owner has handled pricing personally for thirty years. A one-year consulting agreement is in the draft purchase contract. <b>Used machinery values.</b> Prices for five-axis machines have softened, and the appraisal should be refreshed if closing slips past June 2026.</p>
<h2>Strengths</h2>
<p>The buyers know the business, sales and margins have risen in both of the last two years, and the building gives us collateral that keeps its value better than the machines do.</p>
""" + F)
D11 = d

# ------------------------------------------------------------------ 12
d = Doc("12", "ondine-merle-earnout-schedule", "Schedule C - Earn-out, Ondine Merle Marketing inc.", css="""
body { font: 10.3pt/1.46 'Book Antiqua', Palatino, Georgia, serif; color: #000; }
h1 { text-align: center; font-size: 13pt; margin: 0; letter-spacing: 0.1em; } .s { text-align: center; margin: 2pt 0 12pt; }
h2 { font-size: 10.6pt; margin: 10pt 0 3pt; }
p { margin: 0 0 6pt; text-indent: -22pt; padding-left: 22pt; }
p.n { text-indent: 0; padding-left: 0; }
table { font-size: 9.3pt; margin: 4pt 0 8pt; } td, th { border: 1px solid #000; padding: 3pt 5pt; } th { font-weight: bold; }
tr.t td { font-weight: bold; } .foot { font-size: 8.6pt; text-align: center; }
""")
d.define("""
base d = 2150000
clo d = 5900000
tg[1,2,3] d = 2300000 ; 2480000 ; 2700000
thp p0 = 0.90
th[1,2,3] d = tg@*thp
mxp[1,2,3] d = 300000 ; 350000 ; 400000
mt d = tot(mxp{1-3})
hf p0 = 0.50
mnp[1,2,3] d = mxp@*hf
ctg d = tot(tg{1-3})
tot_ d = clo+mt
a[1,2,3] d = 2185000 ; 2531000 ; 2610000
at d = tot(a{1-3})
pa1 d = mnp1+(mxp1-mnp1)*(a1-th1)/(tg1-th1)
pa3 d = mnp3+(mxp3-mnp3)*(a3-th3)/(tg3-th3)
pa d = pa1+mxp2+pa3
b[1,2,3] d = 2050000 ; 2590000 ; 2880000
bs d = tot(b{1-3})
rb d = mxp2+mxp3
cu d = mt-rb
sop p0 = 0.25
so d = mt*sop
g3 p1 = cagr(base,tg3,3)
""")
F = '<div class="foot">Share Purchase Agreement \u2013 Schedule C \u2013 Page {{p}} of {{np}}</div>'
d.page("""
<h1>SCHEDULE C</h1><p class="s" style="text-indent:0;padding:0">Earn-out<br>Purchase of the shares of Ondine Merle Marketing inc., Sherbrooke, Quebec</p>
<h2>1. Purpose</h2>
<p class="n">The Purchaser pays [[clo]] at Closing under section 2.1 of the Agreement. The Vendors may earn further payments of up to [[mt]] over three years, for total consideration of up to [[tot_]]. Amounts are in Canadian dollars.</p>
<h2>2. Definitions</h2>
<p>2.1&ensp;&ldquo;Gross Profit&rdquo; means fees billed less media, printing and freelance costs, determined from the audited statements of the Company on the same basis as the Gross Profit of [[base]] for the twelve months ended January 31, 2026 (the &ldquo;Base Period&rdquo;).</p>
<p>2.2&ensp;&ldquo;Year 1&rdquo;, &ldquo;Year 2&rdquo; and &ldquo;Year 3&rdquo; mean the twelve-month periods beginning on February 1, 2026, 2027 and 2028.</p>
<p>2.3&ensp;The Target, Threshold and Maximum Payment for each Year are as follows. The Threshold is [[thp]] of the Target.</p>
@t; p=1,2,3
h| | Year 1 | Year 2 | Year 3
r| Target (Gross Profit) | *tg
r| Threshold (Gross Profit) | *th
r| Payment at Threshold | *mnp
r| Maximum Payment | *mxp
@end
<h2>3. Annual payment</h2>
<p>3.1&ensp;If Gross Profit for a Year is below the Threshold, no payment is due for that Year.</p>
<p>3.2&ensp;If Gross Profit equals the Threshold, the payment is [[hf]] of the Maximum Payment.</p>
<p>3.3&ensp;If Gross Profit is between the Threshold and the Target, the payment rises in a straight line from [[hf]] to the whole of the Maximum Payment.</p>
<p>3.4&ensp;If Gross Profit equals or exceeds the Target, the Maximum Payment is due. No more than the Maximum Payment is due for any Year, except under section 4.</p>
""" + F)
d.page("""
<h2>4. Catch-up</h2>
<p>4.1&ensp;If Gross Profit for Years 1, 2 and 3 together equals or exceeds the sum of the three Targets, being [[ctg]], the Purchaser will also pay the amount by which [[mt]] exceeds the annual payments already due.</p>
<h2>5. Time of payment</h2>
<p>5.1&ensp;Each annual payment is due 120 days after the end of the Year. A catch-up payment is due with the payment for Year 3. No interest accrues before the due date.</p>
<h2>6. Examples</h2>
<p>6.1&ensp;The examples below show how the formula works. They are not forecasts. If an example and the text differ, the text governs.</p>
<p>6.2&ensp;<i>Example One: mixed results, no catch-up.</i></p>
@t
h| | Year 1 | Year 2 | Year 3 | Total
r| Gross Profit | [[a1]] | [[a2]] | [[a3]] | [[at]]
r| Position | between Threshold and Target | above Target | between Threshold and Target | below [[ctg]]
t| Payment | [[pa1]] | [[mxp2]] | [[pa3]] | [[pa]]
@end
<p class="n">In Year 1, Gross Profit is halfway between the Threshold of [[th1]] and the Target of [[tg1]], so the payment is halfway between [[mnp1]] and [[mxp1]]. In Year 3 it is two-thirds of the way. The good result in Year 2 does not help the other Years, since total Gross Profit falls short of the sum of the Targets.</p>
<p>6.3&ensp;<i>Example Two: weak start, catch-up earned.</i></p>
@t
h| | Year 1 | Year 2 | Year 3 | Total
r| Gross Profit | [[b1]] | [[b2]] | [[b3]] | [[bs]]
r| Position | below Threshold | above Target | above Target | above [[ctg]]
r| Annual payment | nil | [[mxp2]] | [[mxp3]] | [[rb]]
r| Catch-up payment | | | [[cu]] | [[cu]]
t| Total payable | | | | [[mt]]
@end
<p class="n">The catch-up equals the Maximum Payment for Year 1 only because Year 1 was the only Year missed.</p>
""" + F)
d.page("""
<h2>7. Conduct of the business</h2>
<p>7.1&ensp;Until the end of Year 3 the Purchaser will keep separate books for the Company, will not move clients of the Company to another business it controls, and will not charge the Company management fees that reduce Gross Profit.</p>
<p>7.2&ensp;If the Purchaser sells the Company before the end of Year 3, all Maximum Payments for Years not yet completed become due.</p>
<h2>8. Set-off</h2>
<p>8.1&ensp;The Purchaser may set off agreed or adjudicated indemnity claims against payments under this Schedule, up to [[so]] in total, being [[sop]] of the sum of the Maximum Payments.</p>
<h2>9. Statement and disputes</h2>
<p>9.1&ensp;The Purchaser will deliver a statement of Gross Profit within 90 days after the end of each Year. The Vendors have 30 days to object. A dispute that is not settled within a further 30 days goes to an independent accountant, whose decision is final, and the due date is extended until the decision is given.</p>
<h2>10. Acknowledgement</h2>
<p>10.1&ensp;The Vendors acknowledge that the Target for Year 3 assumes growth in Gross Profit of [[g3]] a year, compounded, from the Base Period, and that the Purchaser has given no assurance that it will be reached.</p>
""" + F)
D12 = d
DOCS = [D10, D11, D12]
