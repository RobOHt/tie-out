# Tie Out

Works out every number in a financial report again from the numbers it came from, and marks the ones that don't agree.

**Live: https://tie-out.robinzhongsh2.workers.dev**

![A valuation report with ticks on the figures that agree and a red ring on one that doesn't](docs/uat/break.png)

Bankers call this tying out. A valuation or a sale memorandum has a few hundred figures, most of them made from other figures in the same document, and one wrong rate moves everything after it.

## How it works

1. The PDF's text is read in the browser. Every printed number gets an id and keeps the way it was printed, because "21.0%" claims less than "20.97%".
2. A language model reads the text and answers with rules such as `#66 = #61 / #64`. It can only point at numbers that are printed. A rule with a number of its own in it is refused, apart from a few constants such as 12 and 100.
3. Code works out each rule with intervals. A figure is called wrong only when no rounding of its inputs can reach it. Percentiles are checked against all the usual ways to work one out.
4. The rules that break, and the figures without a rule, go back to the model once: is that rule really what the document says?
5. After that no model is needed. Change a figure and everything made from it is worked out again.

`src/core` holds all of this with no dependencies. `worker` is a small Cloudflare Worker for the live model. The PDF itself never leaves the browser, its text does, and nothing is stored.

## How well it works

A separate writer (a Claude agent that never saw this code) made 24 correct reports in `eval/docs`. `eval/plant.ts` puts mistakes into copies of them. The same model then got the same text twice, once to write rules and once with the plain question "which numbers are wrong?".

| | Rules and code, Haiku 5.5 | Just asking, Haiku 5.5 |
|---|---|---|
| One mistake per copy, first 12 reports (used while building) | 45 of 48 | 45 of 48 |
| One mistake per copy, other 12 reports (run once, after the prompts were frozen) | 46 of 48 | 48 of 48 |
| Up to six mistakes per copy, all 24 reports, two runs | 130 and 131 of 140 | 135 and 135 of 140 |
| Correct reports with a false alarm | 3 of 24 | 2 of 24 |
| Cost of a report | $0.007 | $0.002 |

On the second 12 reports Sonnet 5.6 found 46 of 48 with rules and 48 of 48 when asked, with false alarms in 0 and 1 of 12 correct reports.

**So asking finds slightly more.** It also notices things that aren't sums, such as a wrong date. I expected the opposite, above all with several mistakes at once, and the test said no.

What the rules add is the working:

- 818 of the 850 figures that can be worked out from others got a rule, and 817 of those agree in the correct reports. The figures without one are marked, so you can see what nobody checked.
- When one figure changes, the rules reach 91% of the figures that depend on it (96% with Sonnet), at once and without a model.

A mistake counts as found when a finding names the changed figure, uses it, or names a figure made directly from it. One of the planted mistakes disappears in rounding and can't be found by anybody. After the frozen run I fixed one bug in the checker (the weights 1, 2 and 3 of an average were treated as rounded numbers). It changed none of the scores.

I also ran it on eight sample reports that six companies in the valuation business publish. Three contain a figure that doesn't follow from the report's own numbers, checked by hand. Those reports belong to others and are not in this repository.

The live page uses Inkling 2 Small on Workers AI, because it is free. I tried it on a handful of reports only.

## Limits

- It checks whether numbers agree, not whether an assumption is sensible.
- Scanned pages have no text to read.
- "We used 18.0%" right after a result of 18.2% is flagged. A person decides, and can mark it as fine.
- The free model takes about 15 pages and a handful of documents a day.

## Run it

```
npm install
npm test
npm run build
npx wrangler dev          # the live model needs a Cloudflare account
```

The example works with `npm run dev` alone. To repeat the study you need the Claude Code CLI and Playwright's Chromium:

```
node eval/plant.ts                              # prints the reports and the copies with mistakes
node eval/score.ts rules claude-haiku-5-5 B     # scores the saved answers
node eval/score.ts direct claude-haiku-5-5 B
node eval/several.ts rules claude-haiku-5-5
node eval/coverage.ts claude-haiku-5-5 AB
node eval/reach.ts claude-haiku-5-5 AB
node eval/run.ts rules claude-haiku-5-5 B       # asks the model again where the prompt has changed
```

## Tested

`npm test` covers reading numbers, the rule language, rounding, tables in thousands and following a change. The live page was driven in Chrome, Safari and an iPhone sized Safari with real taps: the example, a correction that settles another break, trying a value, a report uploaded to the live model, and a link to a report. Pictures are in `docs/uat`.

MIT licence. Made by Robin Zhong.
