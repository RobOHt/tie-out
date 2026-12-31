import { describe, expect, it } from 'vitest'
import { check, quantile } from '../src/core/check.ts'
import { findNumbers } from '../src/core/numbers.ts'
import type { Doc, Token } from '../src/core/pdf.ts'
import { finish, readPdf } from '../src/core/pdf.ts'
import { printLike, ripple, settled, typed } from '../src/core/ripple.ts'
import { parseRule } from '../src/core/rules.ts'
import { readRules, settle, work } from '../src/core/tie.ts'

/** A document from plain lines, without a PDF. */
function paper(...lines: string[]): Doc {
  const doc: Doc = { pages: [{ width: 1, height: 1 }], lines: lines.map((text) => ({ page: 1, text })), tokens: [], scales: [], left: 0 }
  lines.forEach((text, line) => {
    for (const n of findNumbers(text)) doc.tokens.push({ ...n, id: doc.tokens.length + 1, page: 1, line, row: text.includes(' | '), percentRow: false, falls: false, cost: false, box: { x: 0, y: 0, w: 1, h: 1 } })
  })
  finish(doc)
  return doc
}
const values = (s: string) => findNumbers(s).map((n) => [n.text, n.value])
const one = (doc: Doc, src: string) => {
  const map = new Map<number, Token>(doc.tokens.map((t) => [t.id, t]))
  return check(parseRule(src, (i) => map.has(i))!, map, { scales: doc.scales })
}

describe('reading numbers', () => {
  it.each([
    ['Taxes | ($67,100) | ($73,200)', [['($67,100)', -67100], ['($73,200)', -73200]]],
    ['a rate (12.2%) of it', [['12.2%', 0.122]]],
    ['below the figure presented ($1,400,900).', [['$1,400,900', 1400900]]],
    ['implies $2.42M or 4.0× and 3.5x', [['$2.42M', 2420000], ['4.0×', 4], ['3.5x', 3.5]]],
    ['risk-free rate 3.0 to 3.5%', [['3.0', 0.03], ['3.5%', 0.035]]],
    ['between $2.1 and $2.7 million', [['$2.1', 2100000], ['$2.7 million', 2700000]]],
    ['FY2025, B2B, Q3', [['2025', 2025]]],
    ['a loss of -$45,000', [['-$45,000', -45000]]],
    ['Cost of sales | $(1,470,000)', [['$(1,470,000)', -1470000]]],
    ['Rent | $ (45,000)', [['$ (45,000)', -45000]]],
    ['Rent | (45,000)(1) | (46,000) (2)', [['(45,000)', -45000], ['(46,000)', -46000]]],
    ['Margin | (5.2)%', [['(5.2)%', -0.052]]],
    ['worth $1.2MM, £4.5m, $5k or $1.2 Billion', [['$1.2MM', 1200000], ['£4.5m', 4500000], ['$5k', 5000], ['$1.2 Billion', 1200000000]]],
    ['up 50 bps to 15 percent', [['50 bps', 0.005], ['15 percent', 0.15]]],
    ['a beta of .75', [['.75', 0.75]]],
    ['1.234,56 €', [['1.234,56', 1234.56]]],
    ['(see note 4) sold 12 (of 40)', [['4', 4], ['12', 12], ['40', 40]]],
    ['about $5.0x', [['$5.0x', 5]]],
    ['$2,968 thousand', [['$2,968 thousand', 2968000]]],
  ])('%s', (line, want) => expect(values(line).map(([t, v]) => [t, Number((v as number).toPrecision(10))])).toEqual(want))
})

describe('places on the page', () => {
  const item = (str: string, x: number, width: number) => ({ str, width, height: 10, transform: [10, 0, 0, 10, x, 700] })
  const pdf = (...items: object[]) => ({
    numPages: 1,
    getPage: async () => ({ getViewport: () => ({ width: 612, height: 792, convertToViewportPoint: (x: number, y: number) => [x, 792 - y] }), getTextContent: async () => ({ items }) }),
  })
  it('covers a figure that stands alone from its first digit to its last', async () => {
    const doc = await readPdf(pdf(item('EBITDA', 50, 40), item('986,400', 300, 36)))
    expect(doc.tokens).toHaveLength(1)
    expect(doc.tokens[0].box.x).toBeCloseTo(300)
    expect(doc.tokens[0].box.w).toBeCloseTo(36)
    expect(doc.tokens[0].row).toBe(true)
  })
  it('finds a figure inside a sentence', async () => {
    const doc = await readPdf(pdf(item('Sales rose 8.9% in 2025', 50, 115)))
    const { x, w } = doc.tokens[0].box
    expect(x).toBeGreaterThan(98)
    expect(x + w).toBeLessThan(130)
  })
})

describe('units in headings', () => {
  it.each([
    ['Years ended December 31 ($ in thousands)', [1000]],
    ['All amounts in thousands unless noted', [1000]],
    ['CAD thousands | 2024', [1000]],
    ['($000s) | 2024', [1000]],
    ["Net sales ($'000) | 5", [1000]],
    ['Enterprise value ($ millions)', [1e6]],
    ['Costs | (6,038,600) | (1,000)', []],
    ['the same to the nearest thousand dollars', []],
    ['it paid $40,000 and thousands more', []],
    ['a gain in millions of dollars', [1e6]],
  ])('%s', (line, want) => expect(paper(line).scales).toEqual(want))
})

describe('checking', () => {
  const report = paper(
    'EBITDA | $550,000', 'Taxes (12.2%) | ($67,100)', 'Capital | ($55,000)', 'Cash flow | $427,900', 'Rate | 21.0%', 'Value (rounded) | $2,040,000',
    'premiums 3.5% and 6.0% and 6.5% and 6.5% less 2.5%',
  )
  it('accepts a correct sum with a deduction in brackets', () => expect(one(report, '#5 = #1 + #3 + #4').verdict).toBe('ties'))
  it('accepts a tax printed as a deduction', () => expect(one(report, '#3 = #1 * #2').verdict).toBe('ties'))
  it('lets a rate printed to one decimal stand for everything that rounds to it', () => expect(one(report, '#7 = #5 / #6').verdict).toBe('ties'))
  it('finds a rate that does not follow from its parts', () => {
    const r = one(report, '#6 = #8 + #9 + #10 + #11 - #12')
    expect(r.verdict).toBe('off')
    expect(r.worked.mid).toBeCloseTo(0.2, 9)
  })
  it('lets a table in thousands miss by one, but not by three', () => {
    const t = paper('in thousands', 'a | 4,101', 'b | 5,202', 'c | 5,559', 'total | 14,863', 'other | 14,865')
    expect(one(t, '#4 = #1 + #2 + #3').verdict).toBe('rounded')
    expect(one(t, '#5 = #1 + #2 + #3').verdict).toBe('off')
  })
  it('does not let the weights of an average hide a wrong year', () => {
    const t = paper('weights 1, 2 and 3', 'EBITDA | 786,300 | 986,400 | 1,062,600', 'average | $985,150')
    expect(one(t, '#7 = (#1 * #4 + #2 * #5 + #3 * #6) / (#1 + #2 + #3)').verdict).toBe('off')
  })
  it('reads thousands in a table next to dollars in the text', () => {
    const t = paper('$ in thousands', 'value | 5,003', 'revenue of $3.48 million', 'that is 1.4×', 'or 1.6×')
    expect(one(t, '#3 = #1 / #2').verdict).toBe('ties')
    expect(one(t, '#4 = #1 / #2').verdict).toBe('off')
  })
  it.each([
    ['a loss printed as a profit', ['Gross profit | 480,000', 'Operating expenses | 610,000', 'EBITDA | 130,000'], '#3 = #1 - #2'],
    ['a figure restated a thousand times too small', ['Revenue | 2,450,000', 'revenue of $2,450'], '#2 ~ #1'],
    ['millions for thousands', ['EBITDA | 2,450,000', 'at 5.0x', 'value of $12,250 million'], '#3 = #1 * #2'],
    ['a billion for a million', ['worth $3.4 million', 'worth $3.4 billion'], '#2 ~ #1'],
    ['a fall printed as growth', ['Revenue | 1,000,000 | 900,000', 'Growth | 10.0%'], '#3 = #2 / #1 - 1'],
    ['a dollar too much in round figures', ['$125 a unit', '40,000 units', 'comes to $5,019,000'], '#3 = #1 * #2'],
    ['a value in brackets that is no cost', ['EBITDA | 985,000', 'Multiple | 4.5x', 'Enterprise value | (4,432,500)'], '#3 = #1 * #2'],
    ['a minus sign in a sentence', ['EBITDA | 985,000', 'Multiple | 4.5x', 'less debt, the enterprise value is -$4,432,500'], '#3 = #1 * #2'],
    ['one cell in dollars in a table in thousands', ['$ in thousands', 'a | 700', 'b | 1,020', 'total | 1,720,000'], '#3 = #1 + #2'],
    ['a total that ends in a zero by accident', ['a | 5,618', 'b | 6,018', 'total | 11,640'], '#3 = #1 + #2'],
  ])('catches %s', (_, lines, rule) => expect(one(paper(...lines), rule).verdict).toBe('off'))
  it.each([
    ['a fall that is called one', ['Revenue | 1,000,000 | 900,000', 'Revenue fell 10.0%'], '#3 = #2 / #1 - 1'],
    ['debt summed from two deductions', ['Loan | (612,000)', 'Lease | (287,400)', 'Total debt was $899,400'], '#3 = #1 + #2'],
    ['a cost restated without brackets', ['Rent | $(45,000)', 'rent of $45,000'], '#2 ~ #1'],
    ['a total one off in rounded figures', ['a | 5,618', 'b | 6,018', 'total | 11,637'], '#3 = #1 + #2'],
    ['dollars in the text next to a table in thousands', ['(in thousands) | 2025', 'Price | 6,480', 'the price of $6,480,000'], '#3 ~ #2'],
    ['dollars per car from a table in thousands', ['$ in thousands', 'EBITDA | 1,316', 'Cars washed | 210,000', 'EBITDA per car | $6.27'], '#3 = #1 / #2'],
    ['a price times units in a table in thousands', ['$ in thousands', '38,400 units at $164', 'Net sales | $6,287'], '#3 = #1 * #2'],
    ['mixed units in one sum', ['£4.5m plus £250,000', 'comes to £4.75m'], '#3 = #1 + #2'],
  ])('accepts %s', (_, lines, rule) => expect(one(paper(...lines), rule).verdict).toMatch(/ties|rounded/))
  it('gives no verdict where there is nothing to divide by', () => expect(one(paper('Sales | 0 | 500', 'Growth | 12%'), '#3 = #2 / #1 - 1').verdict).toBe('unclear'))
  it('knows when a range does not hold a figure', () => {
    const t = paper('$550,000 to $600,000 brackets $605,000')
    expect(one(t, '#3 in #1..#2').verdict).toBe('off')
  })
  it('accepts every common way to work out a quartile and nothing beyond', () => {
    const m = [4.55, 3.8, 4.2, 4.75, 3.95, 3.3, 4.05, 4.85, 3.25, 3.55]
    const [lo, mid, hi] = quantile(m, 0.75)
    expect(mid).toBeCloseTo(4.4625, 9)
    expect(lo).toBeGreaterThan(4.3)
    expect(hi).toBeCloseTo(4.6, 9)
    expect(quantile(m, 0.5)).toEqual([4, 4, 4])
  })
})

describe('rules', () => {
  const known = (i: number) => i < 20
  it.each(['#1 = #2 + 7', '#1 = #1 + #2', '#1 = #99', '#1 = 100', '#1 = #2 +', '#1 = eval(#2)', '66 is wrong', '#1 ~ #1'])('refuses %s', (s) => expect(parseRule(s, known)).toBeNull())
  it('reads functions and brackets', () => expect(parseRule('- #1 = pctl(25, #2, #3, #4) / (#5 - 1) | why', known)).toMatchObject({ kind: 'calc', why: 'why' }))
  it('drops only what the second look drops', () => {
    const doc = paper('$1 $2 $4 $9')
    const first = readRules('#3 = #1 + #2 | a\n#4 = #2 + #3 | b', doc)
    expect(settle(first, 'keep #3 | yes\ndrop #4 | no', doc).map((r) => r.id)).toEqual([3])
    expect(settle(first, '#4 = #3 * #3 | c', doc).map((r) => r.src)).toEqual(['#3 = #1 + #2', '#4 = #3 * #3'])
  })
})

describe('what if', () => {
  const doc = paper('Cash flow | $427,900', 'Rate | 21.0%', 'Value (rounded) | $2,040,000', 'about $2.04M', 'Tax | ($67,100)')
  const results = work(readRules('#3 = #1 / #2\n#4 ~ #3', doc), doc)
  it('carries a change through to every mention', () => {
    const now = ripple(doc, results, new Map([[2, 0.2]]))
    expect(printLike(doc.tokens[2], now.get(3)!)).toBe('$2,140,000')
    expect(printLike(doc.tokens[3], now.get(4)!)).toBe('$2.14M')
  })
  it('says which other break a correction settles', () => {
    const d = paper('a | 100 | 250', 'total | 380', 'share of 380 is 65.8%')
    const res = work(readRules('#3 = #1 + #2\n#2 = #4 * #5', d), d)
    expect(res.map((r) => r.verdict)).toEqual(['off', 'ties'])
    const change = new Map([[1, 130]])
    const now = ripple(d, res, change)
    expect([...now.keys()]).toEqual([1])
    expect(settled(d, res, now, change).map((r) => r.rule.id)).toEqual([3])
    const wrong = new Map([[1, 500]])
    expect(settled(d, res, ripple(d, res, wrong), wrong)).toEqual([])
  })
  it('moves nothing when nothing changes', () => expect([...ripple(doc, results, new Map([[2, 0.21]])).keys()]).toEqual([2]))
  it('reads what is typed in the unit of the figure', () => {
    expect(typed(doc.tokens[1], '20')).toBeCloseTo(0.2)
    expect(typed(doc.tokens[1], '20.5%')).toBeCloseTo(0.205)
    expect(typed(doc.tokens[2], '$2,100,000')).toBe(2100000)
    expect(typed(doc.tokens[2], '2.1m')).toBe(2100000)
    expect(typed(doc.tokens[3], '2.1')).toBe(2100000)
    expect(typed(doc.tokens[4], '(70,000)')).toBe(-70000)
    expect(typed(doc.tokens[2], 'lots')).toBeNull()
  })
})
