"""Independent check of html/*.html. Shares no code with the generator and reads only the finished files.

  python3 gen/verify.py            structure, restatements, re-derivation from PRINTED values, unwrapped figures
  python3 gen/verify.py -v         also list the rule that reproduced each derived figure
  python3 gen/verify.py --mutate   how many derived figures would still "pass" if they were 3% off (a test of this test)

A derived figure passes if a rule applied to the printed values of ALL its sources gives the printed result,
allowing half a unit in the last printed digit of every source and of the result.
Rules are searched for (sums, ratios, growth, averages, quartiles, present values ...). Figures that need a
particular formula are listed by hand in FORMULAS, written from the documents' own words.
"""
import glob
import html
import itertools
import math
import os
import re
import statistics
import sys
from html.parser import HTMLParser

HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "html")
sys.setrecursionlimit(10000)


class Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.figs, self.cur, self.text, self.bare, self.skip = [], None, [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("style", "title"):
            self.skip += 1
        if tag == "script" or any(k in ("src", "href") for k in a):
            self.figs.append(dict(n="!external", k="?", src=[], t=tag))
        if tag == "span" and "data-n" in a:
            self.cur = dict(n=a["data-n"], k=a.get("data-k"), src=[x for x in a.get("data-from", "").split(",") if x], t="")

    def handle_endtag(self, tag):
        if tag in ("style", "title"):
            self.skip -= 1
        if tag == "span" and self.cur:
            self.figs.append(self.cur)
            self.cur = None
        if tag in ("td", "th", "p", "div", "li", "caption", "h1", "h2", "tr"):
            self.bare.append(" \n ")

    def handle_data(self, d):
        if self.skip:
            return
        if self.cur is not None:
            self.cur["t"] += d
            self.bare.append("\u00a4")
        else:
            self.bare.append(d)


def parse(t):
    """-> (value, half unit, kind)"""
    s = t.strip()
    neg = (s.startswith("(") and s.endswith(")")) or "\u2212" in s
    m = re.search(r"\d[\d,]*(?:\.(\d+))?", s)
    if not m:
        raise ValueError("no number in %r" % t)
    v = float(m.group(0).replace(",", ""))
    h = 0.5 * 10 ** -len(m.group(1) or "")
    kind, sc = "num", 1.0
    if "%" in s:
        kind, sc = "pct", 0.01
    elif re.search(r"[x\u00d7]$", s):
        kind = "mult"
    elif "million" in s or re.search(r"M\)?$", s):
        kind, sc = "money", 1e6
    elif re.search(r"K\)?$", s):
        kind, sc = "money", 1e3
    elif "$" in s:
        kind = "money"
    return (-v if neg else v) * sc, h * sc, kind


def quart(v, p):
    v = sorted(v)
    x = (len(v) - 1) * p
    i = int(x)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


def sprod(v):
    n = len(v) // 2
    return sum(a * b for a, b in zip(v[:n], v[n:]))


def pmt(pv, r, n):
    return pv * r / (1 - (1 + r) ** -n)


def ann(r, n):
    return (1 - (1 + r) ** -n) / r


# formulas a reader would take from the text; v[...] = printed value (magnitude) of a figure in that document
FORMULAS = {}


def F(doc, key):
    def deco(f):
        FORMULAS[(doc, key)] = f
        return f
    return deco


def rules(n):
    """(name, function of list of magnitudes)"""
    out = []
    add = lambda nm, f: out.append((nm, f))
    if n == 1:
        add("only component of the total", lambda v: v[0])
        for c in (12, 1 / 12, 4, 0.25, 2, 0.5):
            add("times %.3g" % c, lambda v, c=c: v[0] * c)
        add("one minus", lambda v: 1 - v[0])
    # signed sums over all sources
    if n >= 2:
        if n <= 11:
            for sg in itertools.product((1, -1), repeat=n - 1):
                add("signed sum", lambda v, sg=(1,) + sg: abs(sum(a * b for a, b in zip(sg, v))))
        else:
            for fl in itertools.chain([()], itertools.combinations(range(n), 1), itertools.combinations(range(n), 2)):
                add("signed sum", lambda v, fl=fl: sum(-x if i in fl else x for i, x in enumerate(v)))
        add("mean", lambda v: sum(v) / len(v))
        add("median", lambda v: statistics.median(v))
        add("min", min)
        add("max", max)
        add("product", lambda v: math.prod(v))
    if n >= 4:
        add("first quartile", lambda v: quart(v, 0.25))
        add("third quartile", lambda v: quart(v, 0.75))
    if n >= 4 and n % 2 == 0:
        add("sum of products", sprod)
        add("weighted average", lambda v: sprod(v) / sum(v[:len(v) // 2]))
        add("weighted average", lambda v: sprod(v) / sum(v[len(v) // 2:]))
    # one source set against the (signed) sum of the others
    if 2 <= n <= 8:
        for i in range(n):
            for sg in itertools.product((1, -1), repeat=max(0, n - 2)):
                def rest(v, i=i, sg=(1,) + sg):
                    o = [x for j, x in enumerate(v) if j != i]
                    return abs(sum(a * b for a, b in zip(sg, o)))
                add("ratio", lambda v, i=i, r=rest: r(v) / v[i])
                add("ratio", lambda v, i=i, r=rest: v[i] / r(v))
                add("ratio less one", lambda v, i=i, r=rest: abs(v[i] / r(v) - 1))
                add("times sum", lambda v, i=i, r=rest: v[i] * r(v))
    for p in itertools.permutations(range(n)) if n in (2, 3, 4) else ():
        g = lambda f, p=p: (lambda v: f(*[v[i] for i in p]))
        if n == 2:
            add("change", g(lambda a, b: abs(a / b - 1)))
            add("a(1-b)", g(lambda a, b: a * (1 - b)))
            add("a(1+b)", g(lambda a, b: a * (1 + b)))
            add("a/(1-b)", g(lambda a, b: a / (1 - b)))
            add("a/(1+b)", g(lambda a, b: a / (1 + b)))
            add("discount factor", g(lambda a, b: (1 + a) ** -b))
            add("power", g(lambda a, b: (1 + a) ** b))
            for k in range(2, 6):
                add("compound growth %d years" % k, g(lambda a, b, k=k: (a / b) ** (1 / k) - 1))
            add("monthly rate x 12", g(lambda a, b: a * b * 12))
        if n == 3:
            add("a*b/c", g(lambda a, b, c: a * b / c))
            add("a*b+c", g(lambda a, b, c: a * b + c))
            add("a*b-c", g(lambda a, b, c: a * b - c))
            add("a+b/c", g(lambda a, b, c: a + b / c))
            add("a*b*(1-c)", g(lambda a, b, c: a * b * (1 - c)))
            add("1-a/b/c", g(lambda a, b, c: 1 - a / b / c))
            add("present value", g(lambda a, b, c: a / (1 + b) ** c))
            add("level payment", g(lambda a, b, c: pmt(a, b, c)))
            add("level payment, monthly", g(lambda a, b, c: pmt(a, b / 12, c)))
            add("1-(1-a)(1-b)", g(lambda a, b, c: 1 - (1 - a) * (1 - b)))
        if n == 4:
            add("a*b+c*d", g(lambda a, b, c, d: a * b + c * d))
            add("(a-b)*c+d", g(lambda a, b, c, d: (a - b) * c + d))
            add("a/b/c-d", g(lambda a, b, c, d: a * b - c * d))
    return out


CACHE = {}


def near(f, vals, tols, T, tT):
    try:
        m = f(vals)
        if isinstance(m, complex) or m != m:
            return False
        slack = tT * 1.0001 + abs(m) * 1e-9
        if abs(m - T) <= slack:
            return True
        if abs(m - T) > 0.2 * abs(T) + 100 * tT and abs(m - T) > 0.2 * abs(m):
            return False
        for i, h in enumerate(tols):
            w = list(vals)
            w[i] += h
            up = abs(f(w) - m)
            w[i] -= 2 * h
            slack += max(up, abs(f(w) - m))
        return abs(m - T) <= slack
    except (ZeroDivisionError, OverflowError, ValueError, TypeError):
        return False


def derive(doc, fig, idx, T=None):
    """name of the first rule that reproduces the figure, or None"""
    val, tT, kind = parse(fig["t"])
    T = abs(val) if T is None else T
    src = [parse(idx[s]["t"]) for s in fig["src"]]
    vals, tols, kinds = [abs(s[0]) for s in src], [s[1] for s in src], [s[2] for s in src]
    n = len(src)
    if (doc, fig["n"]) in FORMULAS:
        f = FORMULAS[(doc, fig["n"])]
        names = fig["src"]
        ok = near(lambda v: f(dict(zip(names, v))), vals, tols, T, tT)
        return "formula" if ok else None
    if n not in CACHE:
        CACHE[n] = rules(n)
    # printed units may differ (thousands in a table, dollars in text)
    money = [i for i, k in enumerate(kinds) if k in ("num", "money")]
    combos = [(1,) * n]
    if n <= 3:
        combos += [c for c in itertools.product((1, 1000), repeat=n) if any(x != 1 for x in c) and all(c[i] == 1 for i in range(n) if i not in money)]
    for c in combos:
        v2, t2 = [a * b for a, b in zip(vals, c)], [a * b for a, b in zip(tols, c)]
        for ts in ((1,) if kind in ("pct", "mult") else (1, 1000, 1e6)):
            for nm, f in CACHE[n]:
                if near(f, v2, t2, T * ts, tT * ts):
                    return nm + ("" if ts == 1 and set(c) == {1} else " (units)")
    return None


# ---------------------------------------------------------------- formulas written by hand
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_formulas.py")).read())


LINT = re.compile(r"(?:C\$|\$)\s?\d[\d,.]*(?:\s?(?:million|thousand|[MK]\b))?|\d[\d,.]*\s?%|\b\d+(?:\.\d+)?[x\u00d7](?!\w)|\b\d{1,3}(?:,\d{3})+\b|\b\d+\.\d+\b(?!\w)")


def main():
    verbose, mutate = "-v" in sys.argv, "--mutate" in sys.argv
    only = [a for a in sys.argv[1:] if a.isdigit()]
    bad = tot = okd = slip = 0
    for path in sorted(glob.glob(os.path.join(HTML, "*.html"))):
        doc = os.path.basename(path)[:2]
        if only and doc not in only:
            continue
        r = Reader()
        r.feed(open(path, encoding="utf-8").read())
        errs, idx = [], {}
        for f in r.figs:
            if f["n"] in idx:
                errs.append("duplicate key " + f["n"])
            idx[f["n"]] = f
        nk = dict(input=0, derived=0, restated=0)
        miss = []
        for f in r.figs:
            if f["k"] not in nk:
                errs.append("bad kind or external reference: %s %s" % (f["n"], f["t"]))
                continue
            nk[f["k"]] += 1
            parse(f["t"])
            for s in f["src"]:
                if s not in idx:
                    errs.append("%s: source %s does not exist" % (f["n"], s))
                elif s == f["n"]:
                    errs.append("%s: is its own source" % s)
            if f["k"] == "input":
                if f["src"]:
                    errs.append("%s: input with sources" % f["n"])
                continue
            if not f["src"]:
                errs.append("%s: no source" % f["n"])
                continue
            if any(s not in idx for s in f["src"]):
                continue
            if f["k"] == "restated":
                a, b = parse(f["t"]), parse(idx[f["src"][0]]["t"])
                if len(f["src"]) != 1 or idx[f["src"][0]]["k"] == "restated":
                    errs.append("%s: must repeat one original figure" % f["n"])
                if not any(abs(abs(a[0]) * k - abs(b[0])) <= (a[1] * k + b[1]) * 1.0001 for k in (1, 1000, 0.001)):
                    errs.append("%s: prints %s, original %s" % (f["n"], f["t"], idx[f["src"][0]]["t"]))
                continue
            how = derive(doc, f, idx)
            if how:
                okd += 1
                if verbose:
                    print("   %s %-8s %-14s %-24s <- %s" % (doc, f["n"], f["t"], how, ", ".join(idx[s]["t"] for s in f["src"][:8])))
                if mutate:
                    T = abs(parse(f["t"])[0])
                    slip += bool(derive(doc, f, idx, T * 1.03 if T else 1))
            else:
                miss.append("%s = %s <- %s" % (f["n"], f["t"], ", ".join("%s=%s" % (s, idx[s]["t"]) for s in f["src"])))
        tot += nk["derived"]
        bare = re.sub(r"[ \t]+", " ", "".join(r.bare))
        lint = [m.group(0) for m in LINT.finditer(bare)]
        lint = [x for x in lint if x not in ("100%", "100.0%")]
        print("%s input %3d derived %3d restated %3d  | re-derived %d/%d%s" % (
            os.path.basename(path)[:-5].ljust(38), nk["input"], nk["derived"], nk["restated"], nk["derived"] - len(miss), nk["derived"],
            "  | not wrapped: " + ", ".join(lint) if lint else ""))
        for e in errs:
            print("   ERROR", e)
        for e in miss:
            print("   NOT RE-DERIVED", e)
        bad += len(errs) + len(miss)
    print("\nderived figures re-derived from printed values: %d of %d; problems: %d" % (okd, tot, bad))
    if mutate:
        print("of these, still accepted when shifted by 3%%: %d (%.1f%%)" % (slip, 100 * slip / max(1, okd)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
