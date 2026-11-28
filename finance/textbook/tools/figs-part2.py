import json
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm

LAB = Path("/home/gian/agfarms/bucket-foundation/finance/lab")
sys.path.insert(0, str(LAB))
from lab import data

OUT = Path("/home/gian/agfarms/bucket-foundation/finance/textbook/figures")
OUT.mkdir(parents=True, exist_ok=True)
INK, BLUE, ORANGE, GREY, RED, GREEN = "#222222", "#1f5fa8", "#d9822b", "#9a9a9a", "#b8322a", "#2e8540"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 12, "axes.titleweight": "bold", "figure.dpi": 130})
which = set(sys.argv[1:])


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=130)
    plt.close(fig)
    print("wrote", name)


def dd(series):
    return series / series.cummax() - 1


if not which or "8" in which:
    f = data.french("ff3")
    mkt = f["Mkt-RF"] + f["RF"]
    w = (1 + mkt).cumprod()
    b = (1 + f["RF"]).cumprod()
    years = (len(mkt)) / 12
    print("ch8 market cagr", w.iloc[-1] ** (1 / years) - 1, "vol", mkt.std() * np.sqrt(12), "bill cagr", b.iloc[-1] ** (1 / years) - 1)
    print("ch8 $1 grows to", w.iloc[-1], "bills", b.iloc[-1], "start", mkt.index[0], "end", mkt.index[-1])
    d = dd(w)
    print("ch8 max dd", d.min(), d.idxmin())
    peak = w.loc[:d.idxmin()].idxmax()
    rec = w.loc[d.idxmin():][w.loc[d.idxmin():] >= w.loc[peak]].index[0]
    print("ch8 peak", peak, "recover", rec)
    for a, z in [("2007-10", "2009-03"), ("1999-12", "2002-09"), ("2020-01", "2020-03"), ("2021-12", "2022-09"), ("1973-01", "1974-09")]:
        seg = w.loc[a:z]
        print("ch8 dd window", a, z, seg.min() / seg.max() - 1)
    worst_m = mkt.nsmallest(3)
    print("ch8 worst months", worst_m)
    print("ch8 share of negative years", ((1 + mkt).resample("YE").prod() - 1).lt(0).mean())
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.semilogy(w.index, w, color=BLUE, label="US stock market")
    ax.semilogy(b.index, b, color=GREY, label="Treasury bills")
    ax.set_title("What $1 became, July 1926 to Sep 2026")
    ax.set_ylabel("Dollars, log scale")
    ax.annotate(f"${w.iloc[-1]:,.0f}", (w.index[-1], w.iloc[-1]), xytext=(-40, -15), textcoords="offset points", color=BLUE)
    ax.annotate(f"${b.iloc[-1]:,.0f}", (b.index[-1], b.iloc[-1]), xytext=(-25, 8), textcoords="offset points", color=GREY)
    ax.legend(frameon=False, loc="upper left")
    ax.text(0, -0.14, "Source: Ken French Data Library, Mkt-RF plus RF, monthly, before taxes and fees.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "08-1-market-growth.png")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.fill_between(d.index, d * 100, 0, color=RED, alpha=0.6)
    ax.set_title("How far below its last high the market sat")
    ax.set_ylabel("Drawdown, %")
    ax.annotate(f"{d.min()*100:.0f}%, {d.idxmin():%b %Y}", (d.idxmin(), d.min() * 100), xytext=(20, 5), textcoords="offset points")
    ax.text(0, -0.16, "Source: Ken French Data Library, US market total return, monthly.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "08-2-market-drawdown.png")
    ind = data.french("ind10").loc["1963":]
    vols = []
    cols = list(ind.columns)
    for k in range(1, 11):
        vs = [ind[list(c)].mean(axis=1).std() * np.sqrt(12) for c in itertools.combinations(cols, k)]
        vols.append(np.mean(vs))
    print("ch8 diversification vols", [round(v, 4) for v in vols], "single avg", vols[0])
    avg_corr = ind.corr().values[np.triu_indices(10, 1)].mean()
    print("ch8 avg industry corr", avg_corr)
    crisis = ind.loc["2008-09":"2009-02"]
    print("ch8 crisis corr", crisis.corr().values[np.triu_indices(10, 1)].mean())
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(range(1, 11), np.array(vols) * 100, "o-", color=BLUE)
    ax.set_xticks(range(1, 11))
    ax.set_xlabel("Number of US industries held in equal amounts")
    ax.set_ylabel("Yearly volatility, %")
    ax.set_title("Each added industry cuts the swings, then the cuts shrink")
    ax.set_ylim(0, max(vols) * 115)
    ax.text(0, -0.2, "Source: Ken French 10 industry portfolios, monthly 1963 to 2026; average over every combination.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "08-3-diversification.png")

if not which or "9" in which:
    s = data.shiller()
    s = s.loc["1881":]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(s.index, s["CAPE"], color=BLUE)
    med = s["CAPE"].median()
    ax.axhline(med, color=GREY, ls="--")
    ax.text(s.index[5], med + 1, f"median {med:.1f}", color=GREY)
    for date, label in [("1929-09", "1929"), ("1966-01", "1966"), ("1999-12", "1999"), ("2021-12", "2021")]:
        v = s.loc[date, "CAPE"].iloc[0]
        ax.annotate(f"{label}: {v:.1f}", (pd.Timestamp(date), v), xytext=(-30, 8), textcoords="offset points", fontsize=9)
    ax.set_title("Price over ten years of average earnings, US stocks")
    ax.set_ylabel("CAPE")
    ax.text(0, -0.16, "Source: Robert Shiller, ie_data.xls, monthly 1881 to Sep 2024.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "09-1-cape-history.png")
    print("ch9 cape median", med, "max", s["CAPE"].max(), s["CAPE"].idxmax(), "min", s["CAPE"].min(), s["CAPE"].idxmin())
    p, dv, cpi = s["P"], s["D"].ffill(), s["CPI"]
    tr = (p + dv / 12).div(p.shift(1)).fillna(1)
    real = (tr / (cpi / cpi.shift(1))).fillna(1).cumprod()
    fwd = (real.shift(-120) / real) ** (1 / 10) - 1
    df = pd.DataFrame({"cape": s["CAPE"], "fwd": fwd}).dropna()
    print("ch9 obs", len(df), df.index[0], df.index[-1], "corr", df.corr().iloc[0, 1])
    q = pd.qcut(df["cape"], 5)
    print("ch9 quintiles", df.groupby(q, observed=True)["fwd"].agg(["mean", "min", "max", "count"]))
    fig, ax = plt.subplots(figsize=(7, 4.4))
    ax.scatter(df["cape"], df["fwd"] * 100, s=4, color=BLUE, alpha=0.4)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlabel("CAPE at the start")
    ax.set_ylabel("Real return a year over the next 10 years, %")
    ax.set_title("Expensive starts, lower ten-year returns, wide spread")
    ax.text(0, -0.17, "Source: Shiller monthly data, real total return with dividends, start months 1881 to 2014.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "09-2-cape-vs-forward.png")

if not which or "10" in which:
    f = data.french("ff3")
    u = data.french("mom")["Mom"]
    fac = pd.DataFrame({"Value, HML": f["HML"], "Size, SMB": f["SMB"], "Momentum, UMD": u}).dropna()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    pubs = {"Value, HML": 1992, "Size, SMB": 1981, "Momentum, UMD": 1993}
    colors = {"Value, HML": BLUE, "Size, SMB": GREY, "Momentum, UMD": ORANGE}
    for c in fac:
        cum = (1 + fac[c]).cumprod()
        ax.semilogy(cum.index, cum, color=colors[c], label=c)
        pre = fac[c].loc[:str(pubs[c])]
        post = fac[c].loc[str(pubs[c] + 1):]
        sr = lambda x: x.mean() / x.std() * np.sqrt(12)
        print("ch10", c, "pre mean/yr", pre.mean() * 12, "sr", sr(pre), "post mean/yr", post.mean() * 12, "sr", sr(post), "maxdd", dd(cum).min(), dd(cum).idxmin())
        for yr in [2007, 2020]:
            pass
    for c, yr in pubs.items():
        ax.axvline(pd.Timestamp(f"{yr}-12-31"), color=colors[c], ls=":", lw=1)
    ax.set_title("Three famous factors, before costs, with publication years dotted")
    ax.set_ylabel("Growth of $1, log scale")
    ax.legend(frameon=False, loc="upper left")
    ax.text(0, -0.14, "Source: Ken French Data Library. Long-short paper portfolios, no trading costs.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "10-1-factor-curves.png")
    hml = (1 + f["HML"]).cumprod()
    print("ch10 HML 2007-2020 change", hml.loc["2020-09"].iloc[0] / hml.loc["2006-12"].iloc[0] - 1)
    print("ch10 mom 2009 crash", ((1 + u.loc["2009-03":"2009-05"]).prod() - 1))
    mkt = f["Mkt-RF"] + f["RF"]
    idx = (1 + mkt).cumprod()
    ma = idx.rolling(10).mean()
    on = (idx > ma).shift(1).fillna(False)
    cost = on.astype(int).diff().abs().fillna(0) * 0.0005
    strat = np.where(on, mkt, f["RF"]) - cost
    strat = pd.Series(strat, index=mkt.index).loc["1927":]
    bh = mkt.loc["1927":]
    cs, cb = (1 + strat).cumprod(), (1 + bh).cumprod()
    sr = lambda x, rf: (x - rf).mean() / (x - rf).std() * np.sqrt(12)
    rf = f["RF"].loc["1927":]
    print("ch10 trend cagr", cs.iloc[-1] ** (12 / len(cs)) - 1, "bh", cb.iloc[-1] ** (12 / len(cb)) - 1, "dd", dd(cs).min(), dd(cb).min(), "sr", sr(strat, rf), sr(bh, rf), "switches/yr", on.astype(int).diff().abs().sum() / (len(on) / 12))
    fig, axs = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    axs[0].semilogy(cb.index, cb, color=GREY, label="Hold the market")
    axs[0].semilogy(cs.index, cs, color=BLUE, label="Hold only when above its 10-month average")
    axs[0].legend(frameon=False, loc="upper left")
    axs[0].set_title("A simple trend rule: similar growth, shallower holes")
    axs[0].set_ylabel("Growth of $1, log")
    axs[1].fill_between(cb.index, dd(cb) * 100, 0, color=GREY, alpha=0.5)
    axs[1].plot(cs.index, dd(cs) * 100, color=BLUE, lw=1)
    axs[1].set_ylabel("Drawdown, %")
    axs[1].text(0, -0.35, "Source: French market return, monthly from 1927; 5 bps per switch; cash earns T-bills. Illustration, a cousin of the lab's 200-day rule.", transform=axs[1].transAxes, fontsize=8, color=GREY)
    save(fig, "10-2-trend-rule.png")

if not which or "11" in which:
    fb = data.football_all()
    rows = []
    for side in "HDA":
        col = f"PSC{side}"
        if col not in fb:
            continue
        sub = fb[["FTR", "PSCH", "PSCD", "PSCA"]].dropna()
        sub = sub[sub[col] > 1]
        over = 1 / sub["PSCH"] + 1 / sub["PSCD"] + 1 / sub["PSCA"]
        rows.append(pd.DataFrame({"odds": sub[col], "p": 1 / sub[col], "pnv": (1 / sub[col]) / over, "won": (sub["FTR"] == side).astype(float)}))
    bets = pd.concat(rows)
    bets["ret"] = bets["won"] * bets["odds"] - 1
    bins = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1]
    g = bets.groupby(pd.cut(bets["p"], bins), observed=True).agg(n=("won", "size"), price=("p", "mean"), win=("won", "mean"), roi=("ret", "mean"), sd=("ret", "std"))
    g["se"] = g["sd"] / np.sqrt(g["n"])
    print("ch11 pinnacle closing calibration\n", g)
    print("ch11 pinnacle n bets", len(bets), "matches", len(bets) / 3)
    fav, lng = bets[bets.p >= .7].ret, bets[bets.p <= .3].ret
    print("ch11 fav roi", fav.mean(), "long roi", lng.mean(), "t", (fav.mean() - lng.mean()) / np.sqrt(fav.var() / len(fav) + lng.var() / len(lng)))
    kh = data.kalshi_history()
    kh = kh[(kh.p_prev >= 0.02) & (kh.p_prev <= 0.98)]
    kh["ret"] = kh["won"] / kh["p_prev"] - 1
    k = kh.groupby(pd.cut(kh["p_prev"], bins), observed=True).agg(n=("won", "size"), price=("p_prev", "mean"), win=("won", "mean"), roi=("ret", "mean"))
    print("ch11 kalshi calibration\n", k, "n", len(kh), kh.close.min(), kh.close.max())
    fig, axs = plt.subplots(1, 2, figsize=(9, 4))
    ax = axs[0]
    ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1)
    ax.plot(g["price"], g["win"], "o-", color=BLUE, label="Pinnacle closing odds, football")
    ax.plot(k["price"], k["win"], "s-", color=ORANGE, label="Kalshi last trade a day out")
    ax.set_xlabel("Price, or implied chance")
    ax.set_ylabel("How often it won")
    ax.set_title("Prices against outcomes")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax = axs[1]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.errorbar(g["price"], g["roi"] * 100, yerr=2 * g["se"] * 100, fmt="o-", color=BLUE, capsize=2)
    ax.set_xlabel("Implied chance at Pinnacle close")
    ax.set_ylabel("Return per $1 bet, %")
    ax.set_title("Longshots lose more per dollar")
    axs[0].text(0, -0.2, "Sources: football-data.co.uk Pinnacle closing odds, 22 leagues; Kalshi settled binaries, Jul to Sep 2026, stale prints likely.", transform=axs[0].transAxes, fontsize=7, color=GREY)
    save(fig, "11-1-favorite-longshot.png")
    vig = []
    for book in ["B365", "PS"]:
        cols = [f"{book}{s}" for s in "HDA"]
        if not all(c in fb for c in cols):
            continue
        sub = fb[cols + ["season"]].dropna()
        sub = sub[(sub[cols] > 1).all(axis=1)]
        o = (1 / sub[cols]).sum(axis=1) - 1
        vig.append(pd.Series(o.groupby(sub["season"]).mean(), name=book))
        print("ch11 overround", book, o.mean(), o.median(), len(o))
    v = pd.concat(vig, axis=1).dropna()
    v = v.loc[sorted(v.index, key=lambda s: int(s[:2]) if int(s[:2]) > 50 else int(s[:2]) + 100)]
    print("ch11 vig by season\n", v)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    labels = [f"20{s[:2]}" if int(s[:2]) < 50 else f"19{s[:2]}" for s in v.index]
    ax.plot(labels, v["B365"] * 100, "o-", color=ORANGE, label="Bet365, a retail book")
    ax.plot(labels, v["PS"] * 100, "o-", color=BLUE, label="Pinnacle, a sharp book")
    ax.set_ylabel("Overround, % of a fair book")
    ax.set_title("The house cut built into football odds, by season")
    ax.legend(frameon=False)
    ax.tick_params(axis="x", rotation=60, labelsize=8)
    ax.text(0, -0.32, "Source: football-data.co.uk opening-week prices, home, draw and away; season starting year.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "11-2-overround.png")

if not which or "12" in which:
    rows = []
    for p in (LAB / "results" / "trials").glob("*.json"):
        d = json.loads(p.read_text())
        if not d.get("price_valid") or not d.get("is") or not d.get("oos"):
            continue
        rows.append({"id": d["id"], "fam": d["family"], "cz": d["id"].startswith("cz_"), "rep": d.get("reported"), "is": d["is"]["sharpe"], "oos": d["oos"]["sharpe"]})
    t = pd.DataFrame(rows).dropna()
    t = t[(t["is"].abs() < 5) & (t["oos"].abs() < 5)]
    print("ch12 trials plotted", len(t), "median is", t["is"].median(), "oos", t["oos"].median(), "share oos<is", (t.oos < t["is"]).mean())
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    lim = [-3, 3]
    ax.plot(lim, lim, color=GREY, ls="--", lw=1)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.axvline(0, color=GREY, lw=0.6)
    cz = t[t.cz]
    oth = t[~t.cz]
    ax.scatter(cz["is"], cz["oos"], s=10, color=GREY, alpha=0.6, label=f"212 published stock signals")
    ax.scatter(oth["is"], oth["oos"], s=18, color=BLUE, alpha=0.8, label=f"{len(oth)} other trials")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_xlabel("Sharpe before the split date, in sample")
    ax.set_ylabel("Sharpe after the split date, out of sample")
    ax.set_title("Most points fall below the line")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.text(0, -0.15, "Source: lab/results/trials, 317 trials, net of costs; points beyond plus or minus 3 left off.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "12-1-is-vs-oos.png")
    ge = 0.5772156649
    Ns = np.array([1, 2, 5, 10, 20, 50, 100, 200, 317, 500, 1000])
    em = np.where(Ns > 1, (1 - ge) * norm.ppf(1 - 1 / Ns) + ge * norm.ppf(1 - 1 / (Ns * np.e)), 0)
    sm = np.sqrt(0.166) * em
    print("ch12 expected max", dict(zip(Ns.tolist(), np.round(sm, 3).tolist())))
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.semilogx(Ns, sm, "o-", color=RED)
    ax.axhline(0.7, color=GREY, ls=":")
    ax.text(1.1, 0.73, "a good real strategy, Sharpe 0.7", color=GREY, fontsize=9)
    ax.annotate(f"317 trials: {sm[Ns == 317][0]:.2f}", (317, sm[Ns == 317][0]), xytext=(-110, 10), textcoords="offset points")
    ax.set_xlabel("Number of strategies tried, log scale")
    ax.set_ylabel("Best Sharpe expected by luck")
    ax.set_title("Try enough zero-edge strategies and one looks great")
    ax.text(0, -0.2, "Bailey and Lopez de Prado 2014 formula, spread of Sharpe across trials 0.166 as in the lab registry.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "12-2-luck-hurdle.png")
    labels = ["Survived", "Held, family\ntest only", "Held", "Stats held,\npublished series", "Weak", "Trailed buy\nand hold", "Lost money\nafter split", "Untradable\nprices"]
    vals = [0, 3, 1, 7, 9, 13, 18, 4]
    print("ch12 verdict chart: from RESULTS-100 lab-built 44 plus published 7 plus 4 indicative")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    cols = [GREEN, BLUE, BLUE, GREY, GREY, ORANGE, RED, GREY]
    ax.bar(labels, vals, color=cols)
    for i, v_ in enumerate(vals):
        ax.text(i, v_ + 0.3, str(v_), ha="center")
    ax.set_title("The 44 lab-built rules, plus the scored outsiders")
    ax.set_ylabel("Strategies")
    ax.tick_params(axis="x", labelsize=8)
    ax.text(0, -0.32, "Source: lab/RESULTS-100.md. Published series bar counts the 7 of 52 replayed series that held; 4 rows rest on untradable prices.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "12-3-verdicts.png")

if not which or "13" in which:
    px = data.crypto_daily("BTC")
    r = px.pct_change().fillna(0)
    rf = data.tbill_daily(px.index)
    out = {}
    for n in [10, 50, 200]:
        for c in [0, 0.0025, 0.01]:
            on = (px > px.rolling(n).mean()).shift(1).fillna(False)
            sw = on.astype(int).diff().abs().fillna(0)
            s = np.where(on, r, rf) - sw * c
            s = pd.Series(s, index=px.index).iloc[200:]
            eq = (1 + s).cumprod()
            yrs = len(s) / 365
            out[(n, c)] = (eq.iloc[-1] ** (1 / yrs) - 1, dd(eq).min(), sw.iloc[200:].sum() / yrs, (s - rf.iloc[200:]).mean() / (s - rf.iloc[200:]).std() * np.sqrt(365))
    for k_, v_ in out.items():
        print("ch13 sma", k_, "cagr %.3f dd %.3f switches/yr %.1f sharpe %.2f" % v_)
    bh = r.iloc[200:]
    eqb = (1 + bh).cumprod()
    print("ch13 btc bh cagr", eqb.iloc[-1] ** (365 / len(bh)) - 1, "dd", dd(eqb).min(), dd(eqb).idxmin(), "start", bh.index[0], "end", bh.index[-1])
    on = (px > px.rolling(50).mean()).shift(1).fillna(False)
    sw = on.astype(int).diff().abs().fillna(0)
    s = pd.Series(np.where(on, r, rf) - sw * 0.0025, index=px.index).iloc[200:]
    eqs = (1 + s).cumprod()
    fig, axs = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    axs[0].semilogy(eqb.index, eqb, color=GREY, label="Hold bitcoin")
    axs[0].semilogy(eqs.index, eqs, color=ORANGE, label="Hold only above the 50-day average, 25 bps a switch")
    axs[0].legend(frameon=False, loc="upper left", fontsize=9)
    axs[0].set_ylabel("Growth of $1, log")
    axs[0].set_title("Bitcoin trend rule: the drawdowns tell the story")
    axs[1].fill_between(eqb.index, dd(eqb) * 100, 0, color=GREY, alpha=0.5)
    axs[1].plot(eqs.index, dd(eqs) * 100, color=ORANGE, lw=1)
    axs[1].set_ylabel("Drawdown, %")
    axs[1].text(0, -0.35, "Source: Coinbase daily closes in lab/data/raw; cash earns T-bills. Before taxes.", transform=axs[1].transAxes, fontsize=8, color=GREY)
    save(fig, "13-1-btc-trend.png")
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    xs = np.arange(3)
    wdt = 0.25
    for i, c in enumerate([0, 0.0025, 0.01]):
        ax.bar(xs + (i - 1) * wdt, [out[(n, c)][0] * 100 for n in [10, 50, 200]], wdt, label=f"{c*1e4:.0f} bps a switch", color=[BLUE, ORANGE, RED][i])
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{n}-day average\n{out[(n,0)][2]:.0f} switches a year" for n in [10, 50, 200]])
    ax.set_ylabel("Growth a year, %")
    ax.set_title("Fast rules pay the most in costs")
    ax.legend(frameon=False, fontsize=8)
    ax.text(0, -0.28, "Source: Coinbase BTC daily, same rule with three lookbacks and three cost levels.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "13-2-cost-drag.png")

if not which or "14" in which:
    yrs = np.linspace(0.25, 10, 200)
    se = np.sqrt(365 / (yrs * 365))
    need = 1.19 + 1.645 * se
    print("ch14 need at 1,2,5,10 yrs", [round(1.19 + 1.645 * np.sqrt(1 / y), 2) for y in [1, 2, 5, 10]])
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(yrs, need, color=RED, label="Live Sharpe needed for the 0.95 bar")
    ax.axhspan(0.6, 0.8, color=BLUE, alpha=0.2, label="Backtest Sharpe of the paper sleeves")
    ax.axhline(1.19, color=GREY, ls=":", label="Best of 317 by luck, 1.19")
    ax.set_ylim(0, 5)
    ax.set_xlabel("Years of daily paper marks")
    ax.set_ylabel("Annual Sharpe")
    ax.set_title("Why no sleeve is expected to graduate")
    ax.legend(frameon=False, fontsize=8)
    ax.text(0, -0.2, "Arithmetic from 07-system/SYSTEM.md: 1.19 + 1.645 x sqrt(365 / days), normal returns assumed.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "14-1-promotion-bar.png")
    names = ["S&P yield gap", "50/200-day cross", "Above 200-day", "Currency carry"]
    strat = [0.79, 0.63, 0.56, 0.73]
    bench = [0.71, 0.52, 0.52, np.nan]
    mdd = [-82, -62, -34, -24]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    xs = np.arange(4)
    ax.bar(xs - 0.2, strat, 0.4, color=BLUE, label="Rule, out of sample")
    ax.bar(xs + 0.2, bench, 0.4, color=GREY, label="Buy and hold, same dates")
    for i in range(4):
        ax.text(i - 0.2, strat[i] + 0.02, f"max loss {mdd[i]}%", ha="center", fontsize=8)
    ax.set_xticks(xs)
    ax.set_xticklabels(names)
    ax.set_ylabel("Sharpe after the split date")
    ax.set_title("The four lab rules that held, and their worst falls")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.text(0, -0.17, "Source: lab/RESULTS-100.md. Max loss is the full-sample drawdown. Carry has no buy-and-hold benchmark.", transform=ax.transAxes, fontsize=8, color=GREY)
    save(fig, "14-2-held-sleeves.png")
