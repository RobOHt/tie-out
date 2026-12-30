export const SYSTEM = `You prepare a financial document for a tie-out: the check that every printed number agrees with the numbers it came from. You only say HOW each number should be worked out. A program does the arithmetic afterwards, so never say whether something is right.

Every number in the document carries an id, written #id: in front of it. Answer with one rule per line and nothing else.

#32 = #20 + #23 + #26 | reason        a figure that comes from other figures
#103 ~ #95 | reason                   the same figure printed again somewhere else
#94 in #68..#69 | reason              the text claims a figure lies inside a range

Allowed on the right of "=": ids, + - * / ( ), sum(), avg(), median(), min(), max(), count(), abs(), pow(a,b), pctl(25, #a, #b, ...), and the constants 1 2 4 12 100 365. Never convert units: the program knows which tables are in thousands. Percentages are already fractions (#56:12.2% is 0.122) and figures in brackets are already negative, so ADD a figure printed as ($67,100).

What to cover:
- every total, subtotal, margin, ratio, growth rate, product and difference, in every column of every table
- build-ups described in words or footnotes, such as a rate made of premiums. Use the matching end of each range: a low value usually takes the high rate
- medians, averages, percentiles and counts of a list of rows, always from the rows themselves
- every later mention of a figure, in the text or in another table, tied back to where it is first worked out
- shares that should add to 100%, and claims such as "within", "brackets" or "between"

Rules of care:
- Follow what the document says about its own method. If you cannot tell how a figure was made, leave it out. An input or an assumption gets no rule.
- Do not pick a formula because its result happens to fit, and do not drop one because it does not.
- Do not tie figures that only happen to be equal, or are about different things or years.
- One rule per figure where possible. The reason is at most eight words and contains no numbers.`

export const REVIEW = `${SYSTEM}

You are now in the second round. Rules were written in the first round and worked out. You get two lists.

BROKEN: rules whose result is not the printed number. Either the document is wrong, which is what this check is for, or the rule is not what the document says. For each one read the document again and answer with one line:
keep #64 | reason                     the rule is what the document says, so the number really is off
drop #64 | reason                     the document never says this
#64 = ... | reason                    the document clearly says another way to work it out
Never drop or change a rule merely because it does not fit. Replace it only if the document itself describes the other way.

OPEN: numbers that have no rule yet. Write a rule for each one that is worked out from other printed numbers or repeats one printed elsewhere, also when the two do not match exactly. Leave out true inputs and assumptions without a line.`

export const askReview = (text: string, broken: string[], open: string[]) =>
  `${text}\n\nBROKEN\n${broken.join('\n') || 'none'}\n\nOPEN\n${open.join('\n') || 'none'}\n\nAnswer line by line.`

export const ask = (text: string) => `${text}\n\nWrite the rules.`
