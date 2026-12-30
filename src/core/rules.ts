// The small language the model answers in, and its parser.
//   #32 = #20 + #23 + #26 | why        a figure and the sum it should come from
//   #103 ~ #95 | why                   the same figure printed again
//   #94 in #68..#69 | why              the text claims one figure lies inside a range
// A model can only point at printed numbers. Any other constant than the few below is refused.

export type Expr =
  | { k: 'ref'; id: number }
  | { k: 'const'; v: number }
  | { k: 'op'; op: '+' | '-' | '*' | '/'; a: Expr; b: Expr }
  | { k: 'neg'; a: Expr }
  | { k: 'fn'; fn: Fn; args: Expr[] }

export type Fn = 'sum' | 'avg' | 'median' | 'min' | 'max' | 'count' | 'pctl' | 'abs' | 'pow'
const FUNCTIONS: Fn[] = ['sum', 'avg', 'median', 'min', 'max', 'count', 'pctl', 'abs', 'pow']
const CONSTANTS = new Set([0, 1, 2, 3, 4, 12, 25, 50, 52, 75, 100, 365, 1000, 1e6, 0.25, 0.5, 0.75])

export type Rule =
  | { kind: 'calc'; id: number; expr: Expr; src: string; why: string }
  | { kind: 'same'; id: number; other: number; src: string; why: string }
  | { kind: 'within'; id: number; lo: number; hi: number; src: string; why: string }

/** A year is never the same figure as an amount, and a rate is never the same figure as a price. */
export function sensible(rule: Rule, unit: (id: number) => string): boolean {
  if (rule.kind === 'calc') return !(rule.expr.k === 'const')
  const own = unit(rule.id)
  return inputs(rule).every((i) => own === unit(i) || (own !== 'year' && unit(i) !== 'year' && (own === 'plain' || unit(i) === 'plain')))
}

export function parseRule(raw: string, known: (id: number) => boolean): Rule | null {
  const line = raw.trim().replace(/^[-*•]\s+/, '').replace(/^`|`$/g, '')
  if (!line.startsWith('#')) return null
  const bar = line.indexOf('|')
  const src = (bar < 0 ? line : line.slice(0, bar)).trim()
  const why = bar < 0 ? '' : line.slice(bar + 1).trim().slice(0, 160)
  let m: RegExpMatchArray | null
  if ((m = src.match(/^#(\d+)\s*~\s*#(\d+)$/))) {
    const [id, other] = [+m[1], +m[2]]
    return id !== other && known(id) && known(other) ? { kind: 'same', id, other, src, why } : null
  }
  if ((m = src.match(/^#(\d+)\s+in\s+#(\d+)\s*\.\.\s*#(\d+)$/))) {
    const [id, lo, hi] = [+m[1], +m[2], +m[3]]
    return [id, lo, hi].every(known) ? { kind: 'within', id, lo, hi, src, why } : null
  }
  if (!(m = src.match(/^#(\d+)\s*=\s*(.+)$/))) return null
  const id = +m[1]
  if (!known(id)) return null
  try {
    const expr = parseExpr(m[2])
    const ids = refs(expr)
    if (!ids.length || ids.includes(id) || !ids.every(known)) return null
    if (expr.k === 'ref') return { kind: 'same', id, other: expr.id, src, why }
    return { kind: 'calc', id, expr, src, why }
  } catch {
    return null
  }
}

export function refs(e: Expr): number[] {
  switch (e.k) {
    case 'ref': return [e.id]
    case 'const': return []
    case 'neg': return refs(e.a)
    case 'op': return [...refs(e.a), ...refs(e.b)]
    case 'fn': return e.args.flatMap(refs)
  }
}

export function inputs(r: Rule): number[] {
  return r.kind === 'calc' ? [...new Set(refs(r.expr))] : r.kind === 'same' ? [r.other] : [r.lo, r.hi]
}

function parseExpr(src: string): Expr {
  const toks = src.match(/#\d+|\d+(?:\.\d+)?%?|[a-z]+|[-+*/(),]|\S/gi) ?? []
  let i = 0
  const peek = () => toks[i]
  const take = (want?: string) => {
    const t = toks[i++]
    if (t === undefined || (want && t !== want)) throw new Error('syntax')
    return t
  }
  const sum = (): Expr => {
    let a = product()
    while (peek() === '+' || peek() === '-') a = { k: 'op', op: take() as '+' | '-', a, b: product() }
    return a
  }
  const product = (): Expr => {
    let a = atom()
    while (peek() === '*' || peek() === '/') a = { k: 'op', op: take() as '*' | '/', a, b: atom() }
    return a
  }
  const atom = (): Expr => {
    const t = take()
    if (t === '-') return { k: 'neg', a: atom() }
    if (t === '(') { const e = sum(); take(')'); return e }
    if (t[0] === '#') return { k: 'ref', id: +t.slice(1) }
    if (/^\d/.test(t)) {
      const v = Number(t.replace('%', ''))
      if (t.endsWith('%') || !CONSTANTS.has(v)) throw new Error('constant')
      return { k: 'const', v }
    }
    const fn = t.toLowerCase() as Fn
    if (!FUNCTIONS.includes(fn)) throw new Error('function')
    take('(')
    const args = [sum()]
    while (peek() === ',') { take(); args.push(sum()) }
    take(')')
    if ((fn === 'pctl' && args.length < 3) || (fn === 'pow' && args.length !== 2)) throw new Error('arguments')
    return { k: 'fn', fn, args }
  }
  const e = sum()
  if (i !== toks.length) throw new Error('trailing')
  return e
}
