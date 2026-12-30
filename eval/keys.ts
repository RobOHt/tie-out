// Finds which printed number belongs to which marked figure, by changing one figure at a time and looking at what moves.
import { createRequire } from 'node:module'
import { readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import * as pdfjs from 'pdfjs-dist/legacy/build/pdf.mjs'
import { readPdf } from '../src/core/pdf.ts'
const require = createRequire(import.meta.url)
const { chromium } = require(process.env.PLAYWRIGHT_CORE ?? `${homedir()}/Tools/playwright-mcp/node_modules/playwright-core`)
const browser = await chromium.launch()
const out: Record<string, Record<string, { id: number; role: string; from: string[] }>> = {}
const files = readdirSync('eval/docs').filter((f) => f.endsWith('.html')).sort()
const unsure: string[] = []
const work = files.flatMap((file) => {
  const html = readFileSync(`eval/docs/${file}`, 'utf8')
  const doc = file.replace('.html', '')
  out[doc] = {}
  return [...html.matchAll(/<span data-n="([^"]+)" data-k="([^"]+)" data-from="([^"]*)">([^<]+)<\/span>/g)].map((m) => ({ doc, html, whole: m[0], key: m[1], role: m[2], from: m[3].split(',').filter(Boolean), text: m[4] }))
})
const read = async (bytes: Uint8Array) => (await readPdf(await pdfjs.getDocument({ data: new Uint8Array(bytes), verbosity: 0 }).promise)).tokens
const base = new Map<string, Promise<Awaited<ReturnType<typeof read>>>>()
await Promise.all(Array.from({ length: 8 }, async () => {
  const page = await browser.newPage()
  const print = async (html: string) => { await page.setContent(html); return read(await page.pdf({ preferCSSPageSize: true })) }
  for (let w = work.shift(); w; w = work.shift()) {
    if (!base.has(w.doc)) base.set(w.doc, print(w.html))
    const before = await base.get(w.doc)!
    const first = w.text.search(/\d/)
    const flipped = w.text.replace(/\d/g, (d, at) => (at === first ? String((Number(d) % 9) + 1) : String((Number(d) + 1) % 10)))
    const after = await print(w.html.replace(w.whole, w.whole.replace(`>${w.text}<`, `>${flipped}<`)))
    const moved = before.length === after.length ? after.filter((t, i) => t.text !== before[i].text) : []
    if (moved.length === 1) out[w.doc][w.key] = { id: moved[0].id, role: w.role, from: w.from }
    else unsure.push(`${w.doc} ${w.key} ${w.text} ${moved.length}`)
  }
}))
await browser.close()
writeFileSync('eval/keys.json', JSON.stringify(out))
console.log(Object.values(out).reduce((s, k) => s + Object.keys(k).length, 0), 'mapped,', unsure.length, 'not', unsure.slice(0, 5))
