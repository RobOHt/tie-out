# Tie Out

Works out the numbers in a financial report again from the numbers they came from, and marks the ones that don't agree.

**Live: https://tie-out.robinzhongsh2.workers.dev**

![A valuation report with ticks on the figures that agree and a red ring on one that doesn't](docs/uat/break.png)

Bankers call this tying out. A valuation or a sale memorandum has a few hundred figures, most of them made from other figures in the same document, and one wrong rate moves everything after it.

## How it works

1. The PDF's text is read in the browser. Every printed number gets an id and keeps the way it was printed, because "21.0%" claims less than "20.97%".
2. A language model reads the text and answers with rules such as `#66 = #61 / #64`. It can only point at numbers that are printed. A rule with a number of its own in it is refused, apart from a few constants such as 12 and 100.
3. Code works out each rule with intervals. A figure is called wrong only when no rounding of its inputs can reach it. Percentiles are checked against all the usual ways to work one out.
4. The rules that break, and the figures without a rule, go back to the model once: is that rule really what the document says?
5. After that no model is needed. Change a figure and whatever the rules make from it is worked out again.

Figures without a rule of their own get a dotted line. They were taken as given and nobody checked them.

`src/core` holds all of this with no dependencies. `worker` is a small Cloudflare Worker for the live model. The PDF itself never leaves the browser, its text does, and nothing is stored.

## How well it works

A separate writer (a Claude agent that never saw this code) made 24 correct reports in `eval/docs`. `eval/plant.ts` puts mistakes into copies of them. The same model then got the same text twice, once to write rules and once with the plain question "which numbers are wrong?".

| Haiku 5.5 | Rules and code | Just asking |
|---|---|---|
| One wrong number, first 12 reports (used while building) | 45 of 48 | 45 of 48 |
| One wrong number, other 12 reports | 46 of 48 | 48 of 48 |
| Up to six wrong numbers, all 24 reports, two runs | 131 and 133 of 140 | 135 and 135 of 140 |
| A wrong sign, or a thousand times off | 37 of 43 | 40 of 43 |
| Named the exact wrong number (first two rows) | 65 of 96 | 81 of 96 |
| Correct reports with a false alarm | 4 of 24 | 2 of 24 |
| Cost and time of a report | $0.007, 53 s | $0.002, 15 s |

| Sonnet 5.6 | Rules and code | Just asking |
|---|---|---|
| One wrong number, other 12 reports | 46 of 48 | 48 of 48 |
| Up to six wrong numbers, all 24 reports | 134 of 140 | 134 of 140 |
| A wrong sign, or a thousand times off | 41 of 43 | 42 of 43 |
| Correct reports with a false alarm, other 12 reports | 0 of 12 | 1 of 12 |

**So asking finds a little more, and faster.** It also notices things that aren't sums, such as a wrong date. I expected the opposite, above all with several mistakes at once, and the test said no.

What the rules add is the working:

- Every tick opens to the sum behind it. 818 of the 850 figures that can be worked out from others got a rule, and 816 of those agree in the correct reports. 588 use exactly the sources the writer had marked. Many others take a different way to the same number.
- When one figure changes, the rules reach 91% of the figures the writer had marked as depending on it, at once and without a model. On the second 12 reports it is 93% with Haiku and 96% with Sonnet. They also reach some that aren't marked.

How it was counted, and what was changed on the way:

- A mistake counts as found when a finding names the changed figure, uses it, or names a figure made directly from it. That is kinder to the rules, which often flag the total and not the wrong part.
- One of the planted mistakes disappears in rounding and can't be found by anybody.
- The prompts were fixed before anything was run on the second 12 reports (commit 7d15c5e). The checker was not. A review after the first scores found that it let wrong signs and factors of a thousand pass, so it was made stricter and a set with those mistakes was added. The scores above are from the final checker. Before that the first two rows were the same, the third was 130 and 131, and 3 of 24 correct reports had a false alarm.

I also ran it on eight sample reports that six companies in the valuation business publish. Three contain a figure that doesn't follow from the report's own numbers, checked by hand. Those reports belong to others and are not in this repository.

The live page uses Inkling 2 Small on Workers AI, because it is free. I tried it on a handful of reports only.

## Limits

- It checks whether numbers agree, not whether an assumption is sensible.
- Scanned pages have no text to read, and only the first 40 pages are read.
- Brackets around a cost are taken as a habit, so a cost printed with the wrong sign can slip through.
- In a report with tables in thousands, a figure ties if either reading of the units fits.
- "We used 18.0%" right after a result of 18.2% is flagged. A person decides, and can mark it as fine.
- The free model takes about 15 pages and a handful of documents a day.

## Run it

```
npm install
npm test
npm run build
npx wrangler dev          # the live model needs a Cloudflare account
```

The example works with `npm run dev` alone. The study needs Chromium to print the reports. Asking a model again also needs the Claude Code CLI, scoring doesn't:

```
npx playwright-core install chromium-headless-shell
node eval/plant.ts                              # first: prints the reports and the copies with mistakes
node eval/score.ts rules claude-haiku-5-5 B     # scores the saved answers
node eval/score.ts direct claude-haiku-5-5 B     # sets are A, B and D (signs and thousands)
node eval/several.ts rules claude-haiku-5-5
node eval/coverage.ts claude-haiku-5-5 AB
node eval/reach.ts claude-haiku-5-5 AB
node eval/run.ts rules claude-haiku-5-5 B       # asks the model again where the prompt has changed
```

## Tested

`npm test` covers reading numbers, the rule language, rounding, signs, tables in thousands and following a change. The live page was driven in Chrome, Safari and an iPhone sized Safari with real taps: the example, a correction that settles another break, trying a value, a report uploaded to the live model, and a link to a report. Pictures are in `docs/uat`.

MIT licence. Made by Robin Zhong.
