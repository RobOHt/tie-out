// Turns a PDF's text layer into lines, and every number on them into a numbered token with a place on the page.
import { findNumbers, type Printed } from './numbers.ts'

export interface Box { x: number; y: number; w: number; h: number }

export interface Token extends Printed {
  id: number
  page: number
  line: number
  /** stands in a table row */
  row: boolean
  box: Box
}

export interface Line { page: number; text: string }

export interface Doc {
  pages: { width: number; height: number }[]
  lines: Line[]
  tokens: Token[]
  /** some of its tables are in thousands */
  thousands: boolean
}

interface Item { str: string; x: number; y: number; w: number; h: number }

export const MAX_PAGES = 40

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export async function readPdf(pdf: any): Promise<Doc> {
  const doc: Doc = { pages: [], lines: [], tokens: [], thousands: false }
  for (let p = 1; p <= Math.min(pdf.numPages, MAX_PAGES); p++) {
    const page = await pdf.getPage(p)
    const view = page.getViewport({ scale: 1 })
    doc.pages.push({ width: view.width, height: view.height })
    const content = await page.getTextContent()
    const items: Item[] = []
    for (const it of content.items) {
      if (!('str' in it) || !it.str.trim()) continue
      const [x, y] = view.convertToViewportPoint(it.transform[4], it.transform[5])
      const h = Math.hypot(it.transform[2], it.transform[3]) || it.height
      items.push({ str: it.str, x, y, w: it.width, h })
    }
    for (const row of rows(items)) addLine(doc, p, row)
  }
  doc.thousands = doc.lines.some((l) => /thousand|[$(]\s?000s?\b|\$K\b/i.test(l.text))
  return doc
}

function rows(items: Item[]): Item[][] {
  const sorted = [...items].sort((a, b) => a.y - b.y || a.x - b.x)
  const out: Item[][] = []
  for (const it of sorted) {
    const row = out.findLast((r) => Math.abs(r[0].y - it.y) < Math.min(r[0].h, it.h) * 0.45)
    if (row) row.push(it)
    else out.push([it])
  }
  return out.map((r) => r.sort((a, b) => a.x - b.x))
}

function addLine(doc: Doc, page: number, row: Item[]) {
  let text = ''
  const from: { item: Item; at: number }[] = []
  let prev: Item | undefined
  for (const it of row) {
    if (prev) {
      const gap = it.x - (prev.x + prev.w)
      if (gap > it.h * 1.6) text += ' | '
      else if (gap > it.h * 0.12 && !/\s$/.test(text) && !/^\s/.test(it.str)) text += ' '
    }
    from.push({ item: it, at: text.length })
    text += it.str
    prev = it
  }
  const line = doc.lines.length
  doc.lines.push({ page, text })
  for (const n of findNumbers(text)) {
    doc.tokens.push({ ...n, id: doc.tokens.length + 1, page, line, row: text.includes(' | '), box: boxOf(from, n.start, n.end) })
  }
}

/** Rough letter widths of an ordinary typeface. The text layer only gives the width of a whole run. */
function width(s: string): number {
  let w = 0
  for (const c of s) w += /[ .,;:'’|!iljtfI()[\]]/.test(c) ? 0.29 : /[mwMW%—]/.test(c) ? 0.86 : /[A-Z&×+=]/.test(c) ? 0.68 : /[0-9$€£]/.test(c) ? 0.56 : 0.5
  return w
}

function boxOf(from: { item: Item; at: number }[], start: number, end: number): Box {
  let x0 = Infinity, x1 = -Infinity, y = 0, h = 0
  for (const { item, at } of from) {
    const a = Math.max(start, at), b = Math.min(end, at + item.str.length)
    if (a >= b) continue
    const per = item.w / (width(item.str) || 1)
    x0 = Math.min(x0, item.x + width(item.str.slice(0, a - at)) * per)
    x1 = Math.max(x1, item.x + width(item.str.slice(0, b - at)) * per)
    y = item.y
    h = Math.max(h, item.h)
  }
  return { x: x0, y: y - h * 0.8, w: x1 - x0, h }
}

/** The document as the model sees it. Every number carries its id, so the model points and never retypes. */
export function numbered(doc: Doc): string {
  const byLine = Map.groupBy(doc.tokens, (t) => t.line)
  let page = 0
  const out: string[] = []
  doc.lines.forEach((l, i) => {
    if (l.page !== page) { page = l.page; out.push(`--- page ${page} ---`) }
    let text = l.text
    for (const t of [...(byLine.get(i) ?? [])].reverse()) text = `${text.slice(0, t.start)}#${t.id}:${text.slice(t.start)}`
    out.push(text)
  })
  return out.join('\n')
}
