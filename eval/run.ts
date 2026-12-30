// Asks a model about every test report and saves the answers. Finished answers are kept, so it can be stopped and started.
//   node eval/run.ts rules claude-haiku-5-5 A        the tie-out: the model writes rules, code checks them
//   node eval/run.ts direct claude-haiku-5-5 A       the plain way: the model is asked to find the wrong numbers
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { numbered } from '../src/core/pdf.ts'
import { REVIEW, SYSTEM, ask, askReview } from '../src/core/prompt.ts'
import { readRules, secondLook } from '../src/core/tie.ts'
import { claude } from './claude.ts'
import { load } from './load.ts'
import type { Copy } from './plant.ts'

export const DIRECT = `You are a careful financial analyst. You check a document before it goes to a client: every printed number has to agree with the numbers it came from and with every other place it is mentioned.

Every number in the document carries an id, written #id: in front of it. Percentages, units and brackets are as printed. Work through all tables, footnotes and sentences, recompute what can be recomputed, and allow for ordinary rounding.

Answer with one line per number that is wrong, and nothing else:
#66 | why it is wrong

List only real mistakes. If everything agrees, answer: none`

export const askDirect = (text: string) => `${text}\n\nWhich numbers are wrong?`

export type Way = 'rules' | 'direct'

export interface Saved { hash: string; text: string; second?: string; cost: number; seconds: number }

export const answerFile = (way: Way, model: string, id: string, take = 1) =>
  `eval/answers/${way}-${model}${take > 1 ? `-take${take}` : ''}/${id}.json`

export const readCopies = (sets: string) =>
  (JSON.parse(readFileSync('eval/copies.json', 'utf8')) as Copy[]).filter((c) => sets.includes(c.set))

export async function pool<T>(items: T[], size: number, work: (item: T) => Promise<void>) {
  const queue = [...items]
  const worker = async () => {
    for (let x = queue.shift(); x !== undefined; x = queue.shift()) await work(x)
  }
  await Promise.all(Array.from({ length: size }, worker))
}

if (import.meta.main) {
  const [way, model, sets, take = '1', only] = process.argv.slice(2) as [Way, string, string, string?, string?]
  const copies = readCopies(sets).filter((c) => only !== 'clean' || !c.key)
  let done = 0
  let cost = 0
  let failed = 0
  const started = Date.now()
  await pool(copies, 48, async (c) => {
    const doc = await load(`scratch/pdf/${c.id}.pdf`)
    const text = numbered(doc)
    const [system, prompt] = way === 'rules' ? [SYSTEM, ask(text)] : [DIRECT, askDirect(text)]
    const hash = createHash('sha256').update(system + prompt + (way === 'rules' ? REVIEW : '')).digest('hex').slice(0, 16)
    const file = answerFile(way, model, c.id, Number(take))
    if (existsSync(file) && JSON.parse(readFileSync(file, 'utf8')).hash === hash) {
      done++
      return
    }
    for (let tries = 0; tries < 3; tries++) {
      try {
        const a: Omit<Saved, 'hash'> = await claude(model, system, prompt)
        if (way === 'rules') {
          const { broken, open } = secondLook(doc, readRules(a.text, doc))
          if (broken.length || open.length) {
            const b = await claude(model, REVIEW, askReview(text, broken, open))
            a.second = b.text
            a.cost += b.cost
            a.seconds += b.seconds
          }
        }
        mkdirSync(dirname(file), { recursive: true })
        writeFileSync(file, JSON.stringify({ hash, ...a }))
        cost += a.cost
        done++
        return
      } catch (e) {
        if (tries === 2) {
          failed++
          console.log(c.id, String(e).slice(0, 200))
        }
      }
    }
  })
  const seconds = ((Date.now() - started) / 1000).toFixed(0)
  console.log(`${way} ${model} ${sets}: ${done} of ${copies.length} answered, ${failed} failed, $${cost.toFixed(2)}, ${seconds} s`)
}
