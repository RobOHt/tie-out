// How many of the figures that can be recomputed got a rule, and whether the rule uses the right sources.
//   node eval/coverage.ts claude-haiku-5-5 AB
import { existsSync, readFileSync } from 'node:fs'
import { inputs } from '../src/core/rules.ts'
import { readRules, settle, work } from '../src/core/tie.ts'
import { load } from './load.ts'
import { answerFile, readCopies } from './run.ts'
import { KEYS } from './score.ts'
const [model, sets, take = '1'] = process.argv.slice(2)
let all = 0, ruled = 0, tied = 0, sameSources = 0
const bare: string[] = []
for (const c of readCopies(sets).filter((c) => !c.key && !c.many)) {
  const file = answerFile('rules', model, c.id, Number(take))
  if (!existsSync(file)) continue
  const a = JSON.parse(readFileSync(file, 'utf8'))
  const doc = await load(`scratch/pdf/${c.id}.pdf`)
  const first = readRules(a.text, doc)
  const results = work(a.second ? settle(first, a.second, doc) : first, doc)
  const figures = KEYS[c.doc]
  for (const [key, f] of Object.entries(figures)) {
    if (f.role === 'input') continue
    all++
    const own = results.filter((r) => r.rule.id === f.id)
    if (!own.length) { bare.push(`${c.doc} ${key}`); continue }
    ruled++
    if (own.some((r) => r.verdict === 'ties' || r.verdict === 'rounded')) tied++
    const want = new Set(f.from.map((k) => figures[k].id))
    if (own.some((r) => inputs(r.rule).every((i) => want.has(i)) || [...want].every((i) => inputs(r.rule).includes(i)))) sameSources++
  }
}
console.log(`${model} ${sets}: ${all} figures can be recomputed, ${ruled} got a rule (${((ruled / all) * 100).toFixed(1)}%), ${tied} tie, ${sameSources} from the marked sources; without: ${bare.slice(0, 12).join(', ')}`)
