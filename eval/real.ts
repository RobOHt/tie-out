// Runs both ways over a folder of real PDFs and prints what each one flags, for a person to judge.
//   node eval/real.ts <folder> <rules|direct> <model> [take]
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { numbered } from '../src/core/pdf.ts'
import { REVIEW, SYSTEM, ask, askReview } from '../src/core/prompt.ts'
import { matters, open, readRules, secondLook, settle, work } from '../src/core/tie.ts'
import { claude } from './claude.ts'
import { load } from './load.ts'
import { askDirect, DIRECT, type Way } from './run.ts'
import { findings } from './score.ts'

const [folder, way, model, take = '1'] = process.argv.slice(2) as [string, Way, string, string?]
const out = `${folder}/answers`
mkdirSync(out, { recursive: true })

await Promise.all(
  readdirSync(folder).filter((f) => f.endsWith('.pdf')).map(async (f) => {
    const doc = await load(`${folder}/${f}`)
    const text = numbered(doc)
    const file = `${out}/${f.replace('.pdf', '')}-${way}-${model}-${take}.json`
    if (!existsSync(file)) {
      const a: { text: string; cost: number; seconds: number; second?: string } =
        way === 'rules' ? await claude(model, SYSTEM, ask(text)) : await claude(model, DIRECT, askDirect(text))
      if (way === 'rules') {
        const { broken, open: rest } = secondLook(doc, readRules(a.text, doc))
        const b = await claude(model, REVIEW, askReview(text, broken, rest))
        a.second = b.text
        a.cost += b.cost
        a.seconds += b.seconds
      }
      writeFileSync(file, JSON.stringify(a))
    }
    const a = JSON.parse(readFileSync(file, 'utf8'))
    const list = findings(way, a.text, doc, a.second)
    let extra = ''
    if (way === 'rules') {
      const rules = settle(readRules(a.text, doc), a.second ?? '', doc)
      const results = work(rules, doc)
      const figures = doc.tokens.filter(matters).length
      extra = `, ${results.length} rules, ${figures - open(doc, rules).length} of ${figures} figures used`
    }
    const notes = list.map((x) => `\n   p${doc.tokens[x.id - 1].page} ${x.note}`).join('')
    console.log(`\n== ${f} ${way} ${model} ${take}: ${list.length} flagged, $${a.cost.toFixed(3)}, ${a.seconds.toFixed(0)} s${extra}${notes}`)
  }),
)
