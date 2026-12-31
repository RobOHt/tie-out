// The whole tie-out, apart from asking the model: first round, second look, final list.
import { check, type Result } from './check.ts'
import type { Doc, Token } from './pdf.ts'
import { inputs, parseRule, sensible, type Rule } from './rules.ts'

export const index = (doc: Doc) => new Map(doc.tokens.map((t) => [t.id, t]))

export function readRules(text: string, doc: Doc): Rule[] {
  const tokens = index(doc)
  const seen = new Set<string>()
  return text.split('\n').flatMap((l) => {
    const r = parseRule(l, (i) => tokens.has(i))
    if (!r || !sensible(r, (i) => tokens.get(i)!.unit)) return []
    const key = r.src.replace(/\s/g, '')
    if (seen.has(key)) return []
    seen.add(key)
    return [r]
  })
}

export const work = (rules: Rule[], doc: Doc, values?: Map<number, number>): Result[] => {
  const tokens = index(doc)
  return rules.map((r) => check(r, tokens, { scales: doc.scales, values }))
}

/** Figures a reader would expect to be checked: amounts, rates and multiples, but not dates or page numbers. */
export const matters = (t: Token) => t.unit === 'money' || t.unit === 'percent' || t.unit === 'multiple'

export function covered(rules: Rule[]): Set<number> {
  return new Set(rules.flatMap((r) => [r.id, ...inputs(r)]))
}

/** Figures that count as checked: those with a rule of their own that could be worked out. */
export const checked = (results: Result[]): Set<number> => new Set(results.filter((r) => r.verdict !== 'unclear').map((r) => r.rule.id))

export function open(doc: Doc, rules: Rule[]): Token[] {
  const used = covered(rules)
  return doc.tokens.filter((t) => matters(t) && !used.has(t.id))
}

export const show = (n: number, t: Token): string => {
  if (t.unit === 'percent') return `${Number((n * 100).toFixed(2))}%`
  const s = Number(n.toPrecision(7)).toLocaleString('en-US', { maximumFractionDigits: Math.abs(n) < 100 ? 3 : 0 })
  return t.unit === 'multiple' ? `${s}×` : s
}

export function secondLook(doc: Doc, rules: Rule[]): { broken: string[]; open: string[] } {
  const tokens = index(doc)
  const broken = work(rules, doc)
    .filter((r) => r.verdict === 'off')
    .map((r) => `${r.rule.src} | gives ${show(r.worked.mid, tokens.get(r.rule.id)!)}, printed ${tokens.get(r.rule.id)!.text}`)
  return { broken, open: open(doc, rules).map((t) => `#${t.id} ${t.text}`) }
}

export function settle(first: Rule[], answer: string, doc: Doc): Rule[] {
  const off = new Set(work(first, doc).filter((r) => r.verdict === 'off').map((r) => r.rule))
  const drop = new Set([...answer.matchAll(/^\s*drop\s+#(\d+)/gim)].map((m) => Number(m[1])))
  const kept = new Set([...answer.matchAll(/^\s*keep\s+#(\d+)/gim)].map((m) => Number(m[1])))
  const extra = readRules(answer, doc)
  const replaced = new Set(extra.filter((r) => !kept.has(r.id)).map((r) => r.id))
  const rest = first.filter((r) => !off.has(r) || kept.has(r.id) || !(drop.has(r.id) || replaced.has(r.id)))
  const have = new Set(rest.map((r) => r.src.replace(/\s/g, '')))
  return [...rest, ...extra.filter((r) => !have.has(r.src.replace(/\s/g, '')))]
}
