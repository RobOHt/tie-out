"""Small authoring kit for the test documents (standard library only).

Definitions, one per line:
    key fmt = expression            expression may use earlier keys -> derived, otherwise -> input
    key[23,24,25] fmt = a ; b ; c   one value per period
    key[24,25] fmt = rev@/rev#-1    @ = this period, # = the period before
    name{1-5} inside an expression expands to name1,name2,...,name5
Values are carried unrounded; rounding happens only when a figure is printed.

Body text: [[key]] prints a figure, [[key~m2]] prints it in another format.
The first plain [[key]] is the figure itself, every other mention is a restatement.
"""
import html
import os
import re
import statistics
from decimal import Decimal, ROUND_HALF_UP

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "html")


def half_up(x, places=0):
    q = Decimal(1).scaleb(-places)
    return Decimal(repr(round(float(x), 10))).quantize(q, rounding=ROUND_HALF_UP)


def _quart(vals, p):
    v = sorted(vals)
    pos = (len(v) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def _sp(*a):
    n = len(a) // 2
    return sum(x * y for x, y in zip(a[:n], a[n:]))


FUN = {
    "tot": lambda *a: sum(a),
    "med": lambda *a: statistics.median(a),
    "mean": lambda *a: sum(a) / len(a),
    "q1": lambda *a: _quart(a, 0.25),
    "q3": lambda *a: _quart(a, 0.75),
    "sp": _sp,
    "cagr": lambda a, b, n: (b / a) ** (1 / n) - 1,
    "mx": max,
    "mn": min,
    "rnd": lambda x, p=0: float(half_up(x, p)),
    "pmt": lambda pv, r, n: pv * r / (1 - (1 + r) ** -n),
}


def expand_range(txt):
    out = []
    for part in txt.split(","):
        part = part.strip()
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            w = len(m.group(1))
            out += [str(i).zfill(w) for i in range(int(m.group(1)), int(m.group(2)) + 1)]
        else:
            out.append(part)
    return out


def rep(tmpl, names, start=1):
    """Repeat a row template: @ = running number, ^1, ^2 ... = fields of the tuple."""
    out = []
    for i, nm in enumerate(names, start):
        t = tmpl.replace("@", str(i))
        nm = nm if isinstance(nm, tuple) else (nm,)
        for j, f in enumerate(nm, 1):
            t = t.replace("^%d" % j, f)
        out.append(t)
    return "\n".join(out)


BASE_CSS = """
@page { size: letter; margin: 0.7in 0.8in; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
.page { min-height: 9.45in; display: flex; flex-direction: column; break-after: page; }
.page:last-of-type { break-after: auto; }
.foot { margin-top: auto; padding-top: 8pt; }
table { border-collapse: collapse; width: 100%; }
td, th { vertical-align: top; }
td.r, th.r { text-align: right; white-space: nowrap; }
td.l, th.l { text-align: left; }
span[data-n] { white-space: nowrap; }
@media screen { body { background: #e9e9e9; } .page { background: #fff; width: 8.5in; margin: 14px auto; padding: 0.7in 0.8in; min-height: 11in; } }
"""


class Doc:
    def __init__(self, nn, slug, title, cur="$", neg="br", times="x", css="", lang="en"):
        self.nn, self.slug, self.title = nn, slug, title
        self.cur, self.neg, self.times, self.css, self.lang = cur, neg, times, css, lang
        self.val, self.fmt, self.src = {}, {}, {}
        self.pages = []

    # ---------------------------------------------------------------- figures
    def define(self, text):
        for line in text.strip().splitlines():
            line = line.split("//")[0].strip()
            if not line:
                continue
            m = re.match(r"(\w+)(?:\[([^\]]+)\])?\s+(\S+)\s*=\s*(.+)$", line)
            if not m:
                raise ValueError("doc %s: cannot read %r" % (self.nn, line))
            key, per, fmt, expr = m.groups()
            if not per:
                self._one(key, fmt, expr)
                continue
            per = expand_range(per)
            parts = [p.strip() for p in expr.split(";")]
            if len(parts) == 1:
                parts = parts * len(per)
            if len(parts) != len(per):
                raise ValueError("doc %s: %s has %d values for %d periods" % (self.nn, key, len(parts), len(per)))
            for p, e in zip(per, parts):
                prev = str(int(p) - 1).zfill(len(p)) if p.isdigit() else ""
                self._one(key + p, fmt, e.replace("@", p).replace("#", prev))
        return self

    def _one(self, key, fmt, expr):
        if key in FUN:
            raise ValueError("doc %s: %s is the name of a function" % (self.nn, key))
        if key in self.val:
            raise ValueError("doc %s: duplicate key %s" % (self.nn, key))
        expr = re.sub(r"(\w+)\{([^}]+)\}", lambda m: ",".join(m.group(1) + p for p in expand_range(m.group(2))), expr)
        used = []
        for name in re.findall(r"[A-Za-z_]\w*", expr):
            if name in FUN:
                continue
            if name not in self.val:
                raise ValueError("doc %s: %s uses unknown %s" % (self.nn, key, name))
            if name not in used:
                used.append(name)
        self.val[key] = eval(expr, {"__builtins__": {}}, {**FUN, **self.val})
        self.fmt[key] = fmt
        self.src[key] = used

    def show(self, v, fmt):
        if fmt.startswith("-"):
            v, fmt = -v, fmt[1:]
        m = re.fullmatch(r"([a-zA-Z]+)(\d?)", fmt)
        kind, dig = m.group(1), m.group(2)
        pl = int(dig) if dig else 0
        cur = self.cur
        scale, pre, post = {
            "n": (1, "", ""), "i": (1, "", ""), "d": (1, cur, ""),
            "k": (1000, "", ""), "dk": (1000, cur, ""), "K": (1000, cur, "K"),
            "m": (1e6, cur, "M"), "mm": (1e6, cur, " million"), "mn": (1e6, "", ""),
            "p": (0.01, "", "%"), "x": (1, "", self.times), "f": (1, "", ""),
        }[kind]
        q = half_up(v / scale, pl)
        s = pre + "{:,}".format(abs(q)) + post
        if q < 0:
            s = "(" + s + ")" if self.neg == "br" else "\u2212" + s
        return s

    # ---------------------------------------------------------------- text
    def page(self, body, cls=""):
        self.pages.append((body, cls))
        return self

    def _table(self, m):
        head = [x.strip() for x in m.group(1).split(";")]
        cls, per, left = head[0], [], 1
        for h in head[1:]:
            k, _, v = h.partition("=")
            if k == "p":
                per = expand_range(v)
            if k == "l":
                left = int(v)
        rows, ncol = [], 0
        for line in m.group(2).strip().splitlines():
            line = line.strip()
            if not line:
                continue
            code, _, rest = line.partition("|")
            cells = []
            for c in re.split(r"\s*\|\s*", rest):
                c = c.strip()
                mm = re.fullmatch(r"\*(\w+?)(?::([\w,\-]+))?(~\S+)?", c)
                if mm:
                    ps = expand_range(mm.group(2)) if mm.group(2) else per
                    cells += ["[[%s%s%s]]" % (mm.group(1), p, mm.group(3) or "") for p in ps]
                else:
                    cells.append(c)
            ncol = max(ncol, len(cells))
            rows.append((code.strip(), cells))
        out = ['<table class="%s">' % cls]
        for code, cells in rows:
            if code == "c":
                out.append("<caption>%s</caption>" % cells[0])
                continue
            tag = "th" if code == "h" else "td"
            if code == "s" and len(cells) == 1:
                out.append('<tr class="s"><td colspan="%d">%s</td></tr>' % (ncol, cells[0]))
                continue
            tds = "".join('<%s class="%s">%s</%s>' % (tag, "l" if i < left else "r", c, tag)
                          for i, c in enumerate(cells))
            out.append('<tr class="%s">%s</tr>' % (code, tds))
        out.append("</table>")
        return "\n".join(out)

    def render(self):
        body = ""
        n = len(self.pages)
        for i, (b, cls) in enumerate(self.pages, 1):
            b = b.replace("{{p}}", str(i)).replace("{{np}}", str(n))
            body += '<section class="page %s">\n%s\n</section>\n' % (cls, b.strip())
        body = re.sub(r"^@t([^\n]*)\n(.*?)^@end", self._table, body, flags=re.S | re.M)
        # ensure every primary exists
        primary, seen = {}, {}
        toks = list(re.finditer(r"\[\[(\w+)(?:~([^\]]+))?\]\]", body))
        for i, t in enumerate(toks):
            k = t.group(1)
            if k not in self.val:
                raise ValueError("doc %s: text uses unknown figure %s" % (self.nn, k))
            if not t.group(2) and k not in primary:
                primary[k] = i
        for i, t in enumerate(toks):  # no plain mention: take the first full-precision one
            if t.group(1) not in primary and t.group(2).lstrip("-")[0] not in "mK":
                primary[t.group(1)] = i
        for i, t in enumerate(toks):
            if t.group(1) not in primary:
                primary[t.group(1)] = i
                if t.group(2).lstrip("-")[0] in "mK":
                    print("  note doc %s: %s printed only as %s" % (self.nn, t.group(1), t.group(2)))
        for k in self.val:
            if k not in primary:
                print("  WARNING doc %s: %s is defined but never printed" % (self.nn, k))
        for k in primary:
            for s in self.src[k]:
                if s not in primary:
                    raise ValueError("doc %s: %s needs %s, which is not printed" % (self.nn, k, s))
        self.count = dict(input=0, derived=0, restated=0)
        idx = {t.start(): i for i, t in enumerate(toks)}

        def sub(t):
            k, f = t.group(1), t.group(2) or self.fmt[t.group(1)]
            txt = html.escape(self.show(self.val[k], f))
            if primary[k] == idx[t.start()]:
                kind = "derived" if self.src[k] else "input"
                name, frm = k, ",".join(self.src[k])
            else:
                seen[k] = seen.get(k, 0) + 1
                kind, name, frm = "restated", "%s__r%d" % (k, seen[k]), k
            self.count[kind] += 1
            return '<span data-n="%s" data-k="%s" data-from="%s">%s</span>' % (name, kind, frm, txt)

        body = re.sub(r"\[\[(\w+)(?:~([^\]]+))?\]\]", sub, body)
        return ('<!DOCTYPE html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n<title>%s</title>\n<style>%s%s</style>\n'
                "</head>\n<body>\n%s</body>\n</html>\n" % (self.lang, html.escape(self.title), BASE_CSS, self.css, body))

    def write(self):
        txt = self.render()
        with open(os.path.join(OUT, "%s-%s.html" % (self.nn, self.slug)), "w", encoding="utf-8") as f:
            f.write(txt)
        return self.count
