# Cummins Inc. (NYSE: CMI) — DCF & Comparable-Company Valuation

A fundamental valuation of Cummins Inc., built in Excel and reproduced in Python. It includes:
- a 10-year discounted cash flow (DCF) model with Base, Bull and Bear cases
- sensitivity tables
- a reverse DCF
- a comparison with US-listed engine, truck and power-equipment peers

**Valuation date:** 25 November 2026 · **Share price:** $414.83 (NYSE close, 24 Nov 2026)

![Valuation summary](valuation_summary.png)

## Results

| Method | Value / share | vs price |
|---|---|---|
| DCF — Base case | $453 | +9% |
| DCF — Bull case | $554 | +33% |
| DCF — Bear case | $320 | −23% |
| Peer median forward P/E × CMI forward EPS | $491 | +18% |

**Reverse DCF:** the current price implies only about **3.5% a year revenue growth in FY27–FY30**. Cummins grew 8.8% a year in FY21–FY25 and guides to ~10% in 2026.

**View: modest long.** The shares are down 44% from their high even though Q3 2026 delivered record EBITDA (18.9% of sales), so the market is pricing in a downturn the results don't yet show. The payoff is skewed upward: the bull case adds 33% and the bear case costs 23%. Cummins also trades 16% below peers on forward earnings, despite higher returns on capital than most of them.

## Files

| File | What it is |
|---|---|
| `Cummins_Inc_DCF_Model.xlsx` | Formula-driven model with Cover (summary and model checks), Inputs, Historicals, DCF (3 scenarios), Sensitivity, Reverse DCF, Comps and Sources sheets |
| `Cummins_Inc_Valuation_Note.pdf` | 2-page research note with the view, segment detail, assumptions, risks and limitations |
| `dcf.py` | Python version of the model. It reproduces the Excel outputs, solves the reverse DCF by bisection and draws the chart |
| `valuation_summary.png` | Value per share by method vs the market price |

## Method

- **Free cash flow to firm** = NOPAT + D&A − capex − increase in working capital, forecast for FY26–FY35. FY26 follows company guidance (~10% growth, ~18.2% EBITDA margin).
- **Working capital** is tied to history: the FY21–FY25 average of receivables + inventory − payables is 22.4% of revenue.
- **Discounting** runs from the valuation date with the mid-year convention. Only the last few weeks of FY26 are counted.
- **WACC 9.85%:**
  - cost of equity 10.6% by CAPM (US 10Y Treasury 5.05%, beta 1.23, equity risk premium 4.5%)
  - debt at 5.6% pre-tax, 12% weight
- **Terminal value** uses the value-driver formula NOPAT × (1 + g) × (1 − g / RONIC) ÷ (WACC − g), with g = 3% and a 15% return on new capital.
- **Equity value** = enterprise value − net debt − noncontrolling interests.
- **Comps:** Caterpillar, PACCAR, Allison Transmission and Generac. Forward P/E is the headline multiple, because PACCAR's finance arm distorts EV/EBITDA.
- **Model checks** on the Cover sheet confirm that:
  - the sensitivity tables reproduce the DCF value
  - the reverse DCF matches the share price
  - terminal growth stays below both WACC and RONIC

## Run the Python model

```bash
python dcf.py            # print results
python dcf.py --chart    # also save valuation_summary.png (needs matplotlib)
```

## Colour code in the spreadsheet

Blue = input you can change · Black = formula · Green = link to another sheet · Yellow = key assumption

## Data sources

- Cummins Q3 2026 8-K and FY2025 results release (SEC / Business Wire)
- StockAnalysis.com: historical financials and peer statistics
- Yahoo Finance: price
- Dow Jones and Trading Economics: Treasury yields

Links are in the `Sources` sheet.

*Student project for learning purposes; not investment advice.*
