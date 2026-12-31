// Scores saved answers. A planted mistake counts as caught when a finding involves the changed number,
// and as pinned when that number itself is named. Everything flagged in a clean report is a false alarm.
//   node eval/score.ts rules claude-haiku-5-5 A [take] [-v]
import { existsSync, readFileSync } from 'node:fs'
import type { Doc } from '../src/core/pdf.ts'
import { inputs } from '../src/core/rules.ts'
import { readRules, settle, work } from '../src/core/tie.ts'
import { load } from './load.ts'
import type { Copy } from './plant.ts'
import { answerFile, readCopies, type Way } from './run.ts'

export const KEYS: Record<string, Record<string, { id: number; role: string; from: string[] }>> = JSON.parse(readFileSync('eval/keys.json', 'utf8'))

export interface Finding {
  id: number
  involves: number[]
  note: string
}

export interface Row {
  copy: Copy
  caught: boolean
  pinned: boolean
  alarms: number
  cost: number
  seconds: number
}

export function findings(way: Way, text: string, doc: Doc, second?: string): Finding[] {
  const tokens = new Map(doc.tokens.map((t) => [t.id, t]))
  const lines = text.split('\n')
  if (way === 'direct') {
    return lines.flatMap((l) => {
      const m = l.trim().match(/^[-*]?\s*#(\d+)/)
      if (!m || !tokens.has(Number(m[1]))) return []
      const involves = [...l.matchAll(/#(\d+)/g)].map((x) => Number(x[1]))
      return [{ id: Number(m[1]), involves, note: l.trim() }]
    })
  }
  const first = readRules(text, doc)
  return work(second ? settle(first, second, doc) : first, doc)
    .filter((r) => r.verdict === 'off')
    .map((r) => ({
      id: r.rule.id,
      involves: [r.rule.id, ...inputs(r.rule)],
      note: `${r.rule.src} | ${r.rule.why} | printed ${tokens.get(r.rule.id)!.text}, worked ${Number(r.worked.mid.toPrecision(6))}`,
    }))
}

export async function score(way: Way, model: string, sets: string, take = 1, verbose = false, flag = ''): Promise<Row[]> {
  const copies = readCopies(sets)
  const rows: Row[] = []
  const needed = [...new Set(copies.flatMap((c) => [c.id, c.doc]))]
  const loaded = await Promise.all(needed.map(async (id) => [id, await load(`scratch/pdf/${id}.pdf`)] as const))
  const docs = new Map(loaded)
  for (const copy of copies) {
    const file = answerFile(way, model, copy.id, take)
    if (!existsSync(file)) continue
    const a = JSON.parse(readFileSync(file, 'utf8'))
    const doc = docs.get(copy.id)!
    const original = docs.get(copy.doc)!
    const found = findings(way, a.text, doc, flag === 'first' ? undefined : a.second)
    const changed = copy.key ? (doc.tokens.find((t, i) => t.text !== original.tokens[i]?.text)?.id ?? -1) : -1
    // Changing an input breaks the figures made from it, so naming one of those is a catch as well.
    const near = new Set([changed])
    const after = new Set<number>()
    if (copy.key) {
      const figures = KEYS[copy.doc]
      for (const f of Object.values(figures)) if (f.from.includes(copy.key)) near.add(f.id)
      // Figures further down follow from the mistake too. Naming only those is no catch, but no false alarm either.
      const reached = new Set([copy.key])
      for (let grew = true; grew; ) {
        grew = false
        for (const [k, f] of Object.entries(figures)) {
          if (reached.has(k) || !f.from.some((x) => reached.has(x))) continue
          reached.add(k)
          after.add(f.id)
          grew = true
        }
      }
      if (copy.role === 'restated') for (const k of figures[copy.key].from) near.add(figures[k].id)
    }
    const hits = found.filter((f) => f.involves.includes(changed) || near.has(f.id))
    const rest = found.filter((f) => !hits.includes(f) && !after.has(f.id))
    rows.push({
      copy,
      caught: hits.length > 0,
      pinned: found.some((f) => f.id === changed),
      alarms: rest.length,
      cost: a.cost,
      seconds: a.seconds,
    })
    if (!verbose) continue
    if (copy.key && !hits.length) {
      console.log(`MISSED ${copy.id} ${copy.role} ${copy.kind} ${copy.was} -> ${copy.now} (#${changed})`)
    }
    for (const f of rest) console.log(`ALARM  ${copy.id} ${f.note}`)
  }
  return rows
}

if (import.meta.main) {
  const [way, model, sets, take = '1', flag, which] = process.argv.slice(2) as [Way, string, string, string?, string?, string?]
  const rows = await score(way, model, sets, Number(take), flag === '-v', which)
  const planted = rows.filter((r) => r.copy.key)
  const clean = rows.filter((r) => !r.copy.key)
  const caught = (rs: Row[]) => rs.filter((r) => r.caught).length
  const pinned = planted.filter((r) => r.pinned).length
  console.log(`${way} ${model} set ${sets}: caught ${caught(planted)} of ${planted.length}, named the exact number in ${pinned}`)
  for (const k of ['swapped digits', 'old version', 'last digit', 'wrong sign', 'a thousand times off']) {
    const rs = planted.filter((r) => r.copy.kind === k)
    if (!rs.length) continue
    console.log(`  ${k.padEnd(20)} ${caught(rs)} of ${rs.length}`)
  }
  for (const k of ['derived', 'restated', 'input']) {
    const rs = planted.filter((r) => r.copy.role === k)
    console.log(`  ${k.padEnd(20)} ${caught(rs)} of ${rs.length}`)
  }
  const total = (f: (r: Row) => number) => rows.reduce((s, r) => s + f(r), 0)
  const cleanAlarms = clean.filter((r) => r.alarms > 0).length
  const allAlarms = rows.filter((r) => r.alarms > 0).length
  console.log(`  false alarms in ${cleanAlarms} of ${clean.length} clean reports, ${allAlarms} of ${rows.length} copies in all`)
  console.log(`  $${(total((r) => r.cost) / rows.length).toFixed(4)} and ${(total((r) => r.seconds) / rows.length).toFixed(0)} s a report`)
}
