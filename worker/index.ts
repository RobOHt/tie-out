// The live half: serves the page, asks the model, and passes its answer on as it is written.
// Uploaded documents are never stored. The PDF stays in the browser and only its numbered text passes through here.
import { DurableObject } from 'cloudflare:workers'
import { REVIEW, SYSTEM, ask, askReview } from '../src/core/prompt.ts'

interface Env {
  ASSETS: Fetcher
  AI: Ai
  READ: KVNamespace
  METER: DurableObjectNamespace<Meter>
  LIMITER: RateLimit
}

const MODEL = '@cf/thinkingmachines/inkling-2-small'
// The free allowance is 10,000 a day for the whole account. A document costs roughly 1,000.
const DAILY_NEURONS = 7000
const MAX_TEXT = 60_000
const MAX_PDF = 8 * 1024 * 1024

/** Reports published on the web that the page may open by link. Fetched when asked for, never kept. */
const SHELF: Record<string, string> = {
  'succession-sample': 'https://valuation.withsuccession.com/documents/sample-valuation-report.pdf',
}

export class Meter extends DurableObject<Env> {
  async used(day: string): Promise<number> {
    return (await this.ctx.storage.get<number>(day)) ?? 0
  }
  async add(day: string, neurons: number): Promise<void> {
    await this.ctx.storage.put(day, (await this.used(day)) + neurons)
  }
}

const today = () => new Date().toISOString().slice(0, 10)
const problem = (message: string, status: number) =>
  Response.json({ problem: message }, { status, headers: { 'Cache-Control': 'no-store' } })

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const url = new URL(request.url)
    if (url.pathname === '/api/read' && request.method === 'GET') return saved(url, env)
    if (url.pathname === '/api/read' && request.method === 'POST') return read(request, env, ctx)
    if (url.pathname.startsWith('/api/shelf/')) return shelf(url.pathname.slice('/api/shelf/'.length))
    if (url.pathname.startsWith('/api/')) return problem('Nothing here.', 404)
    const page = await env.ASSETS.fetch(request)
    if (page.status !== 200 || !url.pathname.startsWith('/assets/')) return page
    const kept = new Response(page.body, page)
    kept.headers.set('Cache-Control', 'public, max-age=31536000, immutable')
    return kept
  },
}

/** Readings made ahead of time for the reports on the shelf, looked up by the hash of the text. */
async function saved(url: URL, env: Env): Promise<Response> {
  const hash = url.searchParams.get('text') ?? ''
  if (!/^[0-9a-f]{64}$/.test(hash)) return problem('That is not a hash.', 400)
  const found = await env.READ.get(hash)
  return found ? new Response(found, { headers: { 'Content-Type': 'application/json' } }) : problem('Not read before.', 404)
}

async function shelf(name: string): Promise<Response> {
  const from = Object.hasOwn(SHELF, name) ? SHELF[name] : undefined
  if (!from) return problem('No such report.', 404)
  const got = await fetch(from, { signal: AbortSignal.timeout(15_000) }).catch(() => null)
  const type = got?.headers.get('Content-Type') ?? ''
  if (!got?.ok || !type.includes('pdf')) return problem('The report could not be fetched from its own site.', 502)
  if (Number(got.headers.get('Content-Length') ?? 0) > MAX_PDF) return problem('That report is too large.', 413)
  return new Response(got.body, { headers: { 'Content-Type': 'application/pdf', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } })
}

interface Ask {
  text?: unknown
  broken?: unknown
  open?: unknown
}

const strings = (x: unknown): string[] | null =>
  Array.isArray(x) && x.length <= 400 && x.every((s) => typeof s === 'string' && s.length <= 600) ? (x as string[]) : null

async function read(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
  const body = await request.json<Ask>().catch(() => null)
  const text = body?.text
  if (typeof text !== 'string' || text.length < 40) return problem('There was no text to read.', 400)
  if (text.length > MAX_TEXT) return problem('That document is too long for the free model here. About 15 pages is the most.', 413)
  const second = body?.broken !== undefined
  const broken = strings(body?.broken ?? [])
  const open = strings(body?.open ?? [])
  if (!broken || !open) return problem('That request does not look right.', 400)

  const { success } = await env.LIMITER.limit({ key: request.headers.get('cf-connecting-ip') ?? 'none' })
  if (!success) return problem('That was a lot of documents in one minute. Give it a moment.', 429)
  const meter = env.METER.get(env.METER.idFromName('all'))
  if ((await meter.used(today())) >= DAILY_NEURONS) {
    return problem('The free model time for today is used up. It comes back at midnight UTC. The example still works.', 503)
  }

  const messages = second
    ? [{ role: 'system', content: REVIEW }, { role: 'user', content: askReview(text, broken, open) }]
    : [{ role: 'system', content: SYSTEM }, { role: 'user', content: ask(text) }]
  const input = { messages, max_tokens: 10_000, temperature: 0.1, reasoning_effort: 'low', stream: true, stream_options: { include_usage: true } }
  let answer: ReadableStream<Uint8Array>
  try {
    answer = (await env.AI.run(MODEL as keyof AiModels, input as never)) as unknown as ReadableStream<Uint8Array>
  } catch (e) {
    console.error('model', String(e).slice(0, 200))
    return problem('The model did not answer. Please try again.', 502)
  }

  const [out, count] = answer.pipeThrough(plain()).tee()
  ctx.waitUntil(bill(count, text.length, meter))
  return new Response(out, { headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store', 'X-Accel-Buffering': 'no' } })
}

/** Takes the words out of the model's event stream. */
function plain(): TransformStream<Uint8Array, Uint8Array> {
  const decoder = new TextDecoder()
  const encoder = new TextEncoder()
  let rest = ''
  const lines = (chunk: string, out: TransformStreamDefaultController<Uint8Array>) => {
    rest += chunk
    const all = rest.split('\n')
    rest = all.pop() ?? ''
    for (const line of all) {
      if (!line.startsWith('data:')) continue
      try {
        const event = JSON.parse(line.slice(5))
        const word = event.choices?.[0]?.delta?.content ?? event.response
        if (typeof word === 'string' && word) out.enqueue(encoder.encode(word))
      } catch {
        // "[DONE]" and keep-alives
      }
    }
  }
  return new TransformStream({
    transform: (chunk, out) => lines(decoder.decode(chunk, { stream: true }), out),
    flush: (out) => lines('\n', out),
  })
}

/** The stream does not always say what it cost, so this counts high: letters in, and the answer plus some thinking out. */
async function bill(stream: ReadableStream<Uint8Array>, asked: number, meter: DurableObjectStub<Meter>) {
  let letters = 0
  const reader = stream.getReader()
  try {
    for (let r = await reader.read(); !r.done; r = await reader.read()) letters += r.value.length
  } finally {
    await meter.add(today(), 60 + asked * 0.012 + letters * 0.09)
  }
}
