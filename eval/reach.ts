// When an input changes, does the tool reach the figures that rest on it?
//   node eval/reach.ts claude-haiku-5-5 AB
import { existsSync, readFileSync } from 'node:fs'
import { downstream } from '../src/core/check.ts'
import { readRules, settle, work } from '../src/core/tie.ts'
import { load } from './load.ts'
import { answerFile, readCopies } from './run.ts'
import { KEYS } from './score.ts'
const [model, sets] = process.argv.slice(2)
let should = 0, reached = 0, extra = 0, inputsTried = 0, whole = 0
for (const c of readCopies(sets).filter((c) => !c.key && !c.many)) {
  const file = answerFile('rules', model, c.id)
  if (!existsSync(file)) continue
  const a = JSON.parse(readFileSync(file, 'utf8'))
  const doc = await load(`scratch/pdf/${c.id}.pdf`)
  const first = readRules(a.text, doc)
  const rules = work(a.second ? settle(first, a.second, doc) : first, doc).filter((r) => r.verdict !== 'off').map((r) => r.rule)
  const figures = KEYS[c.doc]
  const marked = new Set(Object.values(figures).map((f) => f.id))
  for (const [key, f] of Object.entries(figures)) {
    if (f.role !== 'input') continue
    const want = new Set<number>()
    const seen = new Set([key])
    for (let grew = true; grew; ) {
      grew = false
      for (const [k, g] of Object.entries(figures)) if (!seen.has(k) && g.from.some((x) => seen.has(x))) { seen.add(k); want.add(g.id); grew = true }
    }
    if (!want.size) continue
    const got = new Set(downstream(f.id, rules).filter((i) => marked.has(i)))
    const hit = [...want].filter((i) => got.has(i)).length
    inputsTried++; should += want.size; reached += hit; extra += [...got].filter((i) => !want.has(i)).length
    if (hit === want.size) whole++
  }
}
console.log(`${model} ${sets}: ${inputsTried} inputs, ${reached} of ${should} dependent figures reached (${((reached / should) * 100).toFixed(1)}%), all of them for ${whole} inputs, ${extra} reached that are not marked as dependent`)
