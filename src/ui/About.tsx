import { useEffect, useRef } from 'react'

export function About({ open, close }: { open: boolean; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    if (open) ref.current!.showModal()
    else ref.current!.close()
  }, [open])
  return (
    <dialog ref={ref} aria-labelledby="about" onClose={close} onClick={(e) => { if (e.target === ref.current) close() }}>
      <div className="about">
        <button type="button" className="close" aria-label="Close" onClick={close}>×</button>
        <h2 id="about">How well it works</h2>
        <p>A language model reads the report and says how each figure is made, by pointing at other figures. It never writes a number itself. Code then does the arithmetic and allows for rounding, so every tick has a sum behind it that you can open.</p>

        <h3>Compared with just asking</h3>
        <p>A separate writer made 24 correct reports. I planted mistakes in copies of them and gave the same text to the same model twice, once to write rules and once with the plain question “which numbers are wrong?”</p>
        <div className="wide">
          <table>
            <thead><tr><th>Claude Haiku 5.5</th><th>Rules and code</th><th>Just asking</th></tr></thead>
            <tbody>
              <tr><th>One mistake per copy</th><td>91 of 96</td><td>93 of 96</td></tr>
              <tr><th>Up to six mistakes per copy</th><td>130 of 140</td><td>135 of 140</td></tr>
              <tr><th>Correct reports with a false alarm</th><td>3 of 24</td><td>2 of 24</td></tr>
              <tr><th>Cost of a report</th><td>under 1 cent</td><td>a quarter of a cent</td></tr>
            </tbody>
          </table>
        </div>
        <p>So asking finds slightly more, and it also notices things that aren’t sums, such as a wrong date. If a list of suspects is all you need, just ask.</p>

        <h3>What the rules add</h3>
        <p>An answer of “none” doesn’t say what was looked at. Here, 818 of the 850 figures that can be worked out from others had a rule, and the ones without are marked on the page. When you change a figure, everything made from it changes too, at once and without a model. On average that reached 91% of the figures that depend on it, so read the rest yourself.</p>

        <h3>On real reports</h3>
        <p>I also tried eight sample reports that six companies in the valuation business publish to show their work. Three of the eight contain a figure that doesn’t follow from the report’s own numbers. I checked those three by hand.</p>

        <h3>What it can’t do</h3>
        <p>It doesn’t judge whether an assumption is sensible, and it can’t read scans. A judgement such as “we used 18%” right after a result of 18.2% gets flagged, and you decide. The live model here is a small free one, and I measured it on only a few reports.</p>
        <p><a href="https://github.com/RobOHt/tie-out">Code, test reports and every saved answer</a>. Made by Robin Zhong.</p>
      </div>
    </dialog>
  )
}
