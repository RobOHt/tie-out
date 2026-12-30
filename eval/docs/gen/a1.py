from core import Doc, rep

# ------------------------------------------------------------------ 01
d = Doc("01", "quillfen-valuation-report", "Quillfen Mechanical Ltd. - Estimate of Fair Market Value", css="""
body { font: 10.6pt/1.5 Georgia, 'Times New Roman', serif; color: #1d1d1d; }
h1 { font-size: 20pt; font-weight: normal; margin: 0 0 4pt; }
h2 { font-size: 13pt; margin: 16pt 0 6pt; border-bottom: 1px solid #777; padding-bottom: 2pt; }
h3 { font-size: 11pt; font-style: italic; margin: 12pt 0 4pt; }
p { margin: 0 0 8pt; text-align: justify; }
table { margin: 6pt 0 10pt; font-size: 9.6pt; }
th { border-bottom: 1px solid #000; font-weight: bold; padding: 3pt 4pt; }
td { padding: 2.5pt 4pt; }
tr.t td { border-top: 1px solid #000; font-weight: bold; }
tr.s td { font-style: italic; padding-top: 7pt; }
.foot { font-size: 8.5pt; color: #555; border-top: 1px solid #bbb; display: flex; justify-content: space-between; }
.note { font-size: 8.8pt; line-height: 1.35; color: #333; }
.box { border: 1px solid #000; padding: 10pt 14pt; margin: 12pt 0; }
""")
d.define("""
rev[23,24,25] n = 6731900 ; 7268300 ; 7915600
cos[23,24,25] n = 6038600 ; 6465600 ; 6964000
eb[23,24,25] n = rev@-cos@
xs[23,24,25] n = 85000 ; 92000 ; 100000
fam[23,24,25] n = 38000 ; 39500 ; 41000
leg24 n = 64200
rent[23,24,25] -n = 30000
ae23 n = eb23+xs23+fam23-rent23
ae24 n = eb24+xs24+fam24+leg24-rent24
ae25 n = eb25+xs25+fam25-rent25
sal25 d = 265000
mkt25 d = 165000
am25 p1 = ae25/rev25
g25 p1 = rev25/rev24-1
w[23,24,25] i = 1 ; 2 ; 3
wa d = sp(w{23-25},ae{23-25})/tot(w{23-25})
sel d = 985000
mult x1 = 4.5
ev d = sel*mult
term d = 612000
eq d = 287400
debt d = term+eq
cash d = 326700
land d = 240000
eqv d = ev-debt+cash+land
concl d = 4100000
rf p1 = 0.034
erp p1 = 0.055
size p1 = 0.045
spec p1 = 0.080
ke p1 = rf+erp+size+spec
kd p1 = 0.072
tg p1 = 0.265
kda p1 = kd*(1-tg)
we p0 = 0.80
wd p0 = 1-we
wacc p1 = we*ke+wd*kda
wsel p1 = 0.18
g p1 = 0.02
cap p1 = wsel-g
lim d = 500000
ts p1 = 0.122
tx1 d = lim*ts
rest d = sel-lim
tx2 d = rest*tg
atx d = sel-tx1-tx2
capex d = 105000
cf d = atx-capex
cfg d = cf*(1+g)
evc d = cfg/cap
gap p1 = 1-evc/ev
nta d = 1486300
gw d = eqv-nta
""")
deals = [("Mechanical contractor, Ontario", "2023"), ("Residential HVAC service, Alberta", "2023"),
         ("Plumbing and heating, Nova Scotia", "2024"),
         ("HVAC installer, Michigan", "2024"), ("Building controls and HVAC, Quebec", "2025"),
         ("Residential HVAC service, Ohio", "2025")]
d.define("""
dv[1-6] mn2 = 2660000 ; 5140000 ; 2150000 ; 6320000 ; 7480000 ; 4350000
de[1-6] mn2 = 700000 ; 1070000 ; 580000 ; 1240000 ; 1360000 ; 980000
dm[1-6] x1 = dv@/de@
dmed x1 = med(dm{1-6})
dlo x1 = mn(dm{1-6})
dhi x1 = mx(dm{1-6})
""")
F = '<div class="foot"><span>Quillfen Mechanical Ltd. \u2013 Valuation as at December 31, 2025</span><span>Page {{p}} of {{np}}</span></div>'
d.page("""
<p style="margin-top:30pt">March 14, 2026</p>
<p>The Shareholders<br>Quillfen Mechanical Ltd.<br>Kitchener, Ontario</p>
<h1 style="margin-top:22pt">Estimate Valuation Report</h1>
<p>We were asked for our estimate of the fair market value of all the issued shares of Quillfen Mechanical Ltd. (&ldquo;Quillfen&rdquo; or the &ldquo;Company&rdquo;) as at December 31, 2025. The shareholders intend to use this report in planning the sale of the Company to two senior employees. It should not be relied on for any other purpose. All amounts are in Canadian dollars.</p>
<div class="box"><p style="margin:0">Based on the scope of our review and the assumptions set out in this report, we estimate the fair market value of all the issued shares of the Company at December 31, 2025 to be approximately <b>[[concl]]</b>.</p></div>
<p>The conclusion rests on the capitalization of maintainable EBITDA. We took maintainable EBITDA of [[sel]], applied a multiple of [[mult]], and adjusted the resulting enterprise value of [[ev]] for debt, cash and a redundant parcel of land. The result, [[eqv]], was rounded to the nearest hundred thousand dollars. A capitalized cash flow calculation, prepared as a test of reasonableness, gave an enterprise value within [[gap]] of the primary method.</p>
<p>Fair market value means the highest price available in an open and unrestricted market between informed, prudent parties acting at arm&rsquo;s length and under no compulsion to transact, expressed in cash. We have not considered whether a special-interest purchaser would pay more.</p>
<p>We are independent of the Company and its shareholders, and our fee does not depend on the conclusion reached.</p>
<p style="margin-top:18pt">Yours truly,<br><i>Ostrander Pell Valuations Inc.</i></p>
""" + F)
d.page("""
<h2>1. The Company</h2>
<p>Quillfen installs and maintains heating, ventilation and air-conditioning systems for light commercial buildings, schools and multi-unit residences within about an hour of Kitchener. It was founded in 1998, has two shareholders, and rents its shop from a company one of them controls. Service and maintenance contracts have been the faster-growing part of the business; new construction work is tendered and is more exposed to the building cycle.</p>
<h2>2. Financial results</h2>
<p>The table is drawn from the Company&rsquo;s financial statements, which were subject to a review engagement in each year. EBITDA means earnings before interest, income taxes, depreciation and amortization. Costs are shown before depreciation and amortization.</p>
@t fin; p=23,24,25
h| Years ended December 31 ($) | 2023 | 2024 | 2025
r| Revenue | *rev
r| Cost of sales and operating expenses | *cos~-n
t| EBITDA, as reported | *eb
s| Normalizing adjustments
r| Owner remuneration above market (a) | *xs
r| Wages to a family member not active in the business (b) | *fam
r| Legal costs, settled contract dispute (c) | \u2013 | [[leg24]] | \u2013
r| Shop rent below market (d) | *rent
t| Normalized EBITDA | *ae
@end
<p class="note">(a) In 2025 the two owners drew combined salaries of [[sal25]]. We estimate that hiring a general manager to do the same work would cost [[mkt25]]. The difference is added back. The same comparison was made for the earlier years.<br>(b) The position will not be replaced.<br>(c) Non-recurring. The dispute was settled in August 2024.<br>(d) The Company pays its landlord less than an arm&rsquo;s length tenant would, so the adjustment lowers EBITDA.</p>
<p>Revenue rose [[g25]] in 2025. Normalized EBITDA was [[am25]] of revenue in that year. We note that reported and normalized EBITDA answer different questions: the first is what the financial statements show, the second is what a purchaser paying market wages and market rent would have earned.</p>
""" + F)
d.page("""
<h2>3. Maintainable EBITDA</h2>
<p>Earnings have grown steadily and we see no reason why a purchaser would look back beyond three years. We weighted the three years [[w23]], [[w24]] and [[w25]], giving most weight to 2025. The weighted average of normalized EBITDA is [[wa]]. We selected [[sel]], the same amount to the nearest thousand dollars.</p>
<h2>4. Selection of the multiple</h2>
<p>Six transactions involving businesses broadly like the Company were identified from subscription databases. The multiples were calculated from the enterprise values and EBITDA shown.</p>
@t fin; l=2
h| Target | Year | Enterprise value ($ millions) | EBITDA ($ millions) | EV / EBITDA
""" + rep("r| ^1 | ^2 | [[dv@]] | [[de@]] | [[dm@]]", deals) + """
t| Median | | | | [[dmed]]
@end
<p>The multiples run from [[dlo]] to [[dhi]] with a median of [[dmed]]. The larger targets sold at the higher multiples. Quillfen would sit near the middle of the group by EBITDA, and it has a loyal service base, but it also depends on two owners who will leave. On balance we placed it slightly below the median and selected [[mult]]. This is a matter of judgement and is not the output of a formula.</p>
""" + F)
d.page("""
<h2>5. Enterprise value to equity value</h2>
@t fin
h| | $
r| Maintainable EBITDA | [[sel~n]]
r| Multiple | [[mult]]
t| Enterprise value | [[ev~n]]
r| Less: bank term loan | [[term~-n]]
r| Less: equipment loans | [[eq~-n]]
r| Cash | [[cash~n]]
r| Redundant asset: vacant lot, at appraised value | [[land~n]]
t| Fair market value of all issued shares, before rounding | [[eqv~n]]
r| Rounded to | [[concl~n]]
@end
<p>Total interest-bearing debt was [[debt]]. Working capital at the valuation date was in line with the monthly average for the year, and no adjustment was made for it.</p>
<h2>6. Test of reasonableness: capitalized cash flow</h2>
<h3>Rate of return</h3>
<p>We built the cost of equity from a risk-free rate of [[rf]], an equity risk premium of [[erp]], a size premium of [[size]] and a company-specific premium of [[spec]], for a total of [[ke]]. The specific premium reflects reliance on the owners and on tendered work. Debt was priced at [[kd]] before tax, or [[kda]] after tax at the general corporate rate of [[tg]]. With [[we]] equity and [[wd]] debt, the weighted average cost of capital works out to [[wacc]]. We used [[wsel]]. Deducting long-term growth of [[g]] leaves a capitalization rate of [[cap]].</p>
""" + F)
d.page("""
<h3>Cash flow</h3>
@t fin
h| | $
r| Maintainable EBITDA | [[sel~n]]
r| Income tax on the first [[lim]] at [[ts]] | [[tx1~-n]]
r| Income tax on the remaining [[rest]] at [[tg]] | [[tx2~-n]]
t| After-tax cash flow before reinvestment | [[atx~n]]
r| Sustaining capital expenditures, net of tax shield | [[capex~-n]]
t| Maintainable after-tax cash flow | [[cf~n]]
r| Increased by one year of growth at [[g]] | [[cfg~n]]
t| Capitalized at [[cap]] | [[evc~n]]
@end
<p>For simplicity, tax was calculated on EBITDA and the benefit of capital cost allowance is reflected in the net reinvestment figure. The resulting enterprise value is [[gap]] lower than the one reached under the primary method. We regard the two as consistent.</p>
<h2>7. Goodwill</h2>
<p>The Company&rsquo;s net tangible assets at fair value, including the vacant lot and net of all debt, were [[nta]]. The equity value before rounding therefore implies goodwill of [[gw]]. In our experience goodwill of that order is supportable for a contractor with recurring maintenance revenue.</p>
<h2>8. Restrictions</h2>
<p>This is an estimate valuation report, which involves less work than a comprehensive report. We relied on information supplied by management and did not audit it. We reserve the right, but are under no obligation, to revise our conclusion if facts existing at the valuation date come to our attention later.</p>
""" + F)
D01 = d

# ------------------------------------------------------------------ 02
d = Doc("02", "brindlecrust-cim-financials", "Brindlecrust Baking Co. - Confidential Information Memorandum, Section 5", css="""
body { font: 10pt/1.45 Arial, Helvetica, sans-serif; color: #222; }
h1 { background: #6b2f12; color: #fff; font-size: 15pt; padding: 8pt 12pt; margin: 0 0 12pt; }
h2 { color: #6b2f12; font-size: 12pt; margin: 14pt 0 5pt; }
p { margin: 0 0 8pt; }
table { font-size: 9pt; margin: 4pt 0 8pt; }
caption { text-align: left; font-weight: bold; padding: 3pt 0; }
th { background: #f0e4da; padding: 4pt 5pt; }
td { padding: 3pt 5pt; border-bottom: 1px solid #eadfd6; }
tr.t td { font-weight: bold; background: #faf5f0; }
tr.i td { font-style: italic; color: #555; }
.foot { font-size: 8pt; color: #777; text-align: center; }
small { font-size: 8pt; color: #555; display: block; margin-bottom: 8pt; }
ul { margin: 0 0 8pt 16pt; padding: 0; }
""")
d.define("""
pl[22-25] k = 6204380 ; 6891270 ; 7538640 ; 8127910
fs[22-25] k = 4418760 ; 4702540 ; 5061330 ; 5489450
cp[22-25] k = 1987620 ; 2210470 ; 2706290 ; 3214680
rs[22-25] k = 1102440 ; 1058310 ; 1021470 ; 987360
rev[22-25] k = pl@+fs@+cp@+rs@
gr[23-25] p1 = rev@/rev#-1
mpl25 p1 = pl25/rev25
mfs25 p1 = fs25/rev25
mcp25 p1 = cp25/rev25
mrs25 p1 = rs25/rev25
mix p1 = mpl25+mfs25+mcp25+mrs25
cag p1 = cagr(rev22,rev25,3)
cpc p1 = cagr(cp22,cp25,3)
cogs[23-25] k = 10328410 ; 11217360 ; 12103570
gp[23-25] k = rev@-cogs@
gm[23-25] p1 = gp@/rev@
sga[23-25] k = 2814630 ; 3022180 ; 3241740
eb[23-25] k = gp@-sga@
own[23-25] k = 210000 ; 210000 ; 225000
rec25 k = 138460
mov24 k = 96720
ae23 k = eb23+own23
ae24 k = eb24+own24+mov24
ae25 k = eb25+own25+rec25
am[23-25] p1 = ae@/rev@
cx[23-25] k = 418200 ; 903700 ; 462900
cxlo mm1 = 400000
cxhi mm1 = 500000
oth p0 = 0.11
ncu i = 214
q26 k = 4683250
q25 k = 4391730
ltm k = rev25+q26-q25
qe26 k = 702480
qe25 k = 641390
lae k = ae25+qe26-qe25
c[1-5] k = 2941300 ; 1886540 ; 1412870 ; 1033920 ; 812660
cs[1-5] p1 = c@/rev25
ct k = tot(c{1-5})
cts p1 = ct/rev25
""")
F = '<div class="foot">Strictly confidential \u2022 Brindlecrust Baking Co. \u2022 5-{{p}}</div>'
d.page("""
<h1>5. Financial Information</h1>
<p>Brindlecrust Baking Co. (&ldquo;Brindlecrust&rdquo;) operates one plant in Mansfield, Ohio, and closes its books on September 30. Fiscal 2025 (&ldquo;FY2025&rdquo;) is the year ended September 30, 2025. Unless we say otherwise, amounts are in thousands of US dollars and years are fiscal years. Figures come from audited statements for FY2023 to FY2025 and reviewed statements for FY2022.</p>
<h2>Highlights</h2>
<ul>
<li>Net sales of [[rev25~m1]] in FY2025, up [[gr25]] on the year before</li>
<li>Net sales growth of [[cag]] a year, compounded, between FY2022 and FY2025</li>
<li>Co-packing, the fastest-growing channel, has compounded at [[cpc]] a year over the same period</li>
<li>Adjusted EBITDA of [[ae25~m2]] in FY2025, a margin of [[am25]]</li>
<li>Net sales of [[ltm~m1]] in the twelve months to December 31, 2025</li>
</ul>
<h2>Net sales by channel</h2>
@t fin; p=22,23,24,25
c| Net sales by channel (in thousands)
h| Fiscal year ended September 30 | 2022 | 2023 | 2024 | 2025 | FY2025 mix
r| Private label grocery | *pl | [[mpl25]]
r| Foodservice | *fs | [[mfs25]]
r| Co-packing | *cp | [[mcp25]]
r| Outlet stores and other | *rs | [[mrs25]]
t| Net sales | *rev | [[mix]]
i| Growth | \u2013 | *gr:23,24,25 |
@end
<small>Amounts are rounded to the nearest thousand from the underlying dollar balances. Totals, growth rates and mix are calculated before rounding, so columns may not add due to rounding.</small>
<p>Private label remains the largest channel. Brindlecrust supplies bread, rolls and sweet goods to regional grocers under the grocers&rsquo; own names. Foodservice covers distributors, school boards and two hospital groups. The outlet stores are a legacy activity: one of three closed in FY2023, and the remaining two are run mainly to move surplus product, which is why that line has declined every year.</p>
""" + F)
d.page("""
<h1>5. Financial Information (continued)</h1>
<h2>Earnings</h2>
@t fin; p=23,24,25
c| Summary income statement and Adjusted EBITDA (in thousands)
h| Fiscal year ended September 30 | 2023 | 2024 | 2025
r| Net sales | *rev
r| Cost of goods sold, excluding depreciation | *cogs~-k
t| Gross profit | *gp
i| Gross margin | *gm
r| Selling, general and administrative, excluding depreciation | *sga~-k
t| Reported EBITDA | *eb
r| Owner compensation above replacement cost | *own
r| Oven line relocation | \u2013 | [[mov24]] | \u2013
r| Voluntary product recall, net of insurance | \u2013 | \u2013 | [[rec25]]
t| Adjusted EBITDA | *ae
i| Adjusted EBITDA margin | *am
@end
<small>May not add due to rounding.</small>
<p>Gross margin improved in both years. Flour and shortening costs eased during the period, and the higher-margin co-packing work absorbed more of the plant&rsquo;s fixed labor. Management does not expect ingredient costs to keep falling and has not assumed so in its budget.</p>
<p>Readers will notice two EBITDA figures for each year. Reported EBITDA, [[eb25~dk]] thousand in FY2025, agrees with the audited statements. Adjusted EBITDA, [[ae25~dk]] thousand, adds back costs that a new owner would not bear. The recall in FY2025 concerned a single lot with undeclared sesame; it was completed in eleven weeks and no customer was lost.</p>
<h2>Capital spending</h2>
<p>Capital expenditures were [[cx23~K]] in FY2023, [[cx24~K]] in FY2024 and [[cx25~K]] in FY2025. FY2024 includes the new spiral freezer. Excluding projects of that kind, the plant needs between [[cxlo]] and [[cxhi]] a year.</p>
""" + F)
d.page("""
<h1>5. Financial Information (continued)</h1>
<h2>Customers</h2>
<p>Brindlecrust sold to [[ncu]] customers in FY2025. The five largest are shown below. The table does not list the others, and so does not add to total net sales.</p>
@t fin; l=2
c| Five largest customers, FY2025 (in thousands)
h| Customer | Channel | Net sales | Share of net sales
""" + rep("r| Customer ^1 | ^2 | [[c@]] | [[cs@]]", [("A", "Private label"), ("B", "Private label"), ("C", "Co-packing"), ("D", "Foodservice"), ("E", "Co-packing")]) + """
t| Five largest | | [[ct]] | [[cts]]
@end
<p>Customer A has bought from Brindlecrust since 2009 under a supply agreement that renews each January. No other customer accounted for more than [[oth]] of net sales.</p>
<h2>Results since year end</h2>
<p>The first quarter of fiscal 2026 ended on December 31, 2025. Net sales were [[q26~dk]] thousand against [[q25~dk]] thousand in the same quarter a year earlier. The quarter is normally the strongest because of holiday baking.</p>
@t fin
c| Twelve months ended December 31, 2025 (in thousands, unaudited)
h| | Net sales | Adjusted EBITDA
r| Fiscal year ended September 30, 2025 | [[rev25]] | [[ae25]]
r| Add: quarter ended December 31, 2025 | [[q26]] | [[qe26]]
r| Less: quarter ended December 31, 2024 | [[q25~-k]] | [[qe25~-k]]
t| Twelve months ended December 31, 2025 | [[ltm]] | [[lae]]
@end
<p>These figures are also rounded from dollar balances and may not add due to rounding. They coincide with calendar 2025. They should not be confused with FY2025, which ended three months earlier.</p>
<h2>Basis of preparation</h2>
<p>This section was prepared by management with the help of its adviser, Coldwater Lisle Partners. It is not an offer. Interested parties should make their own enquiries and will be given access to the audited statements at the next stage.</p>
""" + F)
D02 = d

# ------------------------------------------------------------------ 03
d = Doc("03", "project-lantern-teaser", "Project Lantern", css="""
body { font: 9.6pt/1.42 'Trebuchet MS', Verdana, sans-serif; color: #17323a; }
.bar { background: #0f5563; color: #fff; padding: 14pt 16pt; }
.bar h1 { margin: 0; font-size: 22pt; } .bar p { margin: 3pt 0 0; font-size: 11pt; }
.cols { display: flex; gap: 18pt; margin-top: 14pt; }
.main { flex: 1.6; } .side { flex: 1; background: #e6f0f2; padding: 10pt 12pt; }
h2 { font-size: 11pt; text-transform: uppercase; letter-spacing: 0.06em; color: #0f5563; margin: 0 0 5pt; }
.main h2 { margin-top: 10pt; }
.kpi { margin: 0 0 9pt; } .kpi b { font-size: 16pt; display: block; line-height: 1.1; }
p { margin: 0 0 7pt; } table { font-size: 9pt; margin: 4pt 0 6pt; }
th { border-bottom: 2px solid #0f5563; padding: 3pt; } td { padding: 3pt; border-bottom: 1px dotted #8fb2ba; }
tr.t td { font-weight: bold; }
.foot { font-size: 7.6pt; color: #56727a; }
""")
d.define("""
rev[23,24,25] dk = 5318000 ; 5742000 ; 6287000
ae[23,24,25] dk = 893000 ; 1022000 ; 1196000
m[23,24,25] p0 = ae@/rev@
g[24,25] p1 = rev@/rev#-1
cag p1 = cagr(rev23,rev25,2)
units n = 38400
avgp d = rev25/units
dig p0 = 0.58
digr m1 = dig*rev25
t5 p0 = 0.05
staff i = 47
rpe dK = 0
""".replace("rpe dK = 0", "rpe K = rev25/staff") + """
cli i = 312
new i = 41
lost i = 17
net i = new-lost
cx d = 164000
cxp p1 = cx/rev25
top p0 = 0.23
""")
d.page("""
<div class="bar"><h1>Project Lantern</h1><p>Full-service dental laboratory, US Southwest</p></div>
<div class="cols"><div class="main">
<h2>The business</h2>
<p>Lantern makes crowns, bridges, implant restorations and removable dentures for general dentists and specialists. It shipped [[units]] units in 2025 at an average of [[avgp]] each. Digital cases, received as scans rather than impressions, made up [[dig]] of 2025 sales, or about [[digr]].</p>
<h2>Financial summary</h2>
@t fin; p=23,24,25
h| Calendar year, $ in thousands | 2023 | 2024 | 2025
r| Net sales | *rev
r| Growth | n/a | *g:24,25
t| Adjusted EBITDA | *ae
r| Margin | *m
@end
<p>Sales have grown [[cag]] a year since 2023 with no acquisitions. Margin gains came from in-house milling, which replaced work once sent to outside labs.</p>
<h2>Why it is attractive</h2>
<p><b>Sticky accounts.</b> Lantern served [[cli]] practices at the end of 2025. It won [[new]] during the year and lost [[lost]], a net gain of [[net]].</p>
<p><b>Spread of customers.</b> The ten largest accounts bring in [[top]] of net sales. None is above [[t5]].</p>
<p><b>Light capital needs.</b> Capital spending was [[cx]] in 2025, or [[cxp]] of net sales. The milling center has room for a second shift.</p>
<h2>The transaction</h2>
<p>The founder wishes to sell all of the company and will stay for up to eighteen months. A minority reinvestment would be considered. No price guidance is being given at this stage.</p>
</div><div class="side">
<h2>At a glance</h2>
<p class="kpi"><b>[[rev25~m1]]</b>2025 net sales</p>
<p class="kpi"><b>[[ae25~m1]]</b>2025 adjusted EBITDA</p>
<p class="kpi"><b>[[m25]]</b>adjusted EBITDA margin</p>
<p class="kpi"><b>[[staff]]</b>full-time employees</p>
<p class="kpi"><b>[[rpe]]</b>net sales per employee</p>
<p class="kpi"><b>[[cli]]</b>dental practices served</p>
<h2 style="margin-top:14pt">Next steps</h2>
<p>Parties that sign a confidentiality agreement will receive a full information memorandum. First-round indications are due on May 8, 2026.</p>
<p>Contact:<br>Fairlamb Oates Advisory<br>Phoenix, Arizona</p>
</div></div>
<div class="foot">Adjusted EBITDA excludes the founder&rsquo;s salary above market and one-time software conversion costs. Based on unaudited management accounts. This summary is for information only and is not an offer to sell securities. Percentages are rounded.</div>
""")
D03 = d
DOCS = [D01, D02, D03]
