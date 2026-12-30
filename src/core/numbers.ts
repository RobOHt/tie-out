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
  /** half of the place it seems to be rounded to, judging by trailing zeros */
  soft: number
  start: number
  end: number
}

const NUMBER =
  /(\(\s*)?([-−–]\s?)?((?:CA|US|C|A)?\$|€|£|CAD\s|USD\s)?\s?([-−])?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(\s?%|\s?[×xX](?![A-Za-z])|\s?(?:million|billion|thousand|bn|mm|[MKB])(?![A-Za-z]))?(\s*\))?/g

const SCALE: Record<string, number> = {
  k: 1e3, thousand: 1e3, m: 1e6, mm: 1e6, million: 1e6, b: 1e9, bn: 1e9, billion: 1e9,
}

/** Trailing zeros hint at rounding, but never let that hide more than about half a percent. */
function softHalf(digits: string, decimals: string, scale: number, loose: boolean): number {
  const place = decimals ? 10 ** -(decimals.length - 1) : 1
  if (decimals) return (place * scale) / 2
  const zeros = digits.length - digits.replace(/0+$/, '').length
  const keep = loose ? 2 : 3
  const unit = 10 ** Math.max(0, Math.min(zeros, digits.length - keep))
  return (unit * scale) / 2
}

export function findNumbers(line: string): Printed[] {
  const found: Printed[] = []
  for (const m of line.matchAll(NUMBER)) {
    const [whole, open, dash, currency, minus, int, frac = '', suffixRaw = '', close] = m as unknown as string[]
    let start = m.index
    let end = start + whole.length
    let text = whole
    const suffix = suffixRaw.trim().toLowerCase()
    const digits = int.replace(/,/g, '')
    const before = line.slice(0, start)
    const after = line.slice(end)

    // Letters glued to the digits: FY2025 is a year, "B2B" or "Q3" is not a figure.
    const glued = /[A-Za-z]$/.test(before) && !open && !dash && !currency && !/^\s/.test(whole)
    const isYear = !currency && !suffix && !frac && /^(19|20)\d\d$/.test(int)
    if (glued && !isYear) continue

    const cell = (before.split('|').pop() ?? '').trim() === '' && (after.split('|')[0] ?? '').trim() === ''
    const wrapped = !!open && !!close
    let negative = !!minus
    // ($67,100) alone in a cell is a deduction. In a sentence, brackets are only brackets.
    if (wrapped && cell) negative = true
    if (dash) {
      // "3.0 - 3.5" and "2023-2025" are ranges, "-$45,000" is a negative
      const range = /[\d%)MKx×]\s*$/.test(before)
      if (!range && !/[A-Za-z]$/.test(before)) negative = true
    }
    if (!wrapped) {
      if (open) { const cut = open.length; start += cut; text = text.slice(cut) }
      if (close) { end -= close.length; text = text.slice(0, -close.length) }
    } else if (!negative) {
      start += open.length; end -= close.length; text = text.slice(open.length, -close.length)
    }
    if (dash && !negative) { start += dash.length; text = text.slice(dash.length) }
    const lead = text.length - text.trimStart().length
    start += lead
    text = text.trim()
    end = start + text.length

    let unit: Unit = 'plain'
    let scale = 1
    if (suffix === '%') { unit = 'percent'; scale = 0.01 }
    else if (suffix === '×' || suffix === 'x') unit = 'multiple'
    else if (suffix) { scale = SCALE[suffix] ?? 1; unit = 'money' }
    if (currency || (int.includes(',') && unit === 'plain')) unit = 'money'
    if (isYear) unit = 'year'

    const near = before.slice(-28)
    const loose = /(approx\w*|about|roughly|around|nearly|~|≈)\W*(?:\w+\W+)?$/i.test(near) || /\(rounded\)/i.test(line)
    const abs = Number(digits + frac) * scale
    found.push({
      text,
      value: negative ? -abs : abs,
      unit,
      half: (scale * 10 ** -(frac ? frac.length - 1 : 0)) / 2,
      soft: softHalf(digits, frac, scale, loose),
      start,
      end,
    })
  }
  // "3.0 to 3.5%" and "$2.1 to $2.4 million": the first figure borrows what only the second one says
  for (let i = 0; i + 1 < found.length; i++) {
    const a = found[i], b = found[i + 1]
    if (!/^\s*(?:to|and|[-–—])\s*$/.test(line.slice(a.end, b.start))) continue
    const plainMoney = a.unit === 'money' && /[a-z]$/i.test(b.text) && !/[a-z]$/i.test(a.text) && Math.abs(a.value) < 1000
    if (!(a.unit === 'plain' && b.unit !== 'plain' && b.unit !== 'year') && !plainMoney) continue
    const scale = b.unit === 'percent' ? 0.01 : /[a-z]$/i.test(b.text) && b.unit === 'money' ? SCALE[b.text.match(/[a-z]+$/i)![0].toLowerCase()] ?? 1 : 1
    a.unit = b.unit
    a.value *= scale; a.half *= scale; a.soft *= scale
  }
  return found
}
