// What else has to change when one figure does.
import { check, evaluate, printedSpan, type Result } from './check.ts'
import type { Doc, Token } from './pdf.ts'
import { inputs } from './rules.ts'
import { index } from './tie.ts'

/**
 * Follows a change through the rules and returns the figures that would be printed differently.
 * A figure that was off before may come out as printed now. Those are settled by the change, see `settled`.
 */
export function ripple(doc: Doc, results: Result[], changed: Map<number, number>): Map<number, number> {
  const tokens = index(doc)
  const now = new Map(changed)
  const holds = results.filter((r) => r.rule.kind !== 'within' && r.verdict !== 'unclear')
  const done = new Set(changed.keys())
  for (let moved = true; moved; ) {
    moved = false
    for (const { rule, worked, printed } of holds) {
      if (done.has(rule.id) || !inputs(rule).some((i) => now.has(i))) continue
      // Wait until everything upstream that will move has moved.
      const waits = holds.some((h) => !done.has(h.rule.id) && h.rule.id !== rule.id && inputs(rule).includes(h.rule.id) && inputs(h.rule).some((i) => now.has(i)))
      if (waits) continue
      done.add(rule.id)
      moved = true
      const look = (id: number) => printedSpan(tokens.get(id)!, now.get(id) ?? tokens.get(id)!.value)
      const raw = (l: typeof look) => (rule.kind === 'same' ? l(rule.other) : rule.kind === 'calc' ? evaluate(rule.expr, l) : l(rule.id)).mid
      const before = raw((id) => printedSpan(tokens.get(id)!))
      const after = raw(look)
      if (!Number.isFinite(after) || !before) continue
      // The same sign and thousands the figure was printed with
      const factor = (worked.mid || printed) / before
      const value = after * factor
      const t = tokens.get(rule.id)!
      if (printLike(t, value) !== printLike(t, t.value)) now.set(rule.id, value)
    }
  }
  return now
}

/** Breaks that go away with the change. */
export function settled(doc: Doc, results: Result[], now: Map<number, number>, changed: Map<number, number>): Result[] {
  const tokens = index(doc)
  return results.filter((r) => {
    if (r.verdict !== 'off' || changed.has(r.rule.id) || !inputs(r.rule).some((i) => now.has(i))) return false
    // The figure itself stays as printed. Only what it is made from has moved.
    const values = new Map(now)
    values.delete(r.rule.id)
    return check(r.rule, tokens, { scales: doc.scales, values }).verdict !== 'off'
  })
}

/** Prints a value the way the document printed the old one. */
export function printLike(t: Token, value: number): string {
  const body = t.text.match(/\d[\d,]*(\.\d+)?/)![0]
  const decimals = body.includes('.') ? body.length - body.indexOf('.') - 1 : 0
  const scale = t.unit === 'percent' ? percent(t) : unitOf(t.text)
  let n = Math.abs(value) / scale
  if (!decimals) {
    const unit = Math.max(1, (t.soft * 2) / scale)
    n = Math.round(n / unit) * unit
  }
  const digits = n.toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals, useGrouping: body.includes(',') || n >= 10000 })
  const out = t.text.replace(body, digits)
  const wasNegative = t.value < 0
  if (value < 0 === wasNegative || value === 0) return out
  return wasNegative ? out.replace(/^\(\s*|\s*\)$/g, '').replace(/^[-−–]\s?/, '') : `(${out})`
}

const percent = (t: Token) => (/bps|basis/i.test(t.text) ? 0.0001 : 0.01)

function unitOf(text: string): number {
  if (/(bn|b|billions?)\)?$/i.test(text)) return 1e9
  if (/(mm|m|millions?)\)?$/i.test(text)) return 1e6
  if (/(k|thousands?)\)?$/i.test(text)) return 1e3
  return 1
}

/** Reads what somebody typed over a figure, in that figure's own unit. */
export function typed(t: Token, input: string): number | null {
  const m = input.replace(/[,\s$€£]/g, '').match(/^(\()?([-−])?(\d+(?:\.\d+)?|\.\d+)(%|[x×]|k|m|mm|bn|b)?\)?$/i)
  if (!m) return null
  const n = Number(m[3]) * (m[1] || m[2] ? -1 : 1)
  const suffix = (m[4] ?? '').toLowerCase()
  if (t.unit === 'percent') return n * (suffix === '%' ? 0.01 : percent(t))
  if (suffix && !'%x×'.includes(suffix)) return n * unitOf(suffix)
  return n * unitOf(t.text)
}
