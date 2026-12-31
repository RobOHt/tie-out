// Makes the example on the page: report 01 with three mistakes put in on purpose, printed to PDF and read once.
//   node eval/example.ts                       writes public/example.pdf and public/example.json
//   node eval/example.ts <pdf> <out folder>    reads any other PDF and saves the reading under the hash of its text
import { createHash } from 'node:crypto'
import { createRequire } from 'node:module'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { numbered } from '../src/core/pdf.ts'
import { REVIEW, SYSTEM, ask, askReview } from '../src/core/prompt.ts'
import { readRules, secondLook, settle, show, work, index } from '../src/core/tie.ts'
import { claude } from './claude.ts'
import { load } from './load.ts'

const MODEL = 'claude-haiku-5-5'
const [given, folder] = process.argv.slice(2)
const SPOILED: [string, string][] = [
  ['968,400', '986,400'],
  ['5.1x', '5.4x'],
  ['$899,400', '$889,400'],
]

let pdf = given
if (!pdf) {
  pdf = 'public/example.pdf'
  let html = readFileSync('eval/docs/01-quillfen-valuation-report.html', 'utf8')
  for (const [was, now] of SPOILED) {
    if (!html.includes(`>${was}<`)) throw new Error(`${was} is not in the report`)
    html = html.replace(`>${was}<`, `>${now}<`)
  }
  const require = createRequire(import.meta.url)
  const { chromium } = require(process.env.PLAYWRIGHT_CORE ?? `${homedir()}/Tools/playwright-mcp/node_modules/playwright-core`)
  const browser = await chromium.launch()
  const page = await browser.newPage()
  await page.setContent(html)
  await page.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true })
  await browser.close()
}

const doc = await load(pdf)
const text = numbered(doc)
const first = await claude(MODEL, SYSTEM, ask(text))
const { broken, open } = secondLook(doc, readRules(first.text, doc))
const second = await claude(MODEL, REVIEW, askReview(text, broken, open))
const reading = { model: 'Claude Haiku 5.5', first: first.text, second: second.text }
const hash = createHash('sha256').update(text).digest('hex')
if (folder) mkdirSync(folder, { recursive: true })
writeFileSync(folder ? `${folder}/${hash}.json` : 'public/example.json', JSON.stringify(reading, null, 1))
const tokens = index(doc)
const results = work(settle(readRules(first.text, doc), second.text, doc), doc)
console.log(hash, results.length, 'rules')
for (const r of results) {
  if (r.verdict === 'off') console.log(' off', r.rule.src, '|', r.rule.why, '| printed', tokens.get(r.rule.id)!.text, 'worked', show(r.worked.mid, tokens.get(r.rule.id)!))
}
