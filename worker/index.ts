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
  /** JSON, name to address: reports published on the web that the page may open by link. Fetched when asked for, never kept. */
  SHELF?: string
}

const MODEL = '@cf/thinkingmachines/inkling-2-small'
// The free allowance is 10,000 a day for the whole account. A document costs roughly 1,000.
const DAILY_NEURONS = 7000
const MAX_TEXT = 60_000
const MAX_PDF = 8 * 1024 * 1024

export class Meter extends DurableObject<Env> {
  /** Takes the cost before the model is asked, so that many requests at once can't slip past the limit together. */
  async take(day: string, neurons: number): Promise<boolean> {
    const used = (await this.ctx.storage.get<number>(day)) ?? 0
    if (used + neurons > DAILY_NEURONS) return false
    await this.ctx.storage.put(day, used + neurons)
    return true
  }
  async correct(day: string, by: number): Promise<void> {
    await this.ctx.storage.put(day, Math.max(0, ((await this.ctx.storage.get<number>(day)) ?? 0) + by))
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
    if (url.pathname.startsWith('/api/shelf/')) return shelf(url.pathname.slice('/api/shelf/'.length), env)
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

async function shelf(name: string, env: Env): Promise<Response> {
  const known = JSON.parse(env.SHELF ?? '{}') as Record<string, string>
  const from = Object.hasOwn(known, name) ? known[name] : undefined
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
  // Only text in the form the page makes. This is a reader for reports and no general model for others to use.
  if (!text.startsWith('--- page 1 ---\n') || !/#1:/.test(text) || (text.match(/#\d+:/g) ?? []).length < 3) return problem('There were no figures to read.', 400)
  if (!/^#\d+ /.test(open[0] ?? '#1 ') || !/^#\d+ /.test(broken[0] ?? '#1 ')) return problem('That request does not look right.', 400)
  if (new URL(request.url).origin !== request.headers.get('origin')) return problem('Please use the page.', 403)

  const { success } = await env.LIMITER.limit({ key: request.headers.get('cf-connecting-ip') ?? 'none' })
  if (!success) return problem('That was a lot of documents in one minute. Give it a moment.', 429)
  const messages = second
    ? [{ role: 'system', content: REVIEW }, { role: 'user', content: askReview(text, broken, open) }]
    : [{ role: 'system', content: SYSTEM }, { role: 'user', content: ask(text) }]
  const asked = messages.reduce((n, m) => n + m.content.length, 0)
  if (asked > MAX_TEXT + 30_000) return problem('That document is too long for the free model here. About 15 pages is the most.', 413)
  const meter = env.METER.get(env.METER.idFromName('all'))
  const day = today()
  const reserved = cost(asked, second ? 3000 : 6000)
  if (!(await meter.take(day, reserved))) {
    return problem('The free model time for today is used up. It comes back at midnight UTC. The example still works.', 503)
  }
  const input = { messages, max_tokens: 10_000, temperature: 0.1, reasoning_effort: 'low', stream: true, stream_options: { include_usage: true } }
  let answer: ReadableStream<Uint8Array>
  try {
    answer = (await env.AI.run(MODEL as keyof AiModels, input as never)) as unknown as ReadableStream<Uint8Array>
  } catch (e) {
    console.error('model', String(e).slice(0, 200))
    ctx.waitUntil(meter.correct(day, -reserved))
    return problem('The model did not answer. Please try again.', 502)
  }

  const [out, count] = answer.pipeThrough(plain()).tee()
  ctx.waitUntil(bill(count, asked, reserved, day, meter))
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

/** An estimate on the high side: letters in, and the answer with the thinking before it. */
const cost = (asked: number, answered: number) => 60 + asked * 0.012 + answered * 0.1

/** Puts the real length in place of the guess once the answer is through. */
async function bill(stream: ReadableStream<Uint8Array>, asked: number, reserved: number, day: string, meter: DurableObjectStub<Meter>) {
  let letters = 0
  const reader = stream.getReader()
  try {
    for (let r = await reader.read(); !r.done; r = await reader.read()) letters += r.value.length
    await meter.correct(day, cost(asked, letters) - reserved)
  } catch {
    // The visitor left. The full reservation stays on the meter.
  }
}
