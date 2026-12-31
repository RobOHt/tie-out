import { describe, expect, it } from 'vitest'
import { check, quantile } from '../src/core/check.ts'
import { findNumbers } from '../src/core/numbers.ts'
import type { Doc, Token } from '../src/core/pdf.ts'
import { readPdf } from '../src/core/pdf.ts'
import { printLike, ripple, settled, typed } from '../src/core/ripple.ts'
import { parseRule } from '../src/core/rules.ts'
import { readRules, settle, work } from '../src/core/tie.ts'

/** A document from plain lines, without a PDF. */
function paper(...lines: string[]): Doc {
  const doc: Doc = { pages: [{ width: 1, height: 1 }], lines: lines.map((text) => ({ page: 1, text })), tokens: [], thousands: lines.some((l) => /thousand/.test(l)) }
  lines.forEach((text, line) => {
    for (const n of findNumbers(text)) doc.tokens.push({ ...n, id: doc.tokens.length + 1, page: 1, line, row: text.includes(' | '), box: { x: 0, y: 0, w: 1, h: 1 } })
  })
  return doc
}
const values = (s: string) => findNumbers(s).map((n) => [n.text, n.value])
const one = (doc: Doc, src: string) => {
  const map = new Map<number, Token>(doc.tokens.map((t) => [t.id, t]))
  return check(parseRule(src, (i) => map.has(i))!, map, { thousands: doc.thousands })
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
