# Written by hand from the wording of the documents. v["key"] is the PRINTED value without its sign.
# Loaded by verify.py.


@F("06", "own")
def _(v): return v["spon"] / (v["spon"] + v["roll"])          # share of common equity


@F("06", "owr")
def _(v): return v["roll"] / (v["spon"] + v["roll"])


@F("07", "dso")
def _(v): return v["ar12"] / v["sales"] * 365                  # "365-day year"


@F("07", "dio")
def _(v): return v["iv12"] / v["cogs"] * 365


@F("08", "ex2")
def _(v): return v["cash2"] + v["pn"] * v["note2"] + v["pr"] * v["roll2"]


@F("09", "wev")
def _(v): return v["wl"] * v["evl"] + v["wb"] * v["ev"] + v["wh"] * v["evh"]


@F("11", "need")
def _(v): return v["cmin"] * v["ds"] + v["cx25"] + v["tx25"]   # EBITDA at which coverage equals the minimum


@F("12", "pa1")
def _(v): return v["mnp1"] + (v["mxp1"] - v["mnp1"]) * (v["a1"] - v["th1"]) / (v["tg1"] - v["th1"])


@F("12", "pa3")
def _(v): return v["mnp3"] + (v["mxp3"] - v["mnp3"]) * (v["a3"] - v["th3"]) / (v["tg3"] - v["th3"])


@F("13", "rdy")
def _(v): return (v["rm"] - v["rmk"]) * 12


@F("15", "ke")
def _(v): return v["rf"] + v["beta"] * v["erp"] + v["sz"] + v["sp0"]


@F("15", "ig")
def _(v): return (v["tv"] * v["r"] - v["cf5"]) / (v["tv"] + v["cf5"])   # exit value = cf5 * (1+g) / (r-g)


def _grid(rate, mult):
    def f(v):
        r = v[rate]
        return sum(v["cf%d" % i] * (1 + r) ** -v["yr%d" % i] for i in range(1, 6)) + v[mult] * v["eb5"] * (1 + r) ** -v["n5"]
    return f


for _i, _r in enumerate(("rl", "r", "rh")):
    for _j, _m in enumerate(("xl", "xm", "xh")):
        if (_i, _j) != (1, 1):
            F("15", "s%d%d" % (_i, _j))(_grid(_r, _m))


@F("18", "hd")
def _(v): return v["cf25"] - v["cm"] * v["nd"]


@F("20", "nr1")
def _(v): return (v["op1"] + v["ex1"] - v["co1"] - v["ch1"]) / v["op1"]


@F("20", "nr2")
def _(v): return (v["cl1"] + v["ex2"] - v["co2"] - v["ch2"]) / v["cl1"]


@F("23", "pn3")
def _(v): return v["pay3"] * ann(v["dr"], v["y3"])
