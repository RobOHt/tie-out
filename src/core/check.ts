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
  /** the table had to be read in thousands or millions for this */
  scale?: number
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
  /** 1000 or 1000000 where a heading says so */
  scales?: number[]
}

const written = /[.%KMBkmb×x]|illion|ousand|bps|percent/

/** Only a visible decimal, K, M or % stands for "about". `loose` lets whole amounts be rounded to their last place as well. */
export const printedSpan = (t: Token, value = t.value, loose = false): Span => {
  const half = written.test(t.text) || (loose && (t.unit === 'money' || (t.row && t.unit === 'plain'))) ? t.half : 0
  return { lo: value - half, mid: value, hi: value + half }
}

/** Nothing but adding and taking away, where rounded table figures may miss their total by one. */
const additive = (e: Expr): boolean =>
  e.k === 'ref' || (e.k === 'neg' && additive(e.a)) || (e.k === 'op' && (e.op === '+' || e.op === '-') && additive(e.a) && additive(e.b)) || (e.k === 'fn' && (e.fn === 'sum' || e.fn === 'avg') && e.args.every(additive))

/** The signs of the terms that are added up, so that a true difference can be told from a sum of deductions. */
function signs(e: Expr, look: Look, sign = 1): number[] {
  if (e.k === 'neg') return signs(e.a, look, -sign)
  if (e.k === 'op' && e.op === '+') return [...signs(e.a, look, sign), ...signs(e.b, look, sign)]
  if (e.k === 'op' && e.op === '-') return [...signs(e.a, look, sign), ...signs(e.b, look, -sign)]
  if (e.k === 'fn' && e.fn === 'sum') return e.args.flatMap((a) => signs(a, look, sign))
  return [Math.sign(evaluate(e, look).mid) * sign]
}

const LESS = /\b(fell|fall|declin\w*|decreas\w*|drop\w*|down|lower|below|less|short\w*|reduc\w*|loss\w*|under|discount\w*|gap|differ\w*|deduct\w*|cut|savings?|shrank|shrink\w*|cushion)\b/i

export function check(rule: Rule, tokens: Map<number, Token>, options: Options = {}): Result {
  const first = attempt(rule, tokens, options, () => 1)
  if (!options.scales?.length || first.verdict === 'ties' || rule.kind === 'within') return first
  // A table in thousands next to prose in dollars. Try the readings a person would, and keep the best one.
  const tries = [first]
  for (const k of options.scales) {
    const bare = (t: Token) =>
      (t.unit === 'money' || t.unit === 'plain') && !/[KMBkmb%×x]|illion|ousand/.test(t.text) && (k > 1000 || !t.text.includes('.'))
    const small = (t: Token) => bare(t) && Math.abs(t.value) < 1e5
    const readings = [
      // The table is in thousands and the text isn't, or both are. A row is never read half and half.
      (t: Token) => (bare(t) && t.row ? k : 1),
      (t: Token) => (bare(t) && (t.row || small(t)) ? k : 1),
    ]
    // A price times a number of units, or an amount per unit: the units are not in thousands.
    if (rule.kind === 'calc' && !additive(rule.expr)) {
      const each = [rule.id, ...inputs(rule)]
      if (each.length <= 5) for (const one of each) readings.push((t) => (small(t) && t.row && t.id === one ? k : 1))
      readings.push((t) => (small(t) && t.row && t.id !== rule.id ? k : 1))
    }
    for (const r of readings) {
      const next = attempt(rule, tokens, options, r)
      const apart = new Set([rule.id, ...inputs(rule)].map((i) => tokens.get(i)!).filter((t) => t.unit !== 'percent' && t.unit !== 'multiple').map(r)).size > 1
      tries.push(apart || rule.kind !== 'same' ? { ...next, ...(apart && { scale: k }) } : next)
    }
  }
  const rank = { ties: 0, rounded: 1, off: 2, unclear: 3 }
  const miss = (r: Result) => Math.abs(r.gap / (r.printed || 1))
  return tries.reduce((a, b) => (rank[b.verdict] - rank[a.verdict] || miss(b) - miss(a)) < 0 ? b : a)
}

function attempt(rule: Rule, tokens: Map<number, Token>, { values, scales }: Options, scale: (t: Token) => number): Result {
  const get = (id: number) => tokens.get(id)!
  const val = (id: number) => values?.get(id) ?? get(id).value
  const look = (loose: boolean): Look => (id) => {
    const t = get(id), k = scale(t), s = printedSpan(t, val(id), loose)
    return { lo: s.lo * k, mid: s.mid * k, hi: s.hi * k }
  }
  const t = get(rule.id)
  const own = scale(t)
  const printed = val(rule.id)
  const eps = Math.max(Math.abs(printed), 1e-9) * 1e-9

  if (rule.kind === 'within') {
    const a = look(false)(rule.lo), b = look(false)(rule.hi)
    const lo = Math.min(a.lo, b.lo), hi = Math.max(a.hi, b.hi)
    const self = look(false)(rule.id)
    const ok = self.hi >= lo - eps && self.lo <= hi + eps
    const edge = printed < lo ? Math.min(a.mid, b.mid) : Math.max(a.mid, b.mid)
    return { rule, verdict: ok ? 'ties' : 'off', printed, worked: { lo, mid: ok ? printed : edge, hi }, gap: ok ? 0 : edge - printed }
  }

  const work = (loose: boolean): Span => {
    let w = rule.kind === 'same' ? look(loose)(rule.other) : evaluate(rule.expr, look(loose))
    if (w.mid * printed < 0 && mayFlip(rule, look(false), t, inputs(rule).map(get))) w = span(-w.hi, -w.lo, -w.mid)
    // "4.6" under a heading in percent stands for 4.6%
    const f = (t.unit === 'plain' && t.percentRow && w.mid && Math.abs(printed / w.mid / 100 - 1) < 0.5 ? 100 : 1) / own
    return { lo: w.lo * f, mid: w.mid * f, hi: w.hi * f }
  }
  const worked = work(false)
  if (![worked.lo, worked.mid, worked.hi].every(Number.isFinite)) return { rule, verdict: 'unclear', printed, worked, gap: NaN }
  const reach = (w: Span, half: number) => w.hi >= printed - half - eps && w.lo <= printed + half + eps
  const soft = rule.kind === 'same' ? Math.max(t.soft, (get(rule.other).soft * scale(get(rule.other))) / own) : t.soft
  // In a table in thousands every amount is rounded, elsewhere only a total may miss by the last place.
  const sums = rule.kind === 'same' || !!scales?.length || additive(rule.expr)
  let verdict: Verdict = 'off'
  if (reach(worked, t.half)) verdict = 'ties'
  else if (reach(worked, Math.max(t.half, soft)) || (sums && reach(work(true), t.half))) verdict = 'rounded'
  return { rule, verdict, printed, worked, gap: verdict === 'off' ? worked.mid - printed : 0 }
}

/**
 * Costs are printed as ($67,100) in one place and $67,100 in the next, and "a fall of 10%" has no minus sign.
 * A profit that is really a loss is another matter.
 */
function mayFlip(rule: Rule, look: Look, t: Token, others: Token[]): boolean {
  // Brackets can be a habit. A minus sign in a sentence is meant.
  if (/^(?:[$€£]\s?)?[-−–]/.test(t.text) && !(t.row && (t.cost || t.falls))) return false
  if (t.falls) return true
  if (rule.kind === 'same') return t.cost || others.some((o) => o.falls || o.cost)
  if (rule.kind !== 'calc') return false
  const s = signs(rule.expr, look).filter((x) => x !== 0)
  if (!s.every((x) => x === s[0])) return false
  // Deductions added up and named as an amount, or a cost worked out as an amount and printed as a deduction
  return s[0] < 0 || t.cost
}

const COST = /\b(less|costs?|expens\w*|tax\w*|debts?|loans?|pa(?:y|id)\w*|fees?|interest|capex|capital exp\w*|sustaining|deduct\w*|rent|leases?|holdback|adjust\w*|repa\w*|liabilit\w*|commission\w*|wages?|salar\w*|remuneration|deposits?|escrow|amorti[sz]\w*|depreciation|goods sold|overhead|distributions?|dividends?|write\W?off|retained|reserve|charge\w*|penalt\w*|credit)\b/i
export const saysCost = (text: string) => COST.test(text)
export const saysLess = (text: string) => LESS.test(text)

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
