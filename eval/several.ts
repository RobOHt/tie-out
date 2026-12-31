// Scores the reports with six mistakes each. A mistake is found when a finding names or uses its figure,
// or names a figure made directly from it.
//   node eval/several.ts rules claude-haiku-5-5 [take]
import { existsSync, readFileSync } from 'node:fs'
import { load } from './load.ts'
import { answerFile, readCopies, type Way } from './run.ts'
import { findings, KEYS } from './score.ts'

const [way, model, take = '1'] = process.argv.slice(2) as [Way, string, string?]
const kinds: Record<string, [number, number]> = {}
let found = 0
let all = 0
let alarms = 0
let cost = 0
let reports = 0
let complete = 0

const rows = await Promise.all(readCopies('C').map(async (c) => ({ c, doc: await load(`scratch/pdf/${c.id}.pdf`) })))
for (const { c, doc } of rows) {
  const file = answerFile(way, model, c.id, Number(take))
  if (!existsSync(file)) continue
  const a = JSON.parse(readFileSync(file, 'utf8'))
  const list = findings(way, a.text, doc, a.second)
  const figures = KEYS[c.doc]
  const explained = new Set<number>()
  let here = 0
  for (const m of c.many!) {
    const id = figures[m.key].id
    const near = new Set([id])
    for (const f of Object.values(figures)) if (f.from.includes(m.key)) near.add(f.id)
    if (m.role === 'restated') for (const k of figures[m.key].from) near.add(figures[k].id)
    const hits = list.filter((f) => f.involves.includes(id) || near.has(f.id))
    const tally = (kinds[`${m.role}, ${m.kind}`] ??= [0, 0])
    tally[1]++
    if (hits.length) {
      here++
      tally[0]++
    }
    for (const h of hits) explained.add(h.id)
    const reached = new Set([m.key])
    for (let grew = true; grew; ) {
      grew = false
      for (const [key, f] of Object.entries(figures)) {
        if (reached.has(key) || !f.from.some((x) => reached.has(x))) continue
        reached.add(key)
        explained.add(f.id)
        grew = true
      }
    }
  }
  found += here
  all += c.many!.length
  reports++
  if (here === c.many!.length) complete++
  alarms += list.filter((f) => !explained.has(f.id)).length
  cost += a.cost
}

const each = `$${(cost / reports).toFixed(4)} a report`
console.log(`${way} ${model} take ${take}: found ${found} of ${all}, all of them in ${complete} of ${reports} reports, ${alarms} false alarms, ${each}`)
const parts = Object.entries(kinds).sort().map(([k, [a, b]]) => `${k} ${a}/${b}`)
console.log(`  ${parts.join('; ')}`)
