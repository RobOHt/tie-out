import type { Doc, Token } from '../core/pdf.ts'

/** What a figure is called: the start of its table row, or the words around it. */
export function nameOf(doc: Doc, t: Token): string {
  const line = doc.lines[t.line].text
  if (t.row) {
    const cells = line.split(' | ')
    const first = cells[0].trim()
    let at = 0
    let own = ''
    for (const c of cells) {
      if (t.start >= at && t.start < at + c.length) { own = c; break }
      at += c.length + 3
    }
    // Two small tables side by side: the label may stand in the cell just before the figure
    const here = cells.indexOf(own)
    const before = cells[here - 1]?.trim() ?? ''
    const second = cells.slice(1, here - 1).some((c) => /\d/.test(c))
    const label = second && /[A-Za-z]{3}/.test(before) ? before : first
    if (/[A-Za-z]/.test(label) && label !== own.trim()) return tidy(label)
  }
  let before = line.slice(0, t.start).split(/[.;|]\s/).pop()!.trim()
  const above = doc.lines[t.line - 1]
  if (before.split(/\s+/).length < 4 && before === line.slice(0, t.start).trim() && above?.page === t.page && !above.text.includes(' | ')) {
    before = `${above.text.split(/[.;]\s/).pop()!.trim()} ${before}`.trim()
  }
  const words = before.split(/\s+/).slice(-6).join(' ')
  const after = line.slice(t.end).split(/[.;|]\s/)[0].trim().split(/\s+/).slice(0, words ? 3 : 6).join(' ')
  return tidy([words, '…', after].join(' ').trim()) || 'Figure'
}

const tidy = (s: string) => {
  const cut = s.length > 74 ? `${s.slice(0, 72).trimEnd()}…` : s
  return cut.charAt(0).toUpperCase() + cut.slice(1)
}

export const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`
