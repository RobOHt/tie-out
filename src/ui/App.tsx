import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { Result } from '../core/check.ts'
import type { Token } from '../core/pdf.ts'
import { printLike, ripple, settled, typed } from '../core/ripple.ts'
import { inputs, type Expr, type Rule } from '../core/rules.ts'
import { index, matters, readRules, settle, work } from '../core/tie.ts'
import { About } from './About.tsx'
import { Paper, type Mark } from './Paper.tsx'
import { openPdf, readLive, savedReading, Trouble, type Opened, type Reading } from './reader.ts'
import { nameOf, plural } from './words.ts'

type Stage = 'opening' | 'first' | 'second' | 'done'
interface Source { kind: 'example' | 'shelf' | 'file'; name: string; file?: File }

const start = (): Source => {
  const name = new URLSearchParams(location.search).get('report')
  return name ? { kind: 'shelf', name } : { kind: 'example', name: 'Example' }
}

export function App() {
  const [source, setSource] = useState<Source>(start)
  const [opened, setOpened] = useState<Opened | null>(null)
  const [rules, setRules] = useState<Rule[]>([])
  const [stage, setStage] = useState<Stage>('opening')
  const [model, setModel] = useState('')
  const [trouble, setTrouble] = useState('')
  const [pickedId, setPicked] = useState<number | null>(null)
  const [tries, setTries] = useState<Map<number, number>>(new Map())
  const [fine, setFine] = useState<Set<string>>(new Set())
  const [hasty, setHasty] = useState(false)
  const [about, setAbout] = useState(false)
  const [over, setOver] = useState(false)
  const chooser = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const stop = new AbortController()
    const { signal } = stop
    setOpened(null); setRules([]); setPicked(null); setTries(new Map()); setFine(new Set())
    setTrouble(''); setModel(''); setHasty(false); scrollTo(0, 0); setStage('opening')
    const run = async () => {
      const next = await openPdf(await bytesOf(source, signal))
      if (signal.aborted) return
      setOpened(next)
      let known: Reading | null = null
      if (source.kind === 'example') known = await fetch('/example.json', { signal }).then((r) => (r.ok ? r.json() : null))
      else if (source.kind === 'shelf') known = await savedReading(next.doc)
      if (signal.aborted) return
      if (known) {
        const first = readRules(known.first, next.doc)
        setRules(known.second ? settle(first, known.second, next.doc) : first)
        setModel(known.model)
      } else {
        setStage('first')
        setModel('Inkling 2 Small')
        const { rules: last, reviewed } = await readLive(next.doc, signal, (sofar, at) => { if (!signal.aborted) { setRules(sofar); setStage(at) } })
        if (signal.aborted) return
        setRules(last)
        setHasty(!reviewed)
      }
      setStage('done')
    }
    run().catch((e) => {
      if (signal.aborted) return
      setStage('done')
      setTrouble(e instanceof Trouble ? e.message : 'Something went wrong while opening this report. Please try again.')
    })
    return () => stop.abort()
  }, [source])

  const doc = opened?.doc
  const tokens = useMemo(() => (doc ? index(doc) : new Map<number, Token>()), [doc])
  const results = useMemo(() => (doc ? work(rules, doc) : []), [doc, rules])
  const off = useMemo(() => results.filter((r) => r.verdict === 'off' && !fine.has(r.rule.src)), [results, fine])
  const marks = useMemo(() => {
    const m = new Map<number, Mark>()
    if (!doc || !rules.length) return m
    // Everything without a rule of its own gets a dotted line, also when other figures are made from it.
    if (stage === 'done') for (const t of doc.tokens) if (matters(t)) m.set(t.id, 'given')
    for (const r of results) if (matters(tokens.get(r.rule.id)!) && (r.verdict === 'ties' || r.verdict === 'rounded')) m.set(r.rule.id, 'tied')
    for (const r of results) if (fine.has(r.rule.src)) m.set(r.rule.id, 'tied')
    for (const r of off) m.set(r.rule.id, stage === 'done' ? 'off' : 'doubt')
    return m
  }, [doc, rules, results, off, tokens, stage, fine])

  const after = useMemo(() => (doc && tries.size ? ripple(doc, results, tries) : new Map<number, number>()), [doc, results, tries])
  const healed = useMemo(() => (doc && tries.size ? settled(doc, results, after, tries).map((r) => r.rule.id) : []), [doc, results, after, tries])
  const moved = useMemo(() => new Map([...after].map(([id, v]) => [id, printLike(tokens.get(id)!, v)])), [after, tokens])
  const pages = useMemo(() => (doc ? Map.groupBy(doc.tokens, (t) => t.page) : new Map<number, Token[]>()), [doc])
  const names = useCallback((t: Token) => nameOf(doc!, t), [doc])

  const picked = pickedId === null ? null : (tokens.get(pickedId) ?? null)
  const own = useMemo(() => results.filter((r) => r.rule.id === pickedId), [results, pickedId])
  const sources = useMemo(() => [...new Set(own.flatMap((r) => inputs(r.rule)))], [own])
  const feeds = useMemo(() => [...new Set(results.filter((r) => pickedId !== null && inputs(r.rule).includes(pickedId)).map((r) => r.rule.id))], [results, pickedId])

  const go = useCallback((id: number | null, scroll = true) => {
    setPicked(id)
    if (id === null || !scroll) return
    requestAnimationFrame(() => {
      const spot = document.querySelector(`[data-id="${id}"]`)
      if (!spot) return
      const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
      // On a phone the lower half is covered by the sheet
      const at = innerHeight * (narrow() ? 0.25 : 0.45)
      scrollTo({ top: scrollY + spot.getBoundingClientRect().top - at, behavior: calm ? 'auto' : 'smooth' })
    })
  }, [])

  // On a wide screen the first break opens by itself, so the page explains itself.
  const greeted = useRef<Opened | null>(null)
  useEffect(() => {
    if (stage !== 'done' || !opened || greeted.current === opened || !off.length) return
    greeted.current = opened
    if (matchMedia('(min-width: 900px)').matches) go(off[0].rule.id)
  }, [stage, opened, off, go])

  const choose = (f: File | undefined) => {
    if (!f) return
    history.replaceState(null, '', location.pathname)
    setSource({ kind: 'file', name: f.name, file: f })
  }

  const detail = picked && doc && (
    <Detail
      key={picked.id}
      t={picked}
      own={own}
      feeds={feeds}
      tokens={tokens}
      names={names}
      fine={fine}
      busy={stage !== 'done'}
      go={go}
      close={() => setPicked(null)}
      attempt={(id, v) => {
        setTries((m) => new Map(m).set(id, v))
        if (!narrow()) return
        setPicked(null)
        requestAnimationFrame(() => document.querySelector('.moves')?.scrollIntoView({ block: 'start' }))
      }}
      accept={(src) => setFine((s) => { const n = new Set(s); if (!n.delete(src)) n.add(src); return n })}
    />
  )

  const tied = [...marks.values()].filter((m) => m === 'tied').length
  const bare = [...marks.values()].filter((m) => m === 'given').length

  return (
    <div
      className="app"
      onDragOver={(e) => { e.preventDefault(); setOver(true) }}
      onDragLeave={(e) => { if (!e.relatedTarget) setOver(false) }}
      onDrop={(e) => { e.preventDefault(); setOver(false); choose(e.dataTransfer.files[0]) }}
    >
      <header>
        <h1>Tie Out</h1>
        <p>Works out a report’s numbers again from the numbers they came from.</p>
        <nav>
          <button type="button" className="quiet" onClick={() => setAbout(true)}>How well it works</button>
          {source.kind !== 'example' && <button type="button" className="quiet" onClick={() => { history.replaceState(null, '', location.pathname); setSource({ kind: 'example', name: 'Example' }) }}>Example</button>}
          <button type="button" className="main" onClick={() => chooser.current!.click()}>Open a PDF</button>
          <input ref={chooser} type="file" accept="application/pdf,.pdf" hidden onChange={(e) => { choose(e.target.files?.[0]); e.target.value = '' }} />
        </nav>
      </header>

      <main>
        <section className="desk" aria-label="Report">
          {opened && doc!.pages.map((_, i) => (
            <Paper
              key={i}
              pdf={opened.pdf}
              doc={doc!}
              page={i + 1}
              tokens={pages.get(i + 1) ?? NONE}
              marks={marks}
              picked={picked}
              sources={sources}
              feeds={feeds}
              moved={moved}
              names={names}
              onPick={(id) => go(id, false)}
            />
          ))}
          {!opened && !trouble && <div className="paper blank" aria-hidden="true" />}
        </section>

        <aside aria-label="Findings">
          <div className="sum" aria-live="polite">
            <Summary stage={stage} trouble={trouble} off={off.length} tied={tied} bare={bare} />
            {source.kind === 'example' && stage === 'done' && !trouble && <p className="note">The report is invented, and three mistakes were put in on purpose. A mistake can show up in more than one place.</p>}
            {hasty && <p className="note">The second look, where the model reads the breaks again, didn’t run. Some of them may be the rule’s fault, so open each one.</p>}
            {doc && doc.left > 0 && <p className="note">Only the first {doc.pages.length} pages were read. {plural(doc.left, 'page')} at the end {doc.left === 1 ? 'was' : 'were'} left out.</p>}
            {source.kind === 'file' && stage !== 'done' && <p className="note">The PDF stays in your browser. Its text goes to a language model on Cloudflare, and nothing is kept.</p>}
          </div>

          {tries.size > 0 && doc && <Moves tokens={tokens} tries={tries} after={after} healed={healed} moved={moved} names={names} go={go} reset={() => setTries(new Map())} />}

          {detail && !off.some((r) => r.rule.id === picked!.id) && detail}

          {stage === 'done' && off.length > 0 && (
            <ol className="breaks">
              {off.map((r) => {
                const t = tokens.get(r.rule.id)!
                return (
                  <li key={r.rule.src}>
                    <button type="button" className={pickedId === t.id ? 'on' : ''} onClick={() => go(t.id)}>
                      <span className="what">{names(t)}</span>
                      <span className="says"><s>{t.text}</s> <b>{r.rule.kind === 'within' ? 'outside the range' : likely(t, r.worked.mid)}</b></span>
                      <span className="page">page {t.page}</span>
                    </button>
                    {detail && pickedId === t.id && off.find((o) => o.rule.id === t.id) === r && detail}
                  </li>
                )
              })}
            </ol>
          )}
          {model && stage === 'done' && !trouble && <p className="by">{model} said how each figure is made. The arithmetic is done by code.</p>}
        </aside>
      </main>
      {over && <div className="drop">Drop the PDF to check it</div>}
      <About open={about} close={() => setAbout(false)} />
    </div>
  )
}

const NONE: Token[] = []
const narrow = () => matchMedia('(max-width: 899px)').matches

async function bytesOf(source: Source, signal: AbortSignal): Promise<ArrayBuffer> {
  if (source.file) return source.file.arrayBuffer()
  const url = source.kind === 'example' ? '/example.pdf' : `/api/shelf/${encodeURIComponent(source.name)}`
  const r = await fetch(url, { signal })
  if (r.ok) return r.arrayBuffer()
  const said = await r.json().catch(() => null)
  throw new Trouble(said?.problem ?? 'The report could not be loaded. Please try again.')
}

function Summary({ stage, trouble, off, tied, bare }: { stage: Stage; trouble: string; off: number; tied: number; bare: number }) {
  if (trouble) return <><h2 className="bad">That didn’t work</h2><p>{trouble}</p></>
  if (stage === 'opening') return <h2>Opening the report</h2>
  if (stage === 'first') return <><h2>Reading</h2><p>{tied ? `${plural(tied, 'figure')} worked out so far.` : 'The model is finding out how each figure is made. This takes about 15 seconds.'}</p></>
  if (stage === 'second') return <><h2>Looking again</h2><p>{tied} tie. Checking the ones that don’t against the text.</p></>
  return (
    <>
      <h2 className={off ? 'bad' : 'good'}>{off ? `${plural(off, 'figure')} ${off === 1 ? 'doesn’t' : 'don’t'} tie` : tied ? 'Every figure with a rule ties' : 'Nothing could be checked'}</h2>
      <p>{tied} do.{bare > 0 && ` ${bare === 1 ? 'One has' : `${bare} have`} a dotted line and no rule. ${bare === 1 ? 'It was' : 'Those were'} taken as given and not checked.`}</p>
    </>
  )
}

interface Go { (id: number | null, scroll?: boolean): void }

function Detail({ t, own, feeds, tokens, names, fine, busy, go, close, attempt, accept }: {
  t: Token; own: Result[]; feeds: number[]; tokens: Map<number, Token>; names: (t: Token) => string; fine: Set<string>; busy: boolean
  go: Go; close: () => void; attempt: (id: number, value: number) => void; accept: (src: string) => void
}) {
  const [text, setText] = useState('')
  const [bad, setBad] = useState(false)
  const chip = (id: number) => <Chip key={id} t={tokens.get(id)!} here={t.page} names={names} go={go} />
  return (
    <div className="detail">
      <button type="button" className="close" aria-label="Close" onClick={close}>×</button>
      <h3>{names(t)}</h3>
      <p className="big">{t.text}</p>
      {own.map((r) => {
        const off = r.verdict === 'off'
        const okay = fine.has(r.rule.src)
        return (
          <div key={r.rule.src} className={`working ${off && !okay ? 'off' : 'ties'}`}>
            <p className="sum-line"><Formula rule={r.rule} chip={chip} />{r.rule.kind === 'calc' && r.verdict !== 'unclear' && <> = <b>{exact(t, r.worked.mid)}</b></>}</p>
            <p>{verdict(r, t, busy, okay)}</p>
            {r.rule.why && <p className="why">{sentence(r.rule.why)}</p>}
            {off && !busy && (
              <p className="acts">
                {r.rule.kind !== 'within' && !okay && <button type="button" onClick={() => attempt(t.id, r.worked.mid)}>See what {likely(t, r.worked.mid)} would change</button>}
                <button type="button" className="quiet" onClick={() => accept(r.rule.src)}>{okay ? 'Mark as a break again' : 'It’s fine as it is'}</button>
              </p>
            )}
          </div>
        )
      })}
      {!own.length && <p>{feeds.length ? 'Nothing in the report says how this was made, so it is taken as given.' : 'No rule makes or uses this figure, so it has not been checked.'}</p>}
      {own.length > 0 && !feeds.length && !busy && <p className="why">No rule uses this figure anywhere else in the report.</p>}
      {feeds.length > 0 && (
        <>
          <h4>Used in</h4>
          <ul className="feeds">{feeds.map((id) => { const f = tokens.get(id)!; return <li key={id}><button type="button" onClick={() => go(id)}><span>{names(f)}</span><b>{f.text}</b></button></li> })}</ul>
          <form onSubmit={(e) => { e.preventDefault(); const v = typed(t, text); if (v === null) setBad(true); else { attempt(t.id, v); setText('') } }}>
            <label htmlFor="try">Try another value</label>
            <input id="try" value={text} placeholder={t.text} aria-invalid={bad} autoComplete="off" onChange={(e) => { setText(e.target.value); setBad(false) }} />
            <button type="submit" disabled={!text.trim()}>Try</button>
            {bad && <p className="bad" role="alert">Type it like the report does, for example {t.text}</p>}
          </form>
        </>
      )}
    </div>
  )
}

function Moves({ tokens, tries, after, healed, moved, names, go, reset }: { tokens: Map<number, Token>; tries: Map<number, number>; after: Map<number, number>; healed: number[]; moved: Map<number, string>; names: (t: Token) => string; go: Go; reset: () => void }) {
  const rest = [...after.keys()].filter((id) => !tries.has(id)).sort((a, b) => a - b)
  return (
    <div className="moves">
      <button type="button" className="close" aria-label="Undo" onClick={reset}>×</button>
      {[...tries.keys()].map((id) => { const t = tokens.get(id)!; return <p key={id}>If <b>{names(t)}</b> were <b>{exact(t, tries.get(id)!)}</b> instead of {t.text}</p> })}
      {healed.map((id) => { const t = tokens.get(id)!; return <p key={id}>That also settles <b>{names(t)}</b>, which ties again at {t.text}.</p> })}
      {(rest.length > 0 || !healed.length) && <p>{rest.length ? `${plural(rest.length, 'other figure')} would change.` : 'No other figure would be printed differently.'}</p>}
      <ul>{rest.map((id) => { const t = tokens.get(id)!; return <li key={id}><button type="button" onClick={() => go(id)}><span>{names(t)}</span><span><s>{t.text}</s> <b>{moved.get(id)}</b></span></button></li> })}</ul>
      <button type="button" className="quiet" onClick={reset}>Undo</button>
    </div>
  )
}

function Chip({ t, here, names, go }: { t: Token; here: number; names: (t: Token) => string; go: Go }) {
  return <button type="button" className="chip" title={`${names(t)}, page ${t.page}`} onClick={() => go(t.id)}>{t.text}{t.page !== here && <small>p. {t.page}</small>}</button>
}

const SIGN = { '+': '+', '-': '−', '*': '×', '/': '÷' }
const SAY: Record<string, string> = { sum: 'sum of', avg: 'average of', median: 'median of', min: 'lowest of', max: 'highest of', count: 'number of', abs: 'size of' }

function Formula({ rule, chip }: { rule: Rule; chip: (id: number) => React.ReactNode }) {
  if (rule.kind === 'same') return <>Same figure as {chip(rule.other)}</>
  if (rule.kind === 'within') return <>Between {chip(rule.lo)} and {chip(rule.hi)}</>
  const draw = (e: Expr, inside = 0): React.ReactNode => {
    switch (e.k) {
      case 'ref': return chip(e.id)
      case 'const': return e.v.toLocaleString('en-US')
      case 'neg': return <>−{draw(e.a, 2)}</>
      case 'op': {
        const rank = e.op === '+' || e.op === '-' ? 1 : 2
        const body = <>{draw(e.a, rank)} {SIGN[e.op]} {draw(e.b, rank + (e.op === '-' || e.op === '/' ? 0.5 : 0))}</>
        return rank < inside ? <>({body})</> : body
      }
      case 'fn': {
        if (e.fn === 'pow') return <>({draw(e.args[0])}) to the power of ({draw(e.args[1])})</>
        const list = e.fn === 'pctl' ? e.args.slice(1) : e.args
        const lead = e.fn === 'pctl' ? <>{draw(e.args[0])}th percentile of</> : SAY[e.fn]
        return <span className="list">{lead} {list.map((a, i) => <span key={i}>{draw(a)} </span>)}</span>
      }
    }
  }
  return <>{draw(rule.expr)}</>
}

/** The worked result with a little more detail than the printed one has. */
function exact(t: Token, v: number): string {
  const places = t.text.match(/\.(\d+)/)?.[1].length ?? 0
  const trim = (n: number) => { const s = String(Number(n.toFixed(2))); return (s.split('.')[1]?.length ?? 0) < places ? n.toFixed(places) : s }
  if (t.unit === 'percent') return `${trim(v * 100)}%`
  if (t.unit === 'multiple') return `${trim(v)}×`
  const n = Math.abs(v).toLocaleString('en-US', { maximumFractionDigits: Math.abs(v) < 100 ? 2 : 0 })
  return v < 0 ? `(${n})` : n
}

/** In the style of the report, unless that style would round it away to nothing. */
const likely = (t: Token, v: number) => { const s = printLike(t, v); return v && !/[1-9]/.test(s) ? exact(t, v) : s }

function verdict(r: Result, t: Token, busy: boolean, okay: boolean): string {
  const scale = r.scale ? `, with bare amounts read in ${r.scale === 1000 ? 'thousands' : 'millions'}` : ''
  if (r.verdict === 'unclear') return 'This can’t be worked out, so the figure has not been checked.'
  if (r.verdict === 'ties') return `It ties${scale}.`
  if (r.verdict === 'rounded') return `It ties, allowing for rounding${scale}.`
  if (okay) return 'It doesn’t tie, and you marked it as fine.'
  if (busy) return 'It doesn’t tie yet. The rule is being checked against the text.'
  if (r.rule.kind === 'within') return `The report says it is inside this range. ${t.text} is not.`
  if (r.rule.kind === 'calc' && JSON.stringify(r.rule.expr).includes('"pctl"')) return `It’s printed as ${t.text}. The usual ways to work out a percentile give ${exact(t, r.worked.lo)} to ${exact(t, r.worked.hi)}.`
  return `It’s printed as ${t.text}.`
}

const sentence = (s: string) => `${s.charAt(0).toUpperCase()}${s.slice(1).replace(/[.\s]+$/, '')}.`
