import { readFileSync } from 'node:fs'
import * as pdfjs from 'pdfjs-dist/legacy/build/pdf.mjs'
import { readPdf, type Doc } from '../src/core/pdf.ts'

export async function load(path: string): Promise<Doc> {
  const pdf = await pdfjs.getDocument({ data: new Uint8Array(readFileSync(path)), verbosity: 0 }).promise
  return readPdf(pdf)
}
