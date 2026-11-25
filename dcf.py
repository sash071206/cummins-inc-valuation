"""
Cummins Inc. (NYSE: CMI) - DCF valuation in Python.

Mirrors the Excel model (Cummins_Inc_DCF_Model.xlsx) so every number can be reproduced
in code, solves the reverse DCF (what growth does the share price imply?) and draws the
valuation summary chart.

All amounts in USD millions unless stated. Fiscal year = calendar year.
Run:  python dcf.py            (prints results)
      python dcf.py --chart    (also saves valuation_summary.png; needs matplotlib)
"""
import sys
from datetime import date

# ---------------------------------------------------------------- market data
VALUATION_DATE = date(2026, 11, 25)
PRICE = 414.83              # USD, NYSE close 24-Nov-2026
SHARES = 137.08             # million shares outstanding
CASH = 4185.0               # cash + marketable securities, 30-Sep-2026 (Q3 2026 8-K)
DEBT = 7519.0               # loans payable + commercial paper + current & long-term debt, 30-Sep-2026
NCI = 1015.0                # noncontrolling interests (book), 30-Sep-2026

# ---------------------------------------------------------------- cost of capital
RF, BETA, ERP = 0.0505, 1.23, 0.045    # US 10Y Treasury, 5Y beta, equity risk premium
KD, TAX = 0.056, 0.23                  # pre-tax cost of debt, tax rate (2026 guidance ~23%)
MID_YEAR = 1                           # 1 = cash flows arrive mid-period, 0 = end of period
RONIC = 0.15                           # return on new invested capital after FY35

# ---------------------------------------------------------------- operating assumptions
# FY21-FY25 receivables, inventory, payables and revenue (StockAnalysis.com, from 10-Ks)
REC = [4091, 5285, 5664, 5302, 6187]
INV = [4355, 5603, 5677, 5742, 5822]
PAY = [3021, 4252, 4260, 3951, 3800]
REV_HIST = [24021, 28074, 34065, 34102, 33670]
TWC = [(r + i - p) / v for r, i, p, v in zip(REC, INV, PAY, REV_HIST)]   # trade working capital / revenue
NWC_PCT = sum(TWC) / len(TWC)               # working capital per USD of extra revenue
DA_PCT, CAPEX_PCT = 0.032, 0.036

FY25_REVENUE = 33670.0
TTM_EPS = 23.97
PEER_VALUE = 491.32        # peer median forward P/E x CMI forward EPS, from the Comps sheet of the Excel model
YEARS = [f"FY{y}E" for y in range(26, 36)]

SCENARIOS = {
    "Base": dict(growth=[.10, .06, .06, .05, .05, .045, .04, .04, .035, .035],
                 margin=[.182, .185, .1875, .19, .19, .19, .19, .19, .19, .19], tg=.03),
    "Bull": dict(growth=[.10, .09, .09, .08, .07, .06, .05, .045, .04, .035],
                 margin=[.182, .19, .195, .20, .20, .20, .20, .20, .20, .20], tg=.035),
    "Bear": dict(growth=[.10, -.08, .03, .06, .05, .04, .035, .03, .03, .03],
                 margin=[.182, .155, .165, .17, .17, .17, .17, .17, .17, .17], tg=.025),
}

mktcap = PRICE * SHARES
w_debt = DEBT / (DEBT + mktcap)
COE = RF + BETA * ERP
WACC = COE * (1 - w_debt) + KD * (1 - TAX) * w_debt
STUB = (date(2026, 12, 31) - VALUATION_DATE).days / 365


def discount_period(i):
    """Years from valuation date to the cash flow of forecast year i (0 = FY26 stub)."""
    end = STUB + i
    return end - MID_YEAR * (STUB / 2 if i == 0 else 0.5)


def value_per_share(growth, margin, tg, wacc=WACC, ronic=RONIC, detail=False):
    rev_prev, pv_sum = FY25_REVENUE, 0.0
    for i, (g, m) in enumerate(zip(growth, margin)):
        rev = rev_prev * (1 + g)
        da = rev * DA_PCT
        nopat = (rev * m - da) * (1 - TAX)
        fcff = nopat + da - rev * CAPEX_PCT - (rev - rev_prev) * NWC_PCT
        weight = STUB if i == 0 else 1.0
        df = (1 + wacc) ** -discount_period(i)
        pv_sum += fcff * weight * df
        rev_prev = rev
    tv = nopat * (1 + tg) * (1 - tg / ronic) / (wacc - tg)   # value-driver terminal value
    pv_tv = tv * df
    ev = pv_sum + pv_tv
    vps = (ev + CASH - DEBT - NCI) / SHARES
    return (vps, ev, pv_tv / ev) if detail else vps


def reverse_dcf_growth(target=PRICE):
    """Flat growth g in FY27-FY30, fading linearly to terminal growth over FY31-FY35, base-case
    margins and FY26 growth. Solve g so value per share = market price (bisection)."""
    base = SCENARIOS["Base"]

    def path(g):
        return [base["growth"][0]] + [g] * 4 + [g - (g - base["tg"]) * k / 6 for k in range(1, 6)]

    lo, hi = -0.30, 0.50
    for _ in range(100):
        mid = (lo + hi) / 2
        if value_per_share(path(mid), base["margin"], base["tg"]) < target:
            lo = mid
        else:
            hi = mid
    return mid


def reverse_dcf_margin(target=PRICE):
    """Alternative: base-case growth, flat EBITDA margin from FY27 onward. Solve the margin."""
    base = SCENARIOS["Base"]
    lo, hi = 0.05, 0.30
    for _ in range(100):
        mid = (lo + hi) / 2
        if value_per_share(base["growth"], [base["margin"][0]] + [mid] * 9, base["tg"]) < target:
            lo = mid
        else:
            hi = mid
    return mid


def results():
    out = {n: value_per_share(s["growth"], s["margin"], s["tg"], detail=True) for n, s in SCENARIOS.items()}
    return out, reverse_dcf_growth(), reverse_dcf_margin()


def chart(path="valuation_summary.png", peer_value=None):
    import matplotlib.pyplot as plt
    res, _, _ = results()
    labels = ["DCF Bear", "DCF Base", "DCF Bull"] + (["Peer median fwd P/E"] if peer_value else [])
    vals = [res["Bear"][0], res["Base"][0], res["Bull"][0]] + ([peer_value] if peer_value else [])
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=200)
    colors = ["#9DB3D9", "#1F3864", "#9DB3D9", "#B0B0B0"][:len(vals)]
    bars = ax.barh(labels, vals, color=colors, height=0.55)
    for b_, v in zip(bars, vals):
        near = abs(v - PRICE) < 0.08 * PRICE
        ax.text(v - 6 if near else v + 6, b_.get_y() + b_.get_height() / 2, f"${v:,.0f}", va="center",
                ha="right" if near else "left", color="white" if near else "black", fontsize=9)
    ax.axvline(PRICE, color="#C00000", lw=1.6, ls="--")
    ax.text(PRICE, -0.62, f"Price ${PRICE:,.0f}", color="#C00000", fontsize=9, ha="center", va="bottom",
            zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.set_xlim(0, max(vals + [PRICE]) * 1.14)
    ax.set_ylim(len(vals) - 0.5, -0.85)
    ax.set_xlabel("Value per share (USD)")
    ax.set_title("Cummins Inc.: value per share vs market price (24 Nov 2026 close)", fontsize=11, loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    return path


if __name__ == "__main__":
    print(f"Cost of equity {COE:.2%} | WACC {WACC:.2%} | FY26 stub {STUB:.3f} yrs | "
          f"NWC {NWC_PCT:.1%} of revenue increase | mid-year {'on' if MID_YEAR else 'off'}\n")
    res, g, m = results()
    for name, (vps, ev, tvs) in res.items():
        print(f"{name:5s}: ${vps:,.0f}/share ({vps / PRICE - 1:+.0%} vs ${PRICE:,.2f}) | "
              f"EV ${ev:,.0f}M | terminal value {tvs:.0%} of EV | implied P/E TTM {vps / TTM_EPS:.1f}x")
    print(f"\nReverse DCF: the price implies ~{g:.1%} a year revenue growth in FY27-FY30 "
          f"(base-case margins), or a flat ~{m:.1%} EBITDA margin from FY27 (base-case growth), at {WACC:.2%} WACC")
    if "--chart" in sys.argv:
        print("saved", chart(peer_value=PEER_VALUE))
