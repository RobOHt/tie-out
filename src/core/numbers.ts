// Finds every printed number in a line of text and keeps how it was printed,
// because "21.0%" claims less than "20.97%" and the check has to respect that.

export type Unit = 'money' | 'percent' | 'multiple' | 'year' | 'plain'

export interface Printed {
  /** the characters as they stand in the document */
  text: string
  value: number
  unit: Unit
  /** half of the last printed place, in the units of `value` */
  half: number
  /** half of the place it seems to be rounded to, judging by trailing zeros or by words such as "about" */
  soft: number
  start: number
  end: number
}

const CURRENCY = String.raw`(?:CA|US|AU|C|A)?\$|€|£|CAD\s|USD\s|GBP\s|EUR\s`
const NUMBER = new RegExp(
  [
    String.raw`(?:(?<cur1>${CURRENCY})\s?)?`,
    String.raw`(?<open>\(\s*)?`,
    String.raw`(?<dash>[-−–]\s?)?`,
    String.raw`(?:(?<cur2>${CURRENCY})\s?)?`,
    String.raw`(?<minus>[-−])?`,
    String.raw`(?:(?<euro>\d{1,3}(?:\.\d{3})+,\d{2}(?!\d))|(?<int>\d{1,3}(?:,\d{3})+(?!\d)|\d+)?(?<frac>\.\d+)?)`,
    String.raw`(?<suf1>\s?%|\s?(?:percent|per cent|bps|basis points)(?![A-Za-z])|\s?[×xX](?![A-Za-z0-9])|\s?(?:millions?|billions?|thousands?|bn|mm|m|k|b)(?![A-Za-z0-9]))?`,
    String.raw`(?<close>\s*\))?`,
    String.raw`(?<suf2>\s?%)?`,
  ].join(''),
  'gi',
)

const SCALE: Record<string, number> = {
  k: 1e3, thousand: 1e3, thousands: 1e3, m: 1e6, mm: 1e6, million: 1e6, millions: 1e6, b: 1e9, bn: 1e9, billion: 1e9, billions: 1e9,
}

/** Three zeros at the end hint at rounding. Fewer do so only next to "about", and never by more than half a percent. */
function softHalf(digits: string, decimals: string, scale: number, loose: boolean): number {
  if (decimals) return (scale * 10 ** -(decimals.length - 1)) / 2
  const zeros = digits.length - digits.replace(/0+$/, '').length
  if (zeros < 3 && !loose) return scale / 2
  const unit = 10 ** Math.max(0, Math.min(zeros, digits.length - (loose ? 2 : 3)))
  return (unit * scale) / 2
}

export function findNumbers(line: string): Printed[] {
  const found: Printed[] = []
  for (const m of line.matchAll(NUMBER)) {
    const g = m.groups!
    if (!g.euro && !g.int && !g.frac) continue
    const whole = m[0]
    const { open, dash, minus, close } = g
    const currency = g.cur1 || g.cur2
    const int = g.int ?? ''
    const digits = g.euro ? g.euro.split(',')[0].replace(/\./g, '') : int.replace(/,/g, '')
    const frac = g.euro ? `.${g.euro.split(',')[1]}` : (g.frac ?? '')
    const suffix = (g.suf1 || g.suf2 || '').trim().toLowerCase()
    let start = m.index
    let end = start + whole.length
    let text = whole
    const before = line.slice(0, start)
    const after = line.slice(end)

    // Letters glued to the digits: FY2025 is a year, "B2B" or "Q3" is not a figure.
    const glued = /[A-Za-z]$/.test(before) && !open && !dash && !currency && !/^\s/.test(whole)
    const isYear = !currency && !suffix && !frac && /^(19|20)\d\d$/.test(int)
    if (glued && !isYear) continue
    // ".5" at the end of "section 2.1.5"
    if (!int && !g.euro && /\d$/.test(before)) continue

    const cellBefore = (before.split('|').pop() ?? '').trim()
    const cellAfter = (after.split('|')[0] ?? '').trim()
    // A footnote mark such as (1) or * may follow the figure in its cell
    const cell = cellBefore === '' && /^(\(?\w{1,2}\)|[*†‡]+)?$/.test(cellAfter)
    const wrapped = !!open && !!close
    // "(1)" alone after a figure or a label is a footnote, not minus one
    if (wrapped && !currency && !suffix && !frac && digits.length < 2 && before.trim() !== '' && !/\|\s*$/.test(before)) continue
    let negative = !!minus
    if (wrapped && (cell || g.cur1)) negative = true
    if (dash) {
      // "3.0 - 3.5" and "2023-2025" are ranges, "-$45,000" is a negative
      const range = /[\d%)MKx×]\s*$/i.test(before)
      if (!range && !/[A-Za-z]$/.test(before)) negative = true
    }
    if (!wrapped || !negative) {
      // Leave off a bracket that belongs to the sentence
      if (open && !g.cur1) { start += open.length; text = text.slice(open.length) }
      if (close && !g.suf2) { end -= close.length; text = text.slice(0, -close.length) }
    }
    if (dash && !negative) {
      const at = text.search(/[-−–]/)
      start += at + 1
      text = text.slice(at + 1)
    }
    start += text.length - text.trimStart().length
    text = text.trim()

    let unit: Unit = 'plain'
    let scale = 1
    if (suffix === '%' || suffix.startsWith('per')) { unit = 'percent'; scale = 0.01 }
    else if (suffix === 'bps' || suffix === 'basis points') { unit = 'percent'; scale = 0.0001 }
    else if (suffix === '×' || suffix === 'x') unit = 'multiple'
    else if (suffix) { scale = SCALE[suffix]; unit = 'money' }
    if (currency || g.euro || (int.includes(',') && unit === 'plain')) unit = 'money'
    if (isYear) unit = 'year'

    const near = before.slice(-28)
    const loose = /(approx\w*|about|roughly|around|nearly|almost|~|≈)\W*(?:\w+\W+)?$/i.test(near) || /\brounded\b/i.test(line)
    const abs = Number(`${digits || '0'}${frac}`) * scale
    found.push({
      text,
      value: negative ? -abs : abs,
      unit,
      half: (scale * 10 ** -(frac ? frac.length - 1 : 0)) / 2,
      soft: softHalf(digits, frac, scale, loose),
      start,
      end: start + text.length,
    })
  }
  borrowUnits(line, found)
  return found
}

/** "3.0 to 3.5%" and "$2.1 to $2.4 million": the first figure borrows what only the second one says. */
function borrowUnits(line: string, found: Printed[]) {
  const wordOf = (p: Printed) => p.text.match(/[a-z]+$/i)?.[0].toLowerCase() ?? ''
  for (let i = 0; i + 1 < found.length; i++) {
    const a = found[i], b = found[i + 1]
    if (!/^\s*(?:to|and|[-–—])\s*$/.test(line.slice(a.end, b.start))) continue
    const word = b.unit === 'money' ? wordOf(b) : ''
    const plainMoney = a.unit === 'money' && word && !wordOf(a) && Math.abs(a.value) < 1000
    if (!(a.unit === 'plain' && b.unit !== 'plain' && b.unit !== 'year') && !plainMoney) continue
    const scale = b.unit === 'percent' ? 0.01 : (SCALE[word] ?? 1)
    a.unit = b.unit
    a.value *= scale
    a.half *= scale
    a.soft *= scale
  }
}
