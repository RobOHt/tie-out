// Loads a PDF in the browser and has it read: from a saved reading when there is one, else by the live model.
import * as pdfjs from 'pdfjs-dist/legacy/build/pdf.mjs'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'
import { readPdf, numbered, type Doc } from '../core/pdf.ts'
import type { Rule } from '../core/rules.ts'
import { matters, readRules, secondLook, settle } from '../core/tie.ts'

pdfjs.GlobalWorkerOptions.workerSrc = workerUrl

export type Pdf = pdfjs.PDFDocumentProxy
export interface Opened { pdf: Pdf; doc: Doc }
export interface Reading { model: string; first: string; second?: string }

export class Trouble extends Error {}

const MAX_BYTES = 15 * 1024 * 1024

export async function openPdf(bytes: ArrayBuffer): Promise<Opened> {
  if (bytes.byteLength > MAX_BYTES) throw new Trouble('That file is larger than 15 MB. A shorter report will work.')
  let pdf: Pdf
  try {
    pdf = await pdfjs.getDocument({ data: new Uint8Array(bytes), verbosity: 0 }).promise
  } catch (e) {
    const locked = (e as Error).name === 'PasswordException'
    throw new Trouble(locked ? 'That PDF has a password. Save a copy without one and open that.' : 'That file does not open as a PDF.')
  }
  const doc = await readPdf(pdf)
  if (!doc.tokens.some(matters)) throw new Trouble('No figures found in the text. A scanned PDF has to go through text recognition first.')
  return { pdf, doc }
}

async function sha256(text: string): Promise<string> {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
  return [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('')
}

export async function savedReading(doc: Doc): Promise<Reading | null> {
  const r = await fetch(`/api/read?text=${await sha256(numbered(doc))}`).catch(() => null)
  return r?.ok ? r.json() : null
}

/** Asks the live model and reports the rules as they are written. */
export async function readLive(doc: Doc, signal: AbortSignal, step: (rules: Rule[], stage: 'first' | 'second') => void): Promise<{ rules: Rule[]; reviewed: boolean }> {
  const text = numbered(doc)
  const first = await stream({ text }, signal, (sofar) => step(readRules(sofar, doc), 'first'))
  const rules = readRules(first, doc)
  if (!rules.length) throw new Trouble('The model found nothing to check in this document. Trying again sometimes helps.')
  const { broken, open } = secondLook(doc, rules)
  step(rules, 'second')
  if (!broken.length && !open.length) return { rules, reviewed: true }
  try {
    return { rules: settle(rules, await stream({ text, broken: broken.slice(0, 100), open: open.slice(0, 200) }, signal, () => {}), doc), reviewed: true }
  } catch (e) {
    if (signal.aborted) throw e
    return { rules, reviewed: false }
  }
}

async function stream(body: object, signal: AbortSignal, step: (sofar: string) => void): Promise<string> {
  const r = await fetch('/api/read', { method: 'POST', signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).catch((e) => {
    if (signal.aborted) throw e
    throw new Trouble('The page could not reach its server. Check the connection and try again.')
  })
  if (!r.ok || !r.body) {
    const said = await r.json().catch(() => null)
    throw new Trouble(said?.problem ?? 'The model did not answer. Please try again.')
  }
  const reader = r.body.pipeThrough(new TextDecoderStream()).getReader()
  let all = ''
  for (let p = await reader.read(); !p.done; p = await reader.read()) {
    all += p.value
    const end = all.lastIndexOf('\n')
    if (end > 0 && p.value.includes('\n')) step(all.slice(0, end))
  }
  return all
}
