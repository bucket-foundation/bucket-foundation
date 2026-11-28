import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

RAW = Path(__file__).resolve().parents[2] / "lab" / "data" / "raw"
OUT = Path(__file__).resolve().parent

INK = "#1f2933"
MUTED = "#7b8794"
BLUE = "#2563eb"
ORANGE = "#d9480f"
GREEN = "#2f9e44"
GREY = "#cbd2d9"

plt.rcParams.update(
    {
        "figure.figsize": (9, 4.8),
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "font.size": 10.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.titlelocation": "left",
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.grid": True,
        "grid.color": "#eef2f6",
        "grid.linewidth": 0.8,
    }
)


def fred(series):
    df = pd.read_csv(RAW / "fred" / f"{series}.csv", parse_dates=["observation_date"])
    s = pd.to_numeric(df[series], errors="coerce")
    return pd.Series(s.values, index=df["observation_date"]).dropna()


def shiller():
    d = pd.read_excel(RAW / "shiller" / "ie_data.xls", sheet_name="Data", header=None, skiprows=8)
    d = d.iloc[:, [0, 1, 4, 7, 9, 12, 18]]
    d.columns = ["date", "p", "cpi", "real_p", "real_tr", "cape", "real_bond_ret"]
    d = d[pd.to_numeric(d["date"], errors="coerce").notna()].copy()
    for c in d.columns:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    year = d["date"].astype(float).apply(np.floor).astype(int)
    month = ((d["date"].astype(float) - year) * 100).round().astype(int)
    d.index = pd.to_datetime(dict(year=year, month=month, day=1))
    return d


def recession_shade(ax, start, end):
    rec = fred("USREC")
    rec = rec[(rec.index >= start) & (rec.index <= end)]
    on = None
    for t, v in rec.items():
        if v == 1 and on is None:
            on = t
        if v == 0 and on is not None:
            ax.axvspan(on, t, color=GREY, alpha=0.5, lw=0)
            on = None


def note(fig, text):
    fig.text(0.01, 0.01, text, fontsize=8, color=MUTED, ha="left", va="bottom")


def save(fig, name):
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)
    print(name)


def ch1():
    s = shiller()
    pp = s["cpi"].iloc[0] / s["cpi"]
    fig, ax = plt.subplots()
    ax.plot(pp.index, pp.values, color=BLUE, lw=2)
    ax.set_yscale("log")
    ax.set_yticks([1, 0.5, 0.2, 0.1, 0.05, 0.02])
    ax.set_yticklabels(["$1.00", "$0.50", "$0.20", "$0.10", "$0.05", "$0.02"])
    for x, label in [(1913, "Fed founded"), (1933, "Gold recall"), (1971, "Gold window shut")]:
        ax.axvline(pd.Timestamp(f"{x}-01-01"), color=MUTED, ls="--", lw=1)
        ax.text(pd.Timestamp(f"{x+1}-06-01"), 0.75, label, color=MUTED, fontsize=9)
    ax.set_title("What a dollar of 1871 buys, in that year's goods")
    ax.set_ylabel("purchasing power, log scale")
    note(fig, "Source: Shiller ie_data.xls, monthly CPI 1871 to 2024, finance/lab/data/raw/shiller")
    save(fig, "ch1-dollar-purchasing-power.png")

    m2 = fred("M2SL") / 1000
    fig, ax = plt.subplots()
    ax.plot(m2.index, m2.values, color=GREEN, lw=2)
    ax.set_title("US M2 money supply, trillions of dollars")
    ax.set_ylabel("$ trillions")
    recession_shade(ax, m2.index[0], m2.index[-1])
    note(fig, "Source: FRED M2SL, seasonally adjusted, 1959 to 2026; grey bands are NBER recessions (FRED USREC)")
    save(fig, "ch1-m2-money-supply.png")


def ch2():
    cpi = fred("CPIAUCNS")
    yoy = (cpi / cpi.shift(12) - 1) * 100
    fig, ax = plt.subplots()
    ax.fill_between(yoy.index, 0, yoy.values, where=yoy.values >= 0, color=ORANGE, alpha=0.75, lw=0)
    ax.fill_between(yoy.index, 0, yoy.values, where=yoy.values < 0, color=BLUE, alpha=0.75, lw=0)
    for x, label in [(1933, "1933 gold recall"), (1971, "1971 gold window shut")]:
        ax.axvline(pd.Timestamp(f"{x}-01-01"), color=INK, ls="--", lw=1)
        ax.text(pd.Timestamp(f"{x+1}-06-01"), 19, label, fontsize=9, color=INK)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_title("US consumer price inflation, percent change from a year earlier")
    ax.set_ylabel("%")
    note(fig, "Source: FRED CPIAUCNS, 1913 to 2026; orange = prices rising, blue = prices falling")
    save(fig, "ch2-inflation-1914-2026.png")

    s = shiller()["cpi"]
    fig, ax = plt.subplots()
    pre = s[s.index < "1971-08-01"]
    post = s[s.index >= "1971-08-01"]
    ax.plot(pre.index, pre.values, color=BLUE, lw=2, label="gold-linked dollar, 1871 to Aug 1971")
    ax.plot(post.index, post.values, color=ORANGE, lw=2, label="fiat dollar, Aug 1971 onward")
    ax.set_yscale("log")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("US price level, log scale")
    ax.set_ylabel("CPI index, log scale")
    note(fig, "Source: Shiller ie_data.xls CPI, 1871 to 2024")
    save(fig, "ch2-price-level-gold-vs-fiat.png")


def ch3():
    s = shiller()["real_p"].dropna()
    dd = (s / s.cummax() - 1) * 100
    fig, ax = plt.subplots()
    ax.fill_between(dd.index, dd.values, 0, color=ORANGE, alpha=0.8, lw=0)
    for x, y, label in [
        ("1907-11-01", -46, "1907"),
        ("1932-06-01", -86, "1929 to 1932"),
        ("1974-09-01", -60, "1973 to 1974"),
        ("2002-09-01", -54, "2000 to 2002"),
        ("2009-03-01", -60, "2008"),
    ]:
        ax.annotate(label, (pd.Timestamp(x), y), fontsize=9, color=INK, ha="center")
    ax.set_ylim(-92, 3)
    ax.set_title("US stocks: real fall from the previous high")
    ax.set_ylabel("% below prior peak, after inflation")
    note(fig, "Source: Shiller ie_data.xls real S&P composite price, monthly averages 1871 to 2024")
    save(fig, "ch3-real-stock-drawdowns.png")

    ff = fred("FEDFUNDS")
    fig, ax = plt.subplots()
    recession_shade(ax, ff.index[0], ff.index[-1])
    ax.plot(ff.index, ff.values, color=BLUE, lw=1.8)
    for x, y, label in [("2006-07-01", 6.6, "2006: 5.25%"), ("2023-03-01", 6.0, "2023: SVB")]:
        ax.annotate(label, (pd.Timestamp(x), y), fontsize=9, ha="center")
    ax.set_title("Fed funds rate and recessions")
    ax.set_ylabel("%")
    note(fig, "Source: FRED FEDFUNDS monthly 1954 to 2026; grey bands are NBER recessions (FRED USREC)")
    save(fig, "ch3-fed-funds-and-recessions.png")


def ch4():
    s = shiller()
    s = s[s.index >= "1871-01-01"]
    stock = s["real_tr"].dropna()
    stock = stock / stock.iloc[0]
    bond = (1 + s["real_bond_ret"].dropna()).cumprod()
    bond = bond / bond.iloc[0]
    fig, ax = plt.subplots()
    ax.plot(stock.index, stock.values, color=BLUE, lw=2, label="stocks, dividends reinvested")
    ax.plot(bond.index, bond.values, color=GREEN, lw=2, label="10-year Treasury bonds")
    ax.set_yscale("log")
    ax.set_title("$1 invested in 1871, after inflation")
    ax.set_ylabel("real dollars, log scale")
    ax.legend(frameon=False, loc="upper left")
    ax.text(stock.index[-1], stock.iloc[-1], f"  ${stock.iloc[-1]:,.0f}", color=BLUE, va="center", fontsize=9)
    ax.text(bond.index[-1], bond.iloc[-1], f"  ${bond.iloc[-1]:,.0f}", color=GREEN, va="center", fontsize=9)
    note(fig, "Source: Shiller ie_data.xls real total return price and real total bond returns, 1871 to 2024")
    save(fig, "ch4-growth-of-a-dollar.png")

    cape = s["cape"].dropna()
    fig, ax = plt.subplots()
    ax.plot(cape.index, cape.values, color=INK, lw=1.6)
    med = cape.median()
    ax.axhline(med, color=ORANGE, ls="--", lw=1.2)
    ax.text(cape.index[5], med + 1.2, f"median {med:.1f}", color=ORANGE, fontsize=9)
    ax.set_title("Shiller CAPE: price over ten years of average real earnings")
    ax.set_ylabel("ratio")
    note(fig, "Source: Shiller ie_data.xls CAPE, monthly 1881 to 2024")
    save(fig, "ch4-cape.png")

    j = pd.read_stata(RAW / "jst" / "latest" / "JSTdatasetR6.dta")
    j = j[(j["year"] >= 1870) & (j["year"] <= 2015)].sort_values(["country", "year"])
    j["infl"] = j.groupby("country")["cpi"].pct_change()
    real = {}
    for col, label in [("bill_rate", "Bills"), ("bond_tr", "Bonds"), ("eq_tr", "Stocks"), ("housing_tr", "Housing")]:
        r = (1 + j[col]) / (1 + j["infl"]) - 1
        real[label] = r.dropna().mean() * 100
    fig, ax = plt.subplots(figsize=(8, 4.2))
    names = list(real)
    vals = [real[n] for n in names]
    bars = ax.bar(names, vals, color=[MUTED, GREEN, BLUE, ORANGE], width=0.6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v:.1f}%", ha="center", fontsize=10)
    ax.set_title("Average yearly real return, rich countries, 1870 to 2015")
    ax.set_ylabel("% a year, after inflation")
    ax.grid(axis="x", visible=False)
    note(fig, "Source: Jorda-Schularick-Taylor Macrohistory database R6, pooled country-years, simple mean")
    save(fig, "ch4-jst-real-returns.png")


def ch5():
    ff = fred("FEDFUNDS")
    gs = fred("GS10")
    fig, ax = plt.subplots()
    recession_shade(ax, ff.index[0], ff.index[-1])
    ax.plot(gs.index, gs.values, color=GREEN, lw=1.8, label="10-year Treasury yield")
    ax.plot(ff.index, ff.values, color=BLUE, lw=1.4, label="fed funds rate")
    ax.annotate("Volcker, 1981", (pd.Timestamp("1981-06-01"), 19.3), fontsize=9, ha="center")
    ax.legend(frameon=False)
    ax.set_title("The Fed's short rate and the 10-year bond yield")
    ax.set_ylabel("%")
    note(fig, "Source: FRED FEDFUNDS and GS10, monthly; grey bands are NBER recessions (FRED USREC)")
    save(fig, "ch5-fedfunds-vs-10y.png")

    sp = fred("T10Y3M")
    sp = sp.resample("ME").mean()
    fig, ax = plt.subplots()
    recession_shade(ax, sp.index[0], sp.index[-1])
    ax.fill_between(sp.index, 0, sp.values, where=sp.values >= 0, color=GREEN, alpha=0.7, lw=0)
    ax.fill_between(sp.index, 0, sp.values, where=sp.values < 0, color=ORANGE, alpha=0.9, lw=0)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_title("10-year minus 3-month Treasury yield")
    ax.set_ylabel("percentage points")
    note(fig, "Source: FRED T10Y3M monthly average 1982 to 2026; orange = inverted curve; grey = NBER recessions")
    save(fig, "ch5-yield-curve.png")


def ch6():
    hp = fred("CSUSHPINSA")
    cpi = fred("CPIAUCNS").reindex(hp.index)
    real = hp / cpi
    real = real / real.iloc[0] * 100
    nom = hp / hp.iloc[0] * 100
    fig, ax = plt.subplots()
    ax.plot(nom.index, nom.values, color=BLUE, lw=2, label="price, dollars of the day")
    ax.plot(real.index, real.values, color=ORANGE, lw=2, label="price after inflation")
    ax.axvline(pd.Timestamp("2006-07-01"), color=MUTED, ls="--", lw=1)
    ax.text(pd.Timestamp("2006-10-01"), 30, "Jul 2006 peak", color=MUTED, fontsize=9)
    ax.set_title("US home prices, Case-Shiller national index, Jan 1987 = 100")
    ax.legend(frameon=False, loc="upper left")
    note(fig, "Source: FRED CSUSHPINSA deflated by CPIAUCNS, monthly 1987 to 2026")
    save(fig, "ch6-home-prices.png")

    m = fred("MORTGAGE30US")
    fig, ax = plt.subplots()
    ax.plot(m.index, m.values, color=INK, lw=1.4)
    ax.set_title("30-year fixed mortgage rate, Freddie Mac survey")
    ax.set_ylabel("%")
    note(fig, "Source: FRED MORTGAGE30US weekly, 1971 to 2026")
    save(fig, "ch6-mortgage-rate.png")


def ch7():
    rows = json.load(open(RAW / "crypto" / "coinbase_BTC-USD.json"))
    btc = pd.Series({pd.to_datetime(r[0], unit="s"): r[4] for r in rows}).sort_index()
    fig, ax = plt.subplots()
    ax.plot(btc.index, btc.values, color=ORANGE, lw=1.4)
    ax.set_yscale("log")
    ax.set_title("Bitcoin price in dollars, log scale")
    ax.set_ylabel("$ per bitcoin")
    note(fig, "Source: Coinbase BTC-USD daily closes, finance/lab/data/raw/crypto")
    save(fig, "ch7-bitcoin-price.png")

    st = json.load(open(RAW / "defillama" / "stablecoincharts_all.json"))
    sup = pd.Series(
        {pd.to_datetime(int(r["date"]), unit="s"): r.get("totalCirculatingUSD", {}).get("peggedUSD", np.nan) for r in st}
    ).sort_index() / 1e9
    fig, ax = plt.subplots()
    ax.fill_between(sup.index, 0, sup.values, color=BLUE, alpha=0.75, lw=0)
    ax.set_title("Dollar stablecoins outstanding, billions")
    ax.set_ylabel("$ billions")
    note(fig, "Source: DefiLlama stablecoincharts, USD-pegged circulating supply, finance/lab/data/raw/defillama")
    save(fig, "ch7-stablecoin-supply.png")


if __name__ == "__main__":
    ch1()
    ch2()
    ch3()
    ch4()
    ch5()
    ch6()
    ch7()
