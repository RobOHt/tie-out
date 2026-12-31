// Prints every test report to PDF, and copies of it with exactly one wrong number. Seeded, so it always makes the same copies.
//   node eval/plant.ts
import { createRequire } from 'node:module'
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
const require = createRequire(import.meta.url)
const { chromium } = require(process.env.PLAYWRIGHT_CORE ?? `${homedir()}/Tools/playwright-mcp/node_modules/playwright-core`)

export type Kind = 'swapped digits' | 'old version' | 'last digit'
export interface Slip { key: string; role: string; kind: Kind; was: string; now: string }
export interface Copy extends Partial<Slip> { id: string; doc: string; set: 'A' | 'B' | 'C'; many?: Slip[] }

const marked = (html: string) =>
  [...html.matchAll(/<span data-n="([^"]+)" data-k="([^"]+)" data-from="([^"]*)">([^<]+)<\/span>/g)]
    .map((m) => ({ whole: m[0], key: m[1], role: m[2], from: m[3].split(',').filter(Boolean), text: m[4] }))

function random(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

function reprint(text: string, digits: string): string {
  let i = 0
  return text.replace(/\d/g, () => digits[i++])
}

export function spoil(text: string, kind: Kind, rnd: () => number): string | null {
  const d = text.replace(/\D/g, '')
  if (!d || Number(d) === 0) return null
  let out: string
  if (kind === 'swapped digits') {
    const spots = [...d].slice(0, -1).map((c, i) => (c !== d[i + 1] && !(i === 0 && d[1] === '0') ? i : -1)).filter((i) => i >= 0)
    if (!spots.length) return null
    const i = spots[Math.floor(rnd() * spots.length)]
    out = d.slice(0, i) + d[i + 1] + d[i] + d.slice(i + 2)
  } else if (kind === 'old version') {
    // a draft figure from before some input changed: 3 to 12% away, same number of zeros at the end
    const zeros = d.length - d.replace(/0+$/, '').length
    const f = 1 + (rnd() < 0.5 ? -1 : 1) * (0.03 + rnd() * 0.09)
    out = String(Math.round((Number(d) * f) / 10 ** zeros) * 10 ** zeros).padStart(d.length, '0')
  } else {
    const zeros = d.length - d.replace(/0+$/, '').length
    const step = (2 + Math.floor(rnd() * 3)) * (rnd() < 0.5 ? -1 : 1)
    out = String(Number(d) + step * 10 ** zeros).padStart(d.length, '0')
  }
  if (out.length !== d.length || out === d || out[0] === '-') return null
  return reprint(text, out)
}

const KINDS: Kind[] = ['swapped digits', 'old version', 'last digit']

if (import.meta.main) {
  const files = readdirSync('eval/docs').filter((f) => f.endsWith('.html')).sort()
  mkdirSync('scratch/pdf', { recursive: true })
  const copies: Copy[] = []
  const jobs: { id: string; html: string }[] = []
  files.forEach((file, n) => {
    const html = readFileSync(`eval/docs/${file}`, 'utf8')
    const doc = file.replace('.html', '')
    const set = n < 12 ? 'A' : 'B'
    copies.push({ id: doc, doc, set })
    jobs.push({ id: doc, html })
    const spans = [...html.matchAll(/<span data-n="([^"]+)" data-k="([^"]+)" data-from="([^"]*)">([^<]+)<\/span>/g)]
      .map((m) => ({ whole: m[0], key: m[1], role: m[2], from: m[3].split(',').filter(Boolean), text: m[4] }))
    const feeds = new Set(spans.filter((s) => s.role !== 'input').flatMap((s) => s.from))
    const rnd = random(1000 + n)
    const used = new Set<string>()
    const roles = ['derived', 'restated', 'derived', 'input']
    for (let i = 0; i < 4; i++) {
      const pool = spans.filter((s) => s.role === roles[i] && !used.has(s.key) && (s.role !== 'input' || feeds.has(s.key)))
      for (let tries = 0; tries < 60 && pool.length; tries++) {
        const s = pool[Math.floor(rnd() * pool.length)]
        const kind = KINDS[(n + i) % 3]
        const now = spoil(s.text, kind, rnd)
        if (!now) continue
        used.add(s.key)
        const id = `${doc}__${i + 1}`
        copies.push({ id, doc, set, key: s.key, role: s.role, kind, was: s.text, now })
        jobs.push({ id, html: html.replace(s.whole, s.whole.replace(`>${s.text}<`, `>${now}<`)) })
        break
      }
    }
  })
  // One more copy of each report with six mistakes at once, no two on the same figure or its direct sources.
  files.forEach((file, n) => {
    let html = readFileSync(`eval/docs/${file}`, 'utf8')
    const doc = file.replace('.html', '')
    const spans = marked(html).filter((s) => s.role !== 'input')
    const rnd = random(5000 + n)
    const many: Slip[] = []
    const near = new Set<string>()
    for (let tries = 0; tries < 400 && many.length < 6; tries++) {
      const s = spans[Math.floor(rnd() * spans.length)]
      if (near.has(s.key) || s.from.some((f) => near.has(f))) continue
      const kind = KINDS[many.length % 3]
      const now = spoil(s.text, kind, rnd)
      if (!now) continue
      for (const k of [s.key, ...s.from]) near.add(k)
      for (const o of spans) if (o.from.includes(s.key)) near.add(o.key)
      html = html.replace(s.whole, s.whole.replace(`>${s.text}<`, `>${now}<`))
      many.push({ key: s.key, role: s.role, kind, was: s.text, now })
    }
    const id = `${doc}__six`
    copies.push({ id, doc, set: 'C', many })
    jobs.push({ id, html })
  })
  const browser = await chromium.launch()
  const queue = [...jobs]
  await Promise.all(Array.from({ length: 6 }, async () => {
    const page = await browser.newPage()
    for (let j = queue.shift(); j; j = queue.shift()) {
      await page.setContent(j.html)
      await page.pdf({ path: `scratch/pdf/${j.id}.pdf`, preferCSSPageSize: true, printBackground: true })
    }
  }))
  await browser.close()
  writeFileSync('eval/copies.json', JSON.stringify(copies, null, 1))
  console.log(copies.length, 'PDFs,', copies.filter((c) => c.key).length, 'with one wrong number')
}
