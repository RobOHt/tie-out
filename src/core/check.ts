// Works every rule out with intervals. A printed "21.0%" stands for anything from 20.95% to 21.05%,
// so a figure is only called wrong when no rounding of its inputs can reach it.
import type { Token } from './pdf.ts'
import type { Expr, Rule } from './rules.ts'
import { inputs } from './rules.ts'

export interface Span { lo: number; mid: number; hi: number }
export type Verdict = 'ties' | 'rounded' | 'off' | 'unclear'

export interface Result {
  rule: Rule
  verdict: Verdict
  printed: number
  /** what the rule gives, with the reach that rounding of the inputs allows */
  worked: Span
  /** worked minus printed, in the printed figure's units */
  gap: number
}

type Look = (id: number) => Span

const span = (a: number, b: number, mid: number): Span => ({ lo: Math.min(a, b), hi: Math.max(a, b), mid })

export function evaluate(e: Expr, look: Look): Span {
  switch (e.k) {
    case 'ref': return look(e.id)
    case 'const': return { lo: e.v, mid: e.v, hi: e.v }
    case 'neg': { const a = evaluate(e.a, look); return span(-a.hi, -a.lo, -a.mid) }
    case 'op': return apply(e.op, evaluate(e.a, look), evaluate(e.b, look))
    case 'fn': return call(e.fn, e.args.map((a) => evaluate(a, look)))
  }
}

function apply(op: string, a: Span, b: Span): Span {
  if (op === '+') return { lo: a.lo + b.lo, mid: a.mid + b.mid, hi: a.hi + b.hi }
  if (op === '-') return { lo: a.lo - b.hi, mid: a.mid - b.mid, hi: a.hi - b.lo }
  if (op === '/' && b.lo <= 0 && b.hi >= 0) return { lo: NaN, mid: NaN, hi: NaN }
  const f = op === '*' ? (x: number, y: number) => x * y : (x: number, y: number) => x / y
  const c = [f(a.lo, b.lo), f(a.lo, b.hi), f(a.hi, b.lo), f(a.hi, b.hi)]
  return { lo: Math.min(...c), mid: f(a.mid, b.mid), hi: Math.max(...c) }
}

const each = (xs: Span[], f: (v: number[]) => number): Span => ({
  lo: f(xs.map((x) => x.lo)), mid: f(xs.map((x) => x.mid)), hi: f(xs.map((x) => x.hi)),
})

function call(fn: string, xs: Span[]): Span {
  const total = (v: number[]) => v.reduce((a, b) => a + b, 0)
  switch (fn) {
    case 'sum': return each(xs, total)
    case 'avg': return each(xs, (v) => total(v) / v.length)
    case 'median': return each(xs, (v) => quantile(v, 0.5)[1])
    case 'min': return each(xs, (v) => Math.min(...v))
    case 'max': return each(xs, (v) => Math.max(...v))
    case 'count': return { lo: xs.length, mid: xs.length, hi: xs.length }
    case 'abs': { const { lo, mid, hi } = xs[0]; return lo < 0 && hi > 0 ? { lo: 0, mid: Math.abs(mid), hi: Math.max(-lo, hi) } : span(Math.abs(lo), Math.abs(hi), Math.abs(mid)) }
    case 'pow': {
      const [a, b] = xs
      const c = [a.lo ** b.lo, a.lo ** b.hi, a.hi ** b.lo, a.hi ** b.hi]
      return { lo: Math.min(...c), mid: a.mid ** b.mid, hi: Math.max(...c) }
    }
    case 'pctl': {
      const p = xs[0].mid > 1 ? xs[0].mid / 100 : xs[0].mid
      const v = xs.slice(1)
      const at = (k: 'lo' | 'mid' | 'hi') => quantile(v.map((x) => x[k]), p)
      return { lo: at('lo')[0], mid: at('mid')[1], hi: at('hi')[2] }
    }
  }
  return { lo: NaN, mid: NaN, hi: NaN }
}

/**
 * Lowest, usual and highest answer among the ways a percentile is worked out in practice.
 * Excel alone has two, so a report is not wrong for choosing either.
 */
export function quantile(values: number[], p: number): [number, number, number] {
  const v = [...values].sort((a, b) => a - b)
  const n = v.length
  const at = (pos: number) => {
    const h = Math.min(Math.max(pos, 1), n)
    const i = Math.floor(h)
    return v[i - 1] + (h - i) * ((v[i] ?? v[n - 1]) - v[i - 1])
  }
  const usual = at((n - 1) * p + 1)
  if (p === 0.5) return [usual, usual, usual]
  const all = [usual, at((n + 1) * p), at(n * p + 0.5), at(n * p + (p + 1) / 3), at(n * p + p / 4 + 3 / 8), at(n * p), at(Math.ceil(n * p))]
  return [Math.min(...all), usual, Math.max(...all)]
}

export interface Options {
  /** figures a reader has typed over */
  values?: Map<number, number>
  /** the document prints some tables in thousands */
  thousands?: boolean
}

const written = /[.%KMBkmb×x]|illion|ousand/

/**
 * `strict` takes whole figures as exact and lets only a visible decimal, K, M or % stand for "about".
 * Without it every whole figure may itself be rounded to its last place, as in a table in thousands.
 */
export const printedSpan = (t: Token, value = t.value, strict = true): Span => {
  // A bare 3 is a weight or a count and never rounded.
  const amount = t.unit === 'money' || Math.abs(t.value) >= 100
  const half = written.test(t.text) || (!strict && amount && t.unit !== 'year') ? t.half : 0
  return { lo: value - half, mid: value, hi: value + half }
}

export function check(rule: Rule, tokens: Map<number, Token>, options: Options = {}): Result {
  const first = attempt(rule, tokens, options, () => 1)
  if (!options.thousands || first.verdict === 'ties' || rule.kind === 'within') return first
  // A table in thousands next to prose in dollars. Try the readings a person would, and keep the best one.
  const bare = (t: Token) => (t.unit === 'money' || t.unit === 'plain') && !/[KMBkmb%×x]|illion|ousand/.test(t.text)
  const readings = [
    (t: Token) => (bare(t) && t.row ? 1000 : 1),
    (t: Token) => (bare(t) && Math.abs(t.value) < 1e5 ? 1000 : 1),
  ]
  const tries = [first, ...readings.map((r) => attempt(rule, tokens, options, r))]
  const rank = { ties: 0, rounded: 1, off: 2, unclear: 3 }
  const miss = (r: Result) => Math.abs(r.gap / (r.printed || 1))
  return tries.reduce((a, b) => (rank[b.verdict] - rank[a.verdict] || miss(b) - miss(a)) < 0 ? b : a)
}

function attempt(rule: Rule, tokens: Map<number, Token>, { values }: Options, scale: (t: Token) => number): Result {
  const get = (id: number) => tokens.get(id)!
  const val = (id: number) => values?.get(id) ?? get(id).value
  const look = (strict: boolean): Look => (id) => {
    const t = get(id), k = scale(t), s = printedSpan(t, val(id), strict)
    return { lo: s.lo * k, mid: s.mid * k, hi: s.hi * k }
  }
  const t = get(rule.id)
  const own = scale(t)
  const printed = val(rule.id)
  const eps = Math.max(Math.abs(printed), 1e-9) * 1e-9

  if (rule.kind === 'within') {
    const a = look(true)(rule.lo), b = look(true)(rule.hi)
    const lo = Math.min(a.lo, b.lo), hi = Math.max(a.hi, b.hi)
    const self = look(true)(rule.id)
    const ok = self.hi >= lo - eps && self.lo <= hi + eps
    const edge = printed < lo ? Math.min(a.mid, b.mid) : Math.max(a.mid, b.mid)
    return { rule, verdict: ok ? 'ties' : 'off', printed, worked: { lo, mid: ok ? printed : edge, hi }, gap: ok ? 0 : edge - printed }
  }

  const work = (strict: boolean): Span => {
    let w = rule.kind === 'same' ? look(strict)(rule.other) : evaluate(rule.expr, look(strict))
    // Costs are printed as ($67,100) in one place and $67,100 in the next. The sign is a matter of style.
    if (w.mid * printed < 0) w = span(-w.hi, -w.lo, -w.mid)
    const f = unitSlip(w.mid, printed * own, t) / own
    return { lo: w.lo * f, mid: w.mid * f, hi: w.hi * f }
  }
  const worked = work(true)
  if (![worked.lo, worked.mid, worked.hi].every(Number.isFinite)) return { rule, verdict: 'unclear', printed, worked, gap: NaN }
  const reach = (w: Span, half: number) => w.hi >= printed - half - eps && w.lo <= printed + half + eps
  const soft = rule.kind === 'same' ? Math.max(t.soft, get(rule.other).soft) : t.soft
  let verdict: Verdict = 'off'
  if (reach(worked, t.half)) verdict = 'ties'
  else if (reach(worked, Math.max(t.half, soft)) || reach(work(false), t.half)) verdict = 'rounded'
  return { rule, verdict, printed, worked, gap: verdict === 'off' ? worked.mid - printed : 0 }
}

/** "4.6" standing for 4.6% and "2,969" standing for thousands happen where the heading carries the unit. */
function unitSlip(worked: number, printed: number, t: Token): number {
  if (!worked || !printed) return 1
  const r = printed / worked
  const slips = t.unit === 'plain' ? [100, 1000, 1e6, 1e-3, 1e-6] : t.unit === 'money' ? [1000, 1e6, 1e-3, 1e-6] : []
  for (const f of slips) if (r / f > 0.7 && r / f < 1.4) return f
  return 1
}

/** Everything a figure feeds, in the order it has to be worked out again. */
export function downstream(id: number, rules: Rule[]): number[] {
  const out: number[] = []
  const seen = new Set([id])
  let wave = [id]
  while (wave.length) {
    const next: number[] = []
    for (const r of rules) {
      if (r.kind === 'within' || seen.has(r.id)) continue
      if (inputs(r).some((i) => wave.includes(i))) { seen.add(r.id); next.push(r.id); out.push(r.id) }
    }
    wave = next
  }
  return out
}
