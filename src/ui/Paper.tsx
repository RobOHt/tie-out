// One page of the PDF with the marks a checker would leave on it.
import { memo, useEffect, useRef, useState } from 'react'
import type { Box, Doc, Token } from '../core/pdf.ts'
import type { Pdf } from './reader.ts'

export type Mark = 'tied' | 'off' | 'doubt' | 'open' | 'given'

interface Props {
  pdf: Pdf
  doc: Doc
  page: number
  tokens: Token[]
  marks: Map<number, Mark>
  picked: Token | null
  sources: number[]
  feeds: number[]
  moved: Map<number, string>
  names: (t: Token) => string
  onPick: (id: number | null) => void
}

export const Paper = memo(function Paper({ pdf, doc, page, tokens, marks, picked, sources, feeds, moved, names, onPick }: Props) {
  const size = doc.pages[page - 1]
  const frame = useRef<HTMLDivElement>(null)
  const pct = (b: Box) => ({ left: `${(b.x / size.width) * 100}%`, top: `${(b.y / size.height) * 100}%`, width: `${(b.w / size.width) * 100}%`, height: `${(b.h / size.height) * 100}%` })

  // A figure is small on a phone, so a tap goes to the closest one.
  const tap = (e: React.MouseEvent) => {
    const r = frame.current!.getBoundingClientRect()
    const scale = size.width / r.width
    const x = (e.clientX - r.left) * scale
    const y = (e.clientY - r.top) * scale
    let best: Token | null = null
    let near = 22 * scale
    for (const t of tokens) {
      if (!marks.has(t.id)) continue
      const dx = Math.max(t.box.x - x, 0, x - t.box.x - t.box.w)
      const dy = Math.max(t.box.y - y, 0, y - t.box.y - t.box.h)
      const d = Math.hypot(dx, dy)
      if (d < near) { near = d; best = t }
    }
    onPick(best?.id ?? null)
  }

  const here = picked?.page === page ? picked : null
  const shown = tokens.filter((t) => marks.has(t.id))
  const arrows = (e: React.KeyboardEvent, t: Token) => {
    const step = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0
    if (!step) return
    e.preventDefault()
    const next = shown[shown.indexOf(t) + step]
    if (next) frame.current!.querySelector<HTMLElement>(`[data-id="${next.id}"]`)?.focus()
  }

  return (
    <div className="paper" ref={frame} style={{ aspectRatio: `${size.width} / ${size.height}` }} onClick={tap}>
      <Sheet pdf={pdf} page={page} />
      <svg className="ink" viewBox={`0 0 ${size.width} ${size.height}`} aria-hidden="true">
        {here && sources.map((id) => tokens.find((t) => t.id === id)).map((s) => s && <Thread key={s.id} from={s.box} to={here.box} />)}
        {tokens.map((t) => {
          const m = marks.get(t.id)
          if (m === 'tied') return <Tick key={t.id} b={t.box} />
          if (m === 'off') return <Ring key={t.id} b={t.box} />
          if (m === 'doubt') return <Under key={t.id} b={t.box} kind="doubt" />
          if (m === 'open') return <Under key={t.id} b={t.box} kind="open" />
          return null
        })}
      </svg>
      {shown.map((t) => {
        const kind = [marks.get(t.id), picked?.id === t.id && 'picked', sources.includes(t.id) && 'source', feeds.includes(t.id) && 'fed'].filter(Boolean).join(' ')
        return (
          <button
            key={t.id}
            type="button"
            data-id={t.id}
            className={`spot ${kind}`}
            style={pct(t.box)}
            tabIndex={marks.get(t.id) === 'off' || t === shown[0] ? 0 : -1}
            aria-label={`${names(t)}: ${t.text}. ${SAID[marks.get(t.id)!]}`}
            aria-pressed={picked?.id === t.id}
            onKeyDown={(e) => arrows(e, t)}
            onClick={(e) => { if (e.detail === 0) { e.stopPropagation(); onPick(t.id) } }}
          />
        )
      })}
      {tokens.filter((t) => moved.has(t.id)).map((t) => (
        <span key={t.id} className="moved" style={{ left: `${((t.box.x + t.box.w) / size.width) * 100}%`, top: `${((t.box.y + t.box.h / 2) / size.height) * 100}%` }}>{moved.get(t.id)}</span>
      ))}
    </div>
  )
})

const SAID: Record<Mark, string> = { tied: 'Ties', off: 'Does not tie', doubt: 'Being checked', open: 'No rule', given: 'Taken as given' }

function Sheet({ pdf, page }: { pdf: Pdf; page: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const [near, setNear] = useState(page <= 2)
  useEffect(() => {
    if (near) return
    const seen = new IntersectionObserver((es) => es.some((e) => e.isIntersecting) && setNear(true), { rootMargin: '800px' })
    seen.observe(ref.current!)
    return () => seen.disconnect()
  }, [near])
  useEffect(() => {
    if (!near) return
    const canvas = ref.current!
    let task: { cancel: () => void; promise: Promise<void> } | undefined
    let gone = false
    let drawn = 0
    const draw = async () => {
      const p = await pdf.getPage(page)
      if (gone) return
      const want = Math.min(Math.round(canvas.clientWidth * Math.min(window.devicePixelRatio || 1, 2.5)), 2400)
      if (!want || Math.abs(want - drawn) < 4) return
      drawn = want
      task?.cancel()
      const viewport = p.getViewport({ scale: want / p.getViewport({ scale: 1 }).width })
      const off = document.createElement('canvas')
      off.width = Math.round(viewport.width)
      off.height = Math.round(viewport.height)
      task = p.render({ canvas: off, viewport })
      await task.promise.catch(() => { drawn = 0 })
      if (gone || !drawn) return
      canvas.width = off.width
      canvas.height = off.height
      canvas.getContext('2d')!.drawImage(off, 0, 0)
    }
    void draw()
    let wait = 0
    const resized = new ResizeObserver(() => { clearTimeout(wait); wait = window.setTimeout(draw, 150) })
    resized.observe(canvas)
    return () => { gone = true; clearTimeout(wait); resized.disconnect(); task?.cancel() }
  }, [near, pdf, page])
  return <canvas ref={ref} role="img" aria-label={`Page ${page}`} />
}

/** The small pencil tick after a figure that has been footed. */
function Tick({ b }: { b: Box }) {
  const s = Math.min(b.h, 11) * 0.58
  const x = b.x + b.w + 0.8, y = b.y + b.h * 0.06
  return <path className="tick" d={`M${x} ${y + s * 0.2}l${s * 0.32} ${s * 0.42}l${s * 0.6} ${-s * 0.95}`} />
}

/** A ring drawn by hand never quite closes. */
function Ring({ b }: { b: Box }) {
  const cx = b.x + b.w / 2, cy = b.y + b.h * 0.52, rx = b.w / 2 + 6, ry = b.h * 0.86
  return <path className="ring" d={`M${cx + rx * 0.55} ${cy - ry * 0.95}C${cx - rx * 0.7} ${cy - ry * 1.35} ${cx - rx * 1.25} ${cy - ry * 0.2} ${cx - rx} ${cy + ry * 0.35}C${cx - rx * 0.6} ${cy + ry * 1.3} ${cx + rx * 0.9} ${cy + ry * 1.25} ${cx + rx * 1.03} ${cy + ry * 0.1}C${cx + rx * 1.05} ${cy - ry * 0.7} ${cx + rx * 0.4} ${cy - ry * 1.15} ${cx - rx * 0.1} ${cy - ry * 1.08}`} />
}

const Under = ({ b, kind }: { b: Box; kind: string }) => <path className={`under ${kind}`} d={`M${b.x} ${b.y + b.h + 1.2}h${b.w}`} />

function Thread({ from, to }: { from: Box; to: Box }) {
  const ax = from.x + from.w / 2, ay = from.y + from.h / 2, bx = to.x + to.w / 2, by = to.y + to.h / 2
  const bend = Math.min(60, 14 + Math.abs(ay - by) * 0.25) * (ax > bx ? -1 : 1)
  return <path className="thread" d={`M${ax} ${ay}C${ax + bend} ${ay} ${bx + bend} ${by} ${bx} ${by}`} />
}
