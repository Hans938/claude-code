#!/usr/bin/env python3
"""FIN3004 final revision note - content. Run to rebuild the PDF."""
from note_lib import *   # noqa: F401,F403
from reportlab.platypus import (Spacer, Table, TableStyle, KeepTogether, Paragraph,
                                PageBreak, CondPageBreak)
from reportlab.lib import colors

story = []
A = story.append

# ============================================================ masthead
A(P("FIN3004 Corporate Finance", "title"))
A(Spacer(1, 1))
A(P("Final Examination Revision Note &nbsp;\u00b7&nbsp; 2026\u201327 Semester 1", "sub"))
A(Spacer(1, 7))

meta_rows = [
    ["Coverage", "Part A: 11 structured questions, with the complete worked solution for every "
                 "sub-part &nbsp;\u00b7&nbsp; Part B: 23 multiple-choice questions, each with a short "
                 "explanation and the answer"],
    ["Sources", "FIN3004 revision exercise 2026\u201327 S1 (questions only); mid-term revision set of "
                "questions with answers (2022); lectures 1\u201311."],
    ["Part A layout", "Question \u2192 numbered steps with every figure shown \u2192 amber warning box "
                      "\u2192 bold answer line. Nothing is skipped."],
    ["Part B layout", "Question \u2192 options \u2192 the correct letter in bold, with a brief reason."],
    ["Verification", "Every figure was recomputed from the stated inputs and checked against the "
                     "lecture slides. Errors in the official solutions are flagged in \u00a74, never "
                     "silently corrected."],
]
t = Table([[Paragraph(a, st("mk", fontName=FONT_B, fontSize=7.9, leading=11, textColor=ACCENT)),
            Paragraph(b, st("mv", fontSize=7.9, leading=11))] for a, b in meta_rows],
          colWidths=[27*mm, FRAME_W - 27*mm - 2])
t.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
    ("LINEBELOW", (0, 0), (-1, -2), 0.35, RULE)]))
A(callout([t], colors.white, RULE, pad=7))
A(Spacer(1, 6))
A(callout([P(
    "<b>How to use this note.</b> Part A is written as a model answer: read the step block as the "
    "working you are expected to produce, then check your own attempt line by line. The bottom answer "
    "line is what you write as the final result. Part B is for speed \u2014 cover the answer line, "
    "then check the letter. The amber box records the trap in each question, which is usually a "
    "convention rather than the finance itself.", "body")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

# ============================================================ conventions
A(KeepTogether([
    band("1&nbsp;&nbsp;Convention register \u2014 settle these before you compute"),
    Spacer(1, 4),
    P("Most marks lost on this paper are lost on a convention, not on the finance. This register "
      "records what this course actually uses, taken from the lecture slides, so that the worked "
      "solutions below are internally consistent.", "small"),
    Spacer(1, 5),
    datatable(["Convention", "Rule used in this course"], [
        ["Discount rate for leasing",
         "After-tax cost of secured debt, R<sub>B</sub>(1 \u2212 T<sub>c</sub>). Lecture 7: "
         "7.57575% \u00d7 (1 \u2212 34%) = 5%."],
        ["Depreciation", "Straight-line to zero over the lease term; the shield D \u00d7 T<sub>c</sub> "
                         "arises at each year-end of the term."],
        ["Interest tax shield", "PV = T<sub>c</sub>B for perpetual debt, so V<sub>L</sub> = "
                                "V<sub>U</sub> + T<sub>c</sub>B."],
        ["Levered cost of equity",
         "R<sub>S</sub> = R<sub>0</sub> + (B/S<sub>L</sub>)(1 \u2212 T<sub>c</sub>)(R<sub>0</sub> \u2212 "
         "R<sub>B</sub>), with <b>market-value</b> weights and the <i>new</i> equity value."],
        ["WACC weights", "Market values. The debt term carries (1 \u2212 T<sub>c</sub>). Preferred "
                         "shares enter at R<sub>P</sub> = D<sub>P</sub>/P<sub>P</sub> with no tax "
                         "adjustment."],
        ["CAPM", "R<sub>E</sub> = R<sub>F</sub> + \u03b2(R<sub>M</sub> \u2212 R<sub>F</sub>). The "
                 "bracketed term is the <i>market risk premium</i>; R<sub>M</sub> = R<sub>F</sub> + MRP."],
        ["Homemade dividend", "Pay out, then sell enough shares at the <i>ex-dividend</i> price to "
                              "cover the shortfall."],
        ["Homemade leverage", "Borrow the same debt-equity ratio as the levered firm and hold "
                              "unlevered shares."],
        ["Rights issues", "Ex-rights P = (N \u00b7 P<sub>old</sub> + P<sub>sub</sub>)/(N + 1); one "
                          "right = P<sub>old</sub> \u2212 ex-rights P = (P<sub>old</sub> \u2212 "
                          "P<sub>sub</sub>)/(N + 1)."],
        ["Z-score (public manufacturer)",
         "3.3(EBIT/TA) + 1.2(NWC/TA) + 1.0(Sales/TA) + 0.6(MV equity/BV debt) + 1.4(RE/TA); "
         "cut-offs 1.81 and 2.99."],
        ["Callable bond", "Call price = par + premium. The call provision is the <i>bondholder's</i> "
                          "loss, so it is subtracted, probability-weighted, then discounted."],
        ["Refunding", "Perpetual coupon saving \u0394C/r versus call premium plus transaction cost; "
                      "apply (1 \u2212 T<sub>c</sub>) to both if a tax rate is given."],
        ["Convertibles &amp; warrants", "SBV = face/(1 + r)<super>n</super>; conversion value = "
                                        "ratio \u00d7 P; option value = price \u2212 SBV."],
    ], [45*mm, FRAME_W - 45*mm]),
]))
A(Spacer(1, 10))

# ============================================================ PART A
A(PageBreak())
A(band("2&nbsp;&nbsp;Part A \u2014 structured questions, with complete worked solutions"))
A(Spacer(1, 4))
A(P("Eleven questions. Every numerical step is shown: the formula, the substitution, and the "
    "intermediate figure, so the solution can be reproduced on a calculator without guessing. The "
    "exercise does not print mark values, so none are shown \u2014 check the weighting against your own "
    "paper.", "small"))
A(Spacer(1, 6))

# ---------------------------------------------------------------- Q1
A(CondPageBreak(150))
A(qcard(
    1, "Cost of capital",
    [P("Fit-Coin Co. is a 2023-vintage cryptocurrency investment company. Analysts argue that many "
       "similar platforms rest on shaky, unsustainable foundations and must adjust strategy after "
       "years of growth that could not last.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Debt-to-equity ratio 2:1, cost of equity 13%, cost of debt 9%, tax rate 34%. "
       "Find the WACC.", "qtext"),
     P("<b>(b)</b> Risk-free rate 2%, equity beta 1.1. Find (i) the market risk premium and (ii) the "
       "market return under CAPM.", "qtext")],
    steps=[
        ("Step 1 \u2014 Turn the debt-to-equity ratio into weights",
         ["B/S = 2/1  \u21d2  D/(D+E) = 2/(2+1) = 2/3  and  E/(D+E) = 1/3"],
         "The weights in WACC are based on market values; here the ratio is given, so convert it."),
        ("Step 2 \u2014 Convert the cost of debt to an after-tax rate",
         ["R_B(1 \u2212 T_c) = 0.09 \u00d7 (1 \u2212 0.34) = 0.09 \u00d7 0.66 = 0.0594 = 5.94%"],
         "Interest is tax-deductible, so only the after-tax cost of debt enters WACC. The cost of "
         "equity is <i>not</i> tax-adjusted."),
        ("Step 3 \u2014 Weight the components",
         ["WACC = (E/V) \u00d7 R_E + (D/V) \u00d7 R_D(1 \u2212 T_c)",
          "     = (1/3)(0.13) + (2/3)(0.0594)",
          "     = 0.043333 + 0.039600",
          "     = 0.082933 = 8.29%"]),
        ("Step 4 (b)(i) \u2014 Solve CAPM for the market risk premium",
         ["R_E = R_F + \u03b2 \u00d7 MRP",
          "0.13 = 0.02 + 1.1 \u00d7 MRP",
          "MRP = (0.13 \u2212 0.02)/1.1 = 0.11/1.1 = 0.10 = 10%"]),
        ("Step 5 (b)(ii) \u2014 Add back the risk-free rate",
         ["R_M = R_F + MRP = 2% + 10% = 12%"],
         "Check: R_F + \u03b2(MRP) = 2% + 1.1(10%) = 13% = R_E \u2713"),
    ],
    answer=["<b>(a)</b> WACC = 0.09(1 \u2212 0.34)(2/3) + 0.13(1/3) = <b>8.29%</b>",
            "<b>(b)</b> (i) MRP = (13% \u2212 2%)/1.1 = <b>10%</b> &nbsp;&nbsp; "
            "(ii) R<sub>M</sub> = 2% + 10% = <b>12%</b>"],
    note="The official solution prints \u201cmarket returns = market risk premium \u2212 risk free "
         "rate\u201d, a sign slip that gives 8%. CAPM adds the risk-free rate, so R<sub>M</sub> = 12%. "
         "Also note the convention in (a): the setter reads 2:1 as B/S = 2, hence D/V = 2/3. State "
         "which weight basis you used.",
))

# ---------------------------------------------------------------- Q2
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    2, "Homemade dividend policy",
    [P("Goblet Inc.: excess cash $10,000, other assets $55,000, equity $65,000, 5,000 shares, "
       "earnings $8,000, current price $19. No taxes or transaction costs. Goblet will pay out half "
       "of the excess cash as a dividend. Donald owns 100 shares but prefers a dividend of $2 per "
       "share. Under dividend irrelevance, what should he do? (Fractional shares allowed; 2 d.p.)",
       "qtext")],
    steps=[
        ("Step 1 \u2014 Find the dividend actually paid",
         ["Cash paid out = $10,000 \u00d7 0.5 = $5,000",
          "Dividend per share = $5,000 / 5,000 = $1.00"]),
        ("Step 2 \u2014 Establish what Donald wants",
         ["Target cash = 100 shares \u00d7 $2.00 = $200",
          "He will receive 100 \u00d7 $1.00 = $100 from the firm",
          "Shortfall to replace himself = $200 \u2212 $100 = $100"]),
        ("Step 3 \u2014 Find the ex-dividend price",
         ["P_ex = P \u2212 D = $19 \u2212 $1 = $18"],
         "This is the price at which he can sell after the dividend is declared \u2014 not $17, which "
         "would be the price after a $2 dividend."),
        ("Step 4 \u2014 Sell shares to fund the shortfall",
         ["Shares to sell = $100 / $18 = 5.56 shares",
          "Remaining holding = 100 \u2212 5.56 = 94.44 shares",
          "Value of remaining shares = 94.44 \u00d7 $18 = $1,700"]),
        ("Step 5 \u2014 Total wealth check",
         ["Total = $1,700 (shares) + $200 (cash) = $1,900",
          "Compare with doing nothing: 100 \u00d7 $19 = $1,900 \u2713"],
         "Under dividend irrelevance the policy cannot change his wealth; it only changes its form "
         "between cash and shares."),
    ],
    answer=["Dividend = $5,000/5,000 = <b>$1.00</b> \u2192 Donald receives $100 and needs $100 more. "
            "Ex-div price = $19 \u2212 $1 = <b>$18</b>; sell $100/$18 = <b>5.56 shares</b> \u2192 holds "
            "<b>94.44 shares</b> worth <b>$1,700</b>, plus $200 cash = <b>$1,900</b> \u2014 identical "
            "to a $2 dividend on 100 shares."],
    note="The official solution quotes $17 as the ex-dividend price. $17 is the price after a $2 "
         "dividend, but this firm pays $1, so the correct ex-dividend price is $18. The closing figure "
         "of $1,700 is right; the intermediate line is not, and in an exam the intermediate line is "
         "what earns the method marks.",
))

# ---------------------------------------------------------------- Q3
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    3, "Dividend vs repurchase vs +NPV investment",
    [P("GreenTech Electronics (GEL) is all-equity with 500,000 shares at $40. Assets: excess cash "
       "$5m, other assets $15m. Net income $1.5m a year. GEL's ESG rating fell on high energy use and "
       "a carbon tax looms. Options for the $5m: <b>A</b> special dividend of $10 per share; "
       "<b>B</b> repurchase at $40; <b>C</b> green technology saving $450,000 a year in perpetuity, "
       "discount rate 8%. No taxes, transaction or signalling effects.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> For A and B: post-payout price, EPS, P/E, and the value of a 1,000-share holding "
       "when no shares are sold. What does this imply about dividend versus repurchase? "
       "&nbsp;<b>(b)</b> For C: NPV, price after the announcement, value of 1,000 shares, then rank "
       "A, B and C. &nbsp;<b>(c)</b> Discuss the essential payout-policy considerations.", "qtext")],
    steps=[
        ("Step 1 \u2014 Starting position (needed for every part)",
         ["Equity value = $20,000,000; shares = 500,000; P_0 = $40",
          "EPS_0 = $1,500,000 / 500,000 = $3.00",
          "P/E_0 = $40 / $3.00 = 13.33"]),
        ("Step 2 \u2014 Plan A: special dividend of $10",
         ["Equity after payout = $20,000,000 \u2212 $5,000,000 = $15,000,000",
          "P_A = $15,000,000 / 500,000 = $30",
          "EPS_A = $1,500,000 / 500,000 = $3.00 (income unchanged)",
          "P/E_A = $30 / $3.00 = 10"]),
        ("Step 3 \u2014 Investor holding, Plan A (1,000 shares, none sold)",
         ["Share value = 1,000 \u00d7 $30 = $30,000",
          "Cash dividend = 1,000 \u00d7 $10 = $10,000",
          "Total = $40,000 \u2014 same as before the payout"]),
        ("Step 4 \u2014 Plan B: repurchase at $40",
         ["Shares bought back = $5,000,000 / $40 = 125,000",
          "Shares outstanding = 500,000 \u2212 125,000 = 375,000",
          "Equity after = $20,000,000 \u2212 $5,000,000 = $15,000,000",
          "P_B = $15,000,000 / 375,000 = $40 (unchanged)",
          "EPS_B = $1,500,000 / 375,000 = $4.00 (income spread over fewer shares)",
          "P/E_B = $40 / $4.00 = 10"]),
        ("Step 5 \u2014 Investor holding, Plan B",
         ["1,000 \u00d7 $40 = $40,000, no cash received"],
         "Compare Steps 3 and 5: the total is $40,000 either way, so the <i>form</i> of the payout "
         "does not affect shareholder wealth. What changes is the label \u2014 EPS rises under a "
         "buyback only because the denominator falls."),
        ("Step 6 \u2014 Plan C: value the green investment",
         ["PV of savings = C/r = $450,000 / 0.08 = $5,625,000",
          "NPV = PV \u2212 investment = $5,625,000 \u2212 $5,000,000 = $625,000"]),
        ("Step 7 \u2014 Plan C: new price and investor holding",
         ["New equity value = $20,000,000 + $625,000 = $20,625,000",
          "P_C = $20,625,000 / 500,000 = $41.25",
          "Holding = 1,000 \u00d7 $41.25 = $41,250"]),
        ("Step 8 \u2014 Ranking",
         ["Plan C $41,250 &gt; Plan A = Plan B $40,000",
          "Plan C adds $1,250 of value, because it captures a positive-NPV project."]),
        ("Step 9 (c) \u2014 Payout-policy considerations",
         ["1. Investment priority: fund positive-NPV projects first (residual model).",
          "2. Signalling: a buyback can signal undervaluation; a cut can signal weak prospects.",
          "3. Agency cost of free cash flow: excess cash invites wasteful spending; payout "
          "disciplines managers.",
          "4. Clientele effect: payout changes attract or deter income-seeking investors.",
          "5. Flexibility: dividends are sticky, buybacks are not; keep room for future needs."],
         "One line per heading is enough in an exam, but the heading must be there."),
    ],
    answer=["<b>(a) A:</b> P = <b>$30</b>; EPS <b>$3.00</b>; P/E <b>10</b>; holding = $30,000 + "
            "$10,000 = <b>$40,000</b>. <b>B:</b> 125,000 shares repurchased, 375,000 remain; P "
            "<b>$40</b>; EPS <b>$4.00</b>; P/E <b>10</b>; holding <b>$40,000</b> \u2014 the form of "
            "payout is irrelevant to wealth.",
            "<b>(b)</b> PV = $5,625,000; NPV = <b>$625,000</b>; P = <b>$41.25</b>; holding "
            "<b>$41,250</b> \u2014 prefer <b>Plan C</b>."],
    note="The finance is in the P/E. A repurchase lifts EPS from $3.00 to $4.00 while the price stays "
         "at $40, so the P/E falls to 10: a buyback raises EPS but creates no value on its own. If a "
         "question asks whether a buyback \u201ccreates value\u201d because EPS rises, the answer is "
         "no unless a positive-NPV project is being funded.",
))

# ---------------------------------------------------------------- Q4
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    4, "Capital structure without tax (MM I)",
    [P("Better Tomorrow (BT) is all-equity with 600,000 shares and pays out all earnings. Perpetual "
       "EBIT: downturn (probability 40%) $450,000; upturn (60%) $700,000. The required return on "
       "unlevered equity is 10%. Proposal: borrow $3,000,000 at 6% and repurchase shares at the "
       "current price. Perfect capital markets, no taxes, investors borrow and lend at 6%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Using expected EBIT and MM I, find firm value, share price and EPS before and after "
       "borrowing. &nbsp;<b>(b)</b> Alex Lee wants 1,000 shares of levered BT. If BT stays all-equity, "
       "show the homemade-leverage trades that replicate his annual earnings in each state, and state "
       "the implication for firm value.", "qtext")],
    steps=[
        ("Step 1 \u2014 Expected EBIT",
         ["E[EBIT] = 0.4 \u00d7 $450,000 + 0.6 \u00d7 $700,000",
          "        = $180,000 + $420,000 = $600,000"],
         "The official solution prints \u2153(400,000) + \u2154(700,000) = $600,000 instead. Both give "
         "$600,000, but the sets of inputs differ \u2014 use the table you were given."),
        ("Step 2 \u2014 Unlevered value and share price",
         ["V_U = E[EBIT] / R_0 = $600,000 / 0.10 = $6,000,000",
          "P_0 = $6,000,000 / 600,000 = $10"]),
        ("Step 3 \u2014 Levered value under MM I (no taxes)",
         ["V_L = V_U = $6,000,000",
          "Equity after borrowing = V_L \u2212 B = $6,000,000 \u2212 $3,000,000 = $3,000,000",
          "Shares repurchased = $3,000,000 / $10 = 300,000",
          "Shares outstanding = 600,000 \u2212 300,000 = 300,000",
          "P = $3,000,000 / 300,000 = $10 (unchanged)",
          "Interest = $3,000,000 \u00d7 6% = $180,000"]),
        ("Step 4 \u2014 EPS in each state, unlevered",
         ["Downturn: $450,000 / 600,000 = $0.75",
          "Upturn:   $700,000 / 600,000 = $1.1667"]),
        ("Step 5 \u2014 EPS in each state, levered",
         ["Downturn: ($450,000 \u2212 $180,000) / 300,000 = $270,000/300,000 = $0.90",
          "Upturn:   ($700,000 \u2212 $180,000) / 300,000 = $520,000/300,000 = $1.7333"],
         "Leverage magnifies the spread: $0.42 unlevered versus $0.83 levered. The average is "
         "unchanged, which is the point of MM I."),
        ("Step 6 (b) \u2014 Alex's target cash flows",
         ["He wants 1,000 levered shares: $900 in the downturn, $1,733 in the upturn",
          "Cost of that position = 1,000 \u00d7 $10 = $10,000"]),
        ("Step 7 (b) \u2014 Replicate it himself",
         ["Firm's debt-to-equity after the deal = $3,000,000/$3,000,000 = 1:1",
          "So Alex borrows $10,000 (matching his own equity of $10,000) at 6%",
          "Interest = $10,000 \u00d7 6% = $600",
          "He invests $10,000 + $10,000 = $20,000 in unlevered shares \u2192 2,000 shares"]),
        ("Step 8 (b) \u2014 Verify the payoff matches",
         ["Downturn: 2,000 \u00d7 $0.75 = $1,500; less $600 interest = $900 \u2713",
          "Upturn:   2,000 \u00d7 $1.1667 = $2,333.33; less $600 interest = $1,733.33 \u2713"],
         "Identical in both states, so investors can create leverage themselves at the same rate the "
         "firm faces. Nothing is gained by the firm borrowing on their behalf \u2192 capital structure "
         "does not affect firm value (MM I)."),
    ],
    answer=["<b>(a)</b> E[EBIT] = <b>$600,000</b>; V<sub>U</sub> = <b>$6,000,000</b>; P = <b>$10</b> "
            "before and after; V<sub>L</sub> = V<sub>U</sub>; equity $3,000,000 over 300,000 shares. "
            "EPS <b>$0.75 / $1.1667</b> unlevered, <b>$0.90 / $1.7333</b> levered.",
            "<b>(b)</b> Borrow $10,000 at 6%, buy <b>2,000</b> unlevered shares: $1,500 \u2212 $600 = "
            "<b>$900</b> and $2,333 \u2212 $600 = <b>$1,733</b> \u2014 identical to the levered "
            "position, so firm value is unaffected by leverage."],
    note="The official solution's expected-EBIT line uses \u2153 and \u2154 with a $400,000 downturn, "
         "which cannot be reconciled with the question's own 40/60 table with a $450,000 downturn. "
         "That coincidence hides a real inconsistency: if you were given different inputs, the whole "
         "chain of figures changes. Show E[EBIT] explicitly and say which table you used.",
))

# ---------------------------------------------------------------- Q5
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    5, "Capital structure with tax; Altman Z-score",
    [P("<b>(a)</b> BT's statements: total assets $6,500,000; working capital $350,000; retained "
       "earnings $1,000,000; total liabilities $4,200,000 (including a $3,000,000 loan); sales "
       "$1,300,000; EBIT $650,000; market value of equity $2,300,000. Compute the Altman Z-score for "
       "a public manufacturer and interpret it.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(b)</b> David Airline is unlevered with value $500. Tax rate 35%. It will take on $200 of "
       "debt; cost of debt 10%; unlevered cost of equity in the industry 20%. Find the new firm value "
       "and the levered cost of equity.", "qtext")],
    steps=[
        ("Step 1 (a) \u2014 Compute the five ratios",
         ["X1 = NWC/TA        = 350,000/6,500,000 = 0.0538",
          "X2 = RE/TA         = 1,000,000/6,500,000 = 0.1538",
          "X3 = EBIT/TA       = 650,000/6,500,000 = 0.1000",
          "X4 = MV equity/BV debt = 2,300,000/4,200,000 = 0.5476",
          "X5 = Sales/TA      = 1,300,000/6,500,000 = 0.2000"]),
        ("Step 2 (a) \u2014 Apply the public-manufacturer weights",
         ["Z = 3.3(0.1000) + 1.2(0.0538) + 1.0(0.2000) + 0.6(0.5476) + 1.4(0.1538)",
          "  = 0.3300 + 0.0646 + 0.2000 + 0.3286 + 0.2153",
          "  = 1.1386 \u2248 1.14"]),
        ("Step 3 (a) \u2014 Interpret against the cut-offs",
         ["Z &lt; 1.81 \u2192 high probability of bankruptcy",
          "1.81 \u2264 Z \u2264 2.99 \u2192 grey area",
          "Z &gt; 2.99 \u2192 low probability",
          "1.14 &lt; 1.81, so BT is in the distress zone"]),
        ("Step 4 (b) \u2014 Value the tax shield",
         ["PV of tax shield = T_c \u00d7 B = 0.35 \u00d7 $200 = $70",
          "V_L = V_U + T_cB = $500 + $70 = $570"]),
        ("Step 5 (b) \u2014 Equity value and the MM II weights",
         ["S_L = V_L \u2212 B = $570 \u2212 $200 = $370",
          "B/S_L = 200/370 = 0.5405"]),
        ("Step 6 (b) \u2014 Levered cost of equity",
         ["R_S = R_0 + (B/S_L)(1 \u2212 T_c)(R_0 \u2212 R_B)",
          "    = 0.20 + (200/370)(1 \u2212 0.35)(0.20 \u2212 0.10)",
          "    = 0.20 + 0.5405 \u00d7 0.65 \u00d7 0.10",
          "    = 0.20 + 0.03514",
          "    = 0.23514 = 23.51%"],
         "Check: R_S must exceed R_0 = 20%. It does, and the gap is the compensation for financial "
         "risk, partly offset by the tax shield."),
    ],
    answer=["<b>(a)</b> Z = 3.3(0.100) + 1.2(0.0538) + 1.0(0.200) + 0.6(0.5476) + 1.4(0.1538) = "
            "<b>1.14</b> \u2192 below 1.81: <b>high bankruptcy risk</b>.",
            "<b>(b)</b> V<sub>L</sub> = 500 + 0.35(200) = <b>$570</b>; S<sub>L</sub> = <b>$370</b>; "
            "R<sub>S</sub> = 0.20 + (200/370)(1 \u2212 0.35)(0.20 \u2212 0.10) = <b>23.51%</b>"],
    note="In the Z-score the equity/debt ratio deliberately mixes <i>market</i> equity with <i>book</i> "
         "total liabilities. In (b) the MM II weight is B/S<sub>L</sub> on the <i>new</i> equity value "
         "$370, not the pre-leverage $500 \u2014 using $500 gives 22.6% and is the standard error.",
))

# ---------------------------------------------------------------- Q6
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    6, "Callable bond and refunding",
    [P("Canton Industries will raise $2,000,000 by issuing perpetual callable bonds, face $1,000, "
       "annual coupon $68.52. The bonds are callable after one year and the call premium is two "
       "annual coupons. The current market rate is 7%: there is a 0.3 probability that next year's "
       "rate rises to 10% and a 0.7 probability that it falls to 6%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Value the call provision, assuming the bonds are called if rates fall. "
       "&nbsp;<b>(b)</b> One year later the rate is 6%. Should CIL refund by issuing a new perpetual "
       "bond if the transaction cost is $30,000? Ignore tax.", "qtext")],
    steps=[
        ("Step 1 (a) \u2014 Value the bond as if it were not callable",
         ["At the low rate of 6%: P = C/r = $68.52 / 0.06 = $1,142.00"],
         "A perpetuity is valued as C/r. The 6% state is the one that matters, because that is when "
         "the issuer wants to escape the coupon."),
        ("Step 2 (a) \u2014 Compute the call price",
         ["Call premium = 2 coupons = 2 \u00d7 $68.52 = $137.04",
          "Call price = par + premium = $1,000 + $137.04 = $1,137.04"]),
        ("Step 3 (a) \u2014 The bondholder's loss if called",
         ["Loss = $1,142.00 \u2212 $1,137.04 = $4.96"]),
        ("Step 4 (a) \u2014 Probability-weight and discount",
         ["Expected loss = 0.7 \u00d7 $4.96 = $3.472",
          "In the 10% state the bond is worth 68.52/0.10 = $685.20 &lt; call price,",
          "   so it is not called and the loss is zero.",
          "PV today = $3.472 / 1.07 = $3.24"]),
        ("Step 5 (b) \u2014 Number of bonds outstanding",
         ["$2,000,000 / $1,000 = 2,000 bonds"]),
        ("Step 6 (b) \u2014 Cost of refunding",
         ["Call premium = 2,000 \u00d7 $137.04 = $274,080",
          "Plus transaction cost = $30,000",
          "Total cost = $304,080"]),
        ("Step 7 (b) \u2014 Benefit: perpetual coupon saving",
         ["New coupon needed at 6% to raise $2,000,000 = 6% \u00d7 $2,000,000 = $120,000",
          "Old coupon = 6.852% \u00d7 $2,000,000 = $137,040",
          "Annual saving = $137,040 \u2212 $120,000 = $17,040",
          "PV of saving = $17,040 / 0.06 = $284,000"]),
        ("Step 8 (b) \u2014 Decide",
         ["NPV of refunding = benefit \u2212 cost = $284,000 \u2212 $304,080 = \u2212$20,080",
          "Negative \u2192 do not refund."],
         "Equivalent formulation: 2,000,000(6.852% \u2212 6%)/6% = $284,000."),
    ],
    answer=["<b>(a)</b> Non-callable value = $68.52/0.06 = $1,142.00; call price = $1,137.04; call "
            "provision = 0.7($4.96)/1.07 = <b>$3.24</b>",
            "<b>(b)</b> Cost = 2,000(2 \u00d7 $68.52) + $30,000 = <b>$304,080</b>; benefit = "
            "$2,000,000(6.852% \u2212 6%)/6% = <b>$284,000</b> \u2192 cost &gt; benefit, "
            "<b>do not refund</b>"],
    note="Two traps. First, the call is the <i>issuer's</i> option, so its value is a deduction from "
         "the bond price: keep the sign, the 0.7 probability weight, and the one-year discount at 1.07. "
         "Second, in (b) the premium is charged on all 2,000 bonds, not on the $2,000,000 in "
         "aggregate.",
))

# ---------------------------------------------------------------- Q7
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    7, "Leasing (NAL)",
    [P("A 4-year truck lease: four payments of $300,000, the first at the end of year 1. The truck "
       "costs $1,000,000 and is straight-line depreciated to a zero salvage value over 4 years; "
       "actual salvage value is negligible. The firm borrows at 10%; tax rate 35%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> NPV of the lease relative to purchase, operating lease. &nbsp;<b>(b)</b> Same, with "
       "payments at the beginning of each year. &nbsp;<b>(c)</b> What else belongs in the "
       "lease-versus-buy decision besides the purchase price, the lease payment and the depreciation "
       "tax shield?", "qtext")],
    steps=[
        ("Step 1 \u2014 The discount rate",
         ["r = R_B(1 \u2212 T_c) = 10% \u00d7 (1 \u2212 0.35) = 6.5%"],
         "A lease payment behaves like debt service on a secured loan, so it is discounted at the "
         "after-tax cost of secured debt, not at the WACC."),
        ("Step 2 \u2014 The two incremental cash flow streams",
         ["Benefit:  the $1,000,000 you did not have to spend (t = 0)",
          "Cost 1:  after-tax lease payments = 300,000 \u00d7 (1 \u2212 0.35) = $195,000 per year",
          "Cost 2:  lost depreciation tax shield = (1,000,000/4) \u00d7 0.35 = $87,500 per year"]),
        ("Step 3 \u2014 Annuity factor",
         ["PVIFA(6.5%, 4) = [1 \u2212 (1.065)^\u22124] / 0.065 = 3.4258"]),
        ("Step 4 (a) \u2014 Net advantage to leasing",
         ["Combined annual cost = 195,000 + 87,500 = $282,500",
          "PV of costs = 282,500 \u00d7 3.4258 = $967,788",
          "NAL = 1,000,000 \u2212 967,788 = +$32,212"],
         "Positive NAL means leasing is cheaper than buying \u2014 lease."),
        ("Step 5 (b) \u2014 Payments in advance",
         ["Only the lease stream moves; the tax shield stays an ordinary annuity",
          "PV of lease = 195,000 \u00d7 3.4258 \u00d7 1.065 = $711,453",
          "PV of lost shield = 87,500 \u00d7 3.4258 = $299,757",
          "NAL = 1,000,000 \u2212 (711,453 + 299,757) = \u2212$11,210"],
         "Paying earlier makes the lease dearer, so the sign flips \u2014 buy instead."),
        ("Step 6 (c) \u2014 Other issues",
         ["Maintenance and insurance transferred to the lessor",
          "Transaction and negotiation costs of buying and financing",
          "Residual-value risk and obsolescence borne by the lessor",
          "Flexibility: cancellation and renewal options",
          "Off-balance-sheet presentation under operating-lease accounting",
          "Differential tax positions of lessee and lessor (tax arbitrage)"]),
    ],
    answer=["r = 6.5%; PVIFA(6.5%, 4) = 3.4258. <b>(a)</b> NAL = $1,000,000 \u2212 ($282,500 \u00d7 "
            "3.4258) = <b>+$32,212</b> \u2192 lease.",
            "<b>(b)</b> NAL = $1,000,000 \u2212 [$195,000(1.065) + $87,500](3.4258) = "
            "<b>\u2212$11,210</b> \u2192 buy. <b>(c)</b> Maintenance and insurance; transaction "
            "costs; residual-value risk; obsolescence; cancellation terms; off-balance-sheet "
            "presentation; relative tax positions."],
    note="The classic trap: switching to an annuity due multiplies the <i>lease</i> term by "
         "(1 + 0.065) but leaves the depreciation tax shield an ordinary annuity, because the shield "
         "arises at year-end regardless of when you pay. Multiplying both by 1.065 gives the wrong "
         "answer and hides the fact that the recommendation has reversed.",
))

# ---------------------------------------------------------------- Q8
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    8, "Mergers and acquisitions",
    [P("Sligo has 2,300 shares at $20 and plans to acquire Thorton, which has 1,800 shares at $15. "
       "Both are all-equity. Combined cash flow rises by $800 a year in perpetuity; the discount rate "
       "is 10%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Value of Thorton to Sligo. &nbsp;<b>(b)</b> Cost of acquisition if Thorton accepts "
       "$18 cash per share. &nbsp;<b>(c)</b> NPV to Sligo. &nbsp;<b>(d)</b> Maximum cash offer per "
       "share that still leaves a positive NPV.", "qtext")],
    steps=[
        ("Step 1 \u2014 Stand-alone values",
         ["V_Sligo = 2,300 \u00d7 $20 = $46,000",
          "V_Thorton = 1,800 \u00d7 $15 = $27,000"]),
        ("Step 2 (a) \u2014 Value of the synergy",
         ["\u0394V = \u0394CF / r = $800 / 0.10 = $8,000"]),
        ("Step 3 (a) \u2014 Value of Thorton to Sligo",
         ["Value to Sligo = V_Thorton + \u0394V = $27,000 + $8,000 = $35,000"],
         "$35,000 is the ceiling: the most Sligo could pay and still break even."),
        ("Step 4 (b) \u2014 Cost of a cash offer at $18",
         ["Cost = 1,800 \u00d7 $18 = $32,400"]),
        ("Step 5 (c) \u2014 NPV to Sligo",
         ["NPV = (V_Thorton + \u0394V) \u2212 cost",
          "    = $35,000 \u2212 $32,400 = $2,600"],
         "Equivalently, the premium paid is (18 \u2212 15) \u00d7 1,800 = $5,400, so "
         "NPV = 8,000 \u2212 5,400 = $2,600."),
        ("Step 6 (d) \u2014 Maximum offer per share",
         ["Set NPV = 0: offer total = $35,000",
          "Per share = $35,000 / 1,800 = $19.44"],
         "Anything above $19.44 transfers all the synergy, and more, to Thorton's shareholders."),
    ],
    answer=["<b>(a)</b> \u0394V = $800/0.10 = $8,000; value = $27,000 + $8,000 = <b>$35,000</b> "
            "&nbsp;&nbsp; <b>(b)</b> Cost = 1,800 \u00d7 $18 = <b>$32,400</b> &nbsp;&nbsp; "
            "<b>(c)</b> NPV = $35,000 \u2212 $32,400 = <b>$2,600</b>",
            "<b>(d)</b> Maximum offer = $35,000/1,800 = <b>$19.44</b> per share"],
    note="Keep three numbers apart: $15 is Thorton's stand-alone price, $18 is the offer, and $19.44 is "
         "where Sligo's NPV is exactly zero. A value-creating offer must sit strictly between the "
         "stand-alone price and $19.44.",
))

# ---------------------------------------------------------------- Q9
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    9, "Rights offering",
    [P("Neighbour Sell Ltd. has 10,000 shares worth $16 each and raises funds through a rights issue "
       "of one new share for every four held, at $14.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Find the ex-rights value per share and the theoretical value of one right (one "
       "share, one right). &nbsp;<b>(b)</b> Discuss the advantages and drawbacks of a rights offering "
       "relative to a general cash offer.", "qtext")],
    steps=[
        ("Step 1 \u2014 Number of new shares issued",
         ["1 new share per 4 held \u21d2 10,000 / 4 = 2,500 new shares"]),
        ("Step 2 \u2014 Money raised",
         ["2,500 \u00d7 $14 = $35,000"]),
        ("Step 3 \u2014 New firm value and share count",
         ["Old value = 10,000 \u00d7 $16 = $160,000",
          "New value = $160,000 + $35,000 = $195,000",
          "New shares = 10,000 + 2,500 = 12,500"]),
        ("Step 4 \u2014 Ex-rights price",
         ["P_ex = $195,000 / 12,500 = $15.60",
          "Shortcut: (N \u00d7 P + P_sub)/(N + 1) = (4 \u00d7 16 + 14)/5 = 78/5 = $15.60"]),
        ("Step 5 \u2014 Value of one right",
         ["Right = P_cum \u2212 P_ex = $16.00 \u2212 $15.60 = $0.40",
          "Check: (P \u2212 P_sub)/(N + 1) = (16 \u2212 14)/5 = $0.40 \u2713"],
         "A holder of 4 shares ends with 5 shares worth $78, having paid $14, so the entitlement is "
         "worth $4 in total \u2014 one right per share, $0.40 each."),
        ("Step 6 (b) \u2014 Advantages",
         ["No dilution for shareholders who subscribe pro rata",
          "Lower flotation cost (no underwriting/marketing of a public offer)",
          "Faster, and useful when funding is urgent",
          "Less information asymmetry: existing holders are better informed",
          "May signal confidence if the subscription price is close to market"]),
        ("Step 7 (b) \u2014 Drawbacks",
         ["Uncertain take-up; may not raise the full amount unless underwritten",
          "Possible negative signal about other financing options",
          "Subscription discount dilutes EPS in the short term",
          "Administrative burden of managing entitlements",
          "Renounceable rights create trading and record-keeping complexity"]),
    ],
    answer=["<b>(a)</b> Ex-rights = (4 \u00d7 $16 + 1 \u00d7 $14)/5 = <b>$15.60</b>; one right = "
            "$16 \u2212 $15.60 = ($16 \u2212 $14)/(4 + 1) = <b>$0.40</b>",
            "<b>(b)</b> Advantages: no dilution for subscribers, lower flotation cost, faster, less "
            "information asymmetry. Drawbacks: uncertain take-up, possible negative signal, "
            "subscription discount, administrative burden."],
    note="Four old shares plus one new share makes five shares in total, so the denominator is "
         "(N + 1) = 5, not 4. Writing (P \u2212 P<sub>sub</sub>)/N gives $0.50, the most common error "
         "on this question.",
))

# ---------------------------------------------------------------- Q10
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    10, "Convertible bonds and warrants",
    [P("<b>(a)</b> A-Go-Go issued a zero-coupon convertible due in 10 years: face $1,000, conversion "
       "ratio 25 shares, current price $12, convertible trading at $400, appropriate discount rate "
       "10%. Find (i) the straight bond value, (ii) the conversion value, (iii) the option value.",
       "qtext"),
     Spacer(1, 2.5),
     P("<b>(b)</b> A firm has 100 shares and 40 warrants about to expire, all of which will be "
       "exercised. The market value of assets net of debt is $2,000 and there is no debt. Each "
       "warrant buys 2 shares at $15. Find the share price.", "qtext")],
    steps=[
        ("Step 1 (a)(i) \u2014 Straight bond value",
         ["No coupons, so SBV is a single discounted face value",
          "SBV = 1,000 / (1.10)^10 = 1,000 / 2.5937 = $385.54"],
         "This is the floor: the bond must be worth at least this much as a plain bond."),
        ("Step 2 (a)(ii) \u2014 Conversion value",
         ["Conversion value = ratio \u00d7 share price = 25 \u00d7 $12 = $300"],
         "At $300 this is below the SBV, so a rational holder would not convert now."),
        ("Step 3 (a)(iii) \u2014 Option value",
         ["Option value = market price \u2212 SBV = $400 \u2212 $385.54 = $14.46"],
         "Measured against the straight bond value, not the conversion value \u2014 the option premium "
         "is what investors pay above the bond floor."),
        ("Step 4 (b) \u2014 Proceeds from warrant exercise",
         ["40 warrants \u00d7 2 shares = 80 new shares",
          "Cash in = 80 \u00d7 $15 = $1,200"]),
        ("Step 5 (b) \u2014 Total value after exercise",
         ["Assets = $2,000 + $1,200 = $3,200",
          "Shares = 100 + 80 = 180"]),
        ("Step 6 (b) \u2014 New share price",
         ["P = $3,200 / 180 = $17.78"],
         "Check that a warrant holder gains: 2 \u00d7 $17.78 = $35.56 against $30 paid."),
    ],
    answer=["<b>(a)</b> (i) SBV = $1,000/(1.10)<super>10</super> = <b>$385.54</b>; (ii) conversion "
            "value = 25 \u00d7 $12 = <b>$300</b>; (iii) option value = $400 \u2212 $385.54 = "
            "<b>$14.46</b>",
            "<b>(b)</b> Proceeds = 40 \u00d7 2 \u00d7 $15 = $1,200; assets $3,200; shares 100 + 80 = "
            "180 \u2192 price = <b>$17.78</b>"],
    note="The option value is measured against the <i>straight bond</i> value, not the conversion value "
         "of $300; mixing those bases is the standard error. In (b) the exercise proceeds must enter "
         "the asset value before dividing by the enlarged share count \u2014 dividing $2,000 by 180 "
         "gives the wrong $11.11.",
))

# ---------------------------------------------------------------- Q11
A(Spacer(1, 5))
A(CondPageBreak(150))
A(qcard(
    11, "ESG and corporate finance",
    [P("<b>(a)</b> Which ESG considerations bear on a decision to invest in green technology? "
       "&nbsp;<b>(b)</b> How may ESG considerations affect a firm's capital-structure decisions? "
       "&nbsp;<b>(c)</b> Apply the ESG framework to a firm proposing a rights offering to fund AI "
       "systems: which factors arise, and how can the impacts be reduced? (Hints: energy use, "
       "workforce layoffs, unethical AI use and customer data.) &nbsp;<b>(d)</b> What are the "
       "possible impacts of ESG on an equity rights offering?", "qtext")],
    steps=[
        ("Step 1 (a) \u2014 Green technology: four angles",
         ["Payout: reinvestment replaces distribution, so the payout ratio falls.",
          "Cash flow: carbon-tax and transition risk change the future cash flow stream.",
          "Discount rate: a better ESG rating lowers perceived risk and the cost of capital.",
          "Verification: greenwashing risk means the benefit must be measurable and reported."],
         "Link each point to a corporate-finance variable \u2014 payout, cash flow, discount rate, or "
         "valuation. Description alone earns little."),
        ("Step 2 (b) \u2014 Capital structure: cost of debt",
         ["Strong ESG \u2192 green bonds and sustainability-linked loans at tighter spreads",
          "\u2192 cheaper debt, so debt becomes relatively more attractive and WACC falls."]),
        ("Step 3 (b) \u2014 Capital structure: covenants and risk",
         ["ESG-linked covenants (emissions targets) add compliance cost",
          "Missing a target raises the interest rate \u2192 discourages leverage",
          "High ESG-risk firms face lender restrictions \u2192 rely more on equity"]),
        ("Step 4 (c) \u2014 Apply E, S and G to the AI rights offering",
         ["E: data-centre energy use and e-waste \u2192 efficient hardware, renewables, recycling.",
          "S: assembly-line displacement \u2192 retraining and upskilling programmes.",
          "G: ethical AI and household data privacy \u2192 transparent governance, data-protection "
          "compliance."],
         "Structure the answer as factor \u2192 impact \u2192 mitigation, exactly as the question asks."),
        ("Step 5 (d) \u2014 ESG impact on the rights issue itself",
         ["Investor appetite shifts subscription rates positively or negatively.",
          "Use-of-proceeds clauses may ring-fence the money for ESG projects.",
          "Discount-price pressure if ESG risks deter participation.",
          "A forced raise after an ESG scandal is dilutive and signals distress."]),
    ],
    answer=["<b>(a)</b> Green investment lifts the rating but diverts funds from payout; carbon-tax "
            "risk changes cash flows; a better rating lowers the cost of capital; greenwashing risk "
            "requires verifiable reporting.",
            "<b>(b)</b> Cheap ESG-linked debt lowers WACC; ESG covenants raise compliance cost and "
            "penalise missed targets, discouraging leverage; high-ESG-risk firms lean on equity.",
            "<b>(c)</b> E: data-centre energy, e-waste \u2192 efficient hardware, renewables. S: "
            "displacement \u2192 retraining. G: ethical AI, data privacy \u2192 governance and "
            "compliance.",
            "<b>(d)</b> Subscription rates, use-of-proceeds clauses, discount pressure, dilutive "
            "scandal-driven raises."],
    note="Award structure: one sentence per factor, then the mitigation, then the financing "
         "consequence. The marks are for the <i>link</i> between the ESG factor and a corporate-finance "
         "variable \u2014 cash flow, discount rate, payout, leverage \u2014 not for ESG description in "
         "the abstract.",
))

# ============================================================ PART B
A(Spacer(1, 10))
A(PageBreak())
A(band("3&nbsp;&nbsp;Part B \u2014 multiple choice: quick explanation and answer"))
A(Spacer(1, 4))
A(P("Twenty-three items. Do them for speed: cover the answer line, choose, then check the letter and "
    "the one-line reason. Letters are cross-checked against the bold options in the answer version of "
    "the set, and every computation was re-derived independently.", "small"))
A(Spacer(1, 5))

MCQ = [
 (1, "Objective of the CFO",
  "Which of the following is what a CFO should be trying to do for the firm?",
  ["Maximise revenues", "Maximise the dividend payout ratio",
   "Maximise the current value per share of the existing stock"],
  "<b>C</b> \u2014 the goal is to maximise the current market value of existing shareholders' equity.",
  None),
 (2, "IRR decision rule",
  "An investment costs $12,000 with expected cash flows of $4,000 for 7 years. The required return "
  "is 15.23%. The IRR is ___ for the project, so we should ___ the project.",
  ["14%, accept", "27.12%, accept", "27.12%, reject"],
  "<b>B</b> \u2014 $4,000 \u00d7 PVIFA(r, 7) = $12,000 gives r \u2248 27.12%, above the 15.23% hurdle, "
  "so accept.",
  "The required return is the hurdle; the IRR is the project's own yield."),
 (3, "IRR versus required return",
  "Cash flows: \u2212$24,000; $8,000; $12,000; $9,000. The IRR is found at 9.89%. Should the project "
  "be accepted if the required rate of return is 8.95%?",
  ["Yes, because the IRR exceeds the required return by 2.1%",
   "Yes, because the IRR is positive",
   "Yes, because the IRR is larger than the required return"],
  "<b>C</b> \u2014 9.89% &gt; 8.95%, so accept; the gap is 0.94 percentage points, not 2.1%, which "
  "makes A numerically false.",
  "Discounting the given flows at 9.89% gives NPV \u2248 0, confirming the stated IRR. A positive NPV, "
  "not a positive IRR, is the decision criterion."),
 (4, "Incremental cash flow",
  "Which of the following is <i>not</i> an example of an incremental cash flow? I. A decrease in net "
  "working capital. II. A change in the value of goods sold. III. An increase in interest paid on "
  "bonds.",
  ["III only", "II and III", "I only"],
  "<b>A</b> \u2014 interest paid is a financing cash flow and is excluded, since it already sits "
  "inside the discount rate. I and II are incremental.", None),
 (5, "Meaning of WACC",
  "The weighted average cost of capital for a firm is:",
  ["Used to discount future expected cash flows when the firm has debt and equity in its capital "
   "structure",
   "The discount rate the firm should apply to all the projects it undertakes",
   "The return the firm must earn on its existing liabilities to maintain the value of its equity"],
  "<b>A</b> \u2014 WACC discounts the firm's overall (unlevered) cash flows. Option B fails because a "
  "single WACC only fits projects of comparable risk.", None),
 (6, "WACC with three components",
  "Donald &amp; Sons: 80,000 bonds at 110% of $1,000 face with a 6% yield to maturity; 4 million "
  "ordinary shares with beta 1.2 at $45; T-bill 1%; market risk premium 8%; 500,000 preferred shares "
  "paying $1.50 with a market price of $20. Corporate tax rate 17%. What is the WACC?",
  ["10.38%", "9.03%", "8.71%"],
  "<b>C</b> \u2014 market values: debt $88m, equity $180m, preferred $10m (total $278m). "
  "R<sub>E</sub> = 1% + 1.2(8%) = 10.6%; R<sub>P</sub> = $1.50/$20 = 7.5%; after-tax "
  "R<sub>D</sub> = 6%(0.83) = 4.98% \u2192 WACC = 8.71%.",
  "Two traps: the bonds are quoted at 110% of face, so each is worth $1,100 (debt weight $88m, not "
  "$80m); and preferred dividends are not tax-deductible, so that term takes no (1 \u2212 "
  "T<sub>c</sub>) factor."),
 (7, "Pre-tax cost of debt",
  "What is the pre-tax cost of debt for a corporation with an 8% after-tax cost of debt and a 17% "
  "tax rate?", ["15.38%", "9.64%", "6.64%"],
  "<b>B</b> \u2014 8%/(1 \u2212 0.17) = 9.64%; you gross up to undo the tax shield.", None),
 (8, "Dividend chronology",
  "The date on which the board of directors passes a resolution authorising payment of a dividend is "
  "the ___ date.", ["Payment date", "Declaration date", "Record date"],
  "<b>B</b> \u2014 the board's resolution is passed on the declaration date.", None),
 (9, "Low-payout argument",
  "Which one of the following is an argument in favour of a low dividend policy?",
  ["A majority of stockholders have other investment opportunities offering higher rewards at similar "
   "risk",
   "Corporate tax rates exceed personal tax rates",
   "Personal tax rates exceed corporate taxes"],
  "<b>C</b> \u2014 if personal taxes on dividends exceed the corporate tax, retention is "
  "tax-preferred.",
  "Option A is an argument for a <i>high</i> payout, since shareholders can reinvest better "
  "themselves."),
 (10, "Ex-dividend entitlement",
  "On Friday 1 October John bought 3,000 HPP shares; three days later he sold 400; on 7 October he "
  "sold 300 more. A month earlier HPP had announced a $0.35 cash dividend payable 14 December to "
  "holders of record on Friday 8 October. The ex-dividend date is one business day before the record "
  "date. How much will John receive on 14 December?",
  ["$805", "$910", "$1,050"],
  "<b>B</b> \u2014 2,600 \u00d7 $0.35 = $910. Record date Friday 8 Oct, so the ex-date is Thursday "
  "7 Oct. The 400 shares sold on 4 October were sold cum dividend, so the buyer takes that dividend; "
  "the 300 sold on 7 October, the ex-date, are sold ex dividend, so John keeps it.",
  "The rule from Lecture 3: whoever <i>buys</i> on or after the ex-date does not receive the "
  "dividend. So a sale before the ex-date gives the dividend away, and a sale on the ex-date keeps "
  "it. Option A ($805) comes from wrongly keeping the dividend on the 400 shares."),
 (11, "Stock dividend",
  "A firm has 10,000 shares outstanding at $550 and announces a 5% stock dividend. An investor holds "
  "200 shares. Does the value of the investor's shares change?",
  ["Yes, it increases by 5%", "Yes, it falls by 5%", "No"],
  "<b>C</b> \u2014 a stock dividend leaves proportional ownership and total value unchanged; the "
  "investor holds 210 shares at a proportionally lower price.", None),
 (12, "Levered equity value",
  "Teresa Music Studio is all-equity with 80,000 shares at $42 and a 12% cost of equity; tax rate "
  "34%. It will add $1 million of 8% debt issued at par. What is the levered value of the equity?",
  ["$2.4 million", "$2.7 million", "$3.3 million"],
  "<b>B</b> \u2014 V<sub>U</sub> = 80,000 \u00d7 $42 = $3.36m; V<sub>L</sub> = 3.36 + 0.34(1.00) = "
  "$3.70m; S<sub>L</sub> = 3.70 \u2212 1.00 = $2.70m.",
  "The shield is T<sub>c</sub>B on the $1m of new debt only. Never stop at V<sub>L</sub> \u2014 the "
  "question asks for the value of the <i>equity</i>, so subtract the debt."),
 (13, "M&amp;M Proposition II",
  "Which of the following about M&amp;M Proposition II are correct? i. It supports the argument that "
  "capital structure is irrelevant to firm value. ii. The cost of equity depends on the return on "
  "debt, the debt-equity ratio and the tax rate. iii. A firm's cost of equity is a positive linear "
  "function of its debt-equity ratio.",
  ["i and ii", "ii and iii", "i and iii"],
  "<b>B</b> \u2014 Proposition II describes a rising R<sub>S</sub>; statement i belongs to "
  "Proposition I.",
  "In the tax version R<sub>S</sub> = R<sub>0</sub> + (B/S)(1 \u2212 T<sub>c</sub>)(R<sub>0</sub> \u2212 "
  "R<sub>B</sub>), which is why the tax rate appears in ii."),
 (14, "Homemade leverage",
  "HSU Inc. is all-equity with 15,000 shares at $50. It will issue $250,000 of 8% debt and repurchase "
  "shares. EBIT is $20,000. Anson owns 500 shares and wants to use homemade leverage to offset the "
  "firm's leverage. Anson should:",
  ["Buy an additional 167 shares",
   "Sell 167 shares and invest the proceeds in HSU debt",
   "Sell 250 shares and invest the proceeds in HSU debt"],
  "<b>B</b> \u2014 sell 167 shares (about one third of the 500-share holding) and hold the proceeds in "
  "HSU debt, giving the same debt-to-equity ratio as the firm.",
  "One third of 500 is 166.7. Option C over-sells: 250 shares implies a 1:1 ratio, which the numbers "
  "do not support."),
 (15, "Unlevered firm value",
  "Nasuki Tea has debt with a market value of $2,200 at a 7.5% cost of debt. Expected EBIT is "
  "$3,800, the unlevered cost of capital is 14.5% and the tax rate 35%. Its unlevered firm value is:",
  ["$15,604.48", "$17,804.48", "$17,034.48"],
  "<b>C</b> \u2014 V<sub>U</sub> = EBIT(1 \u2212 T<sub>c</sub>)/R<sub>0</sub> = 3,800(0.65)/0.145 = "
  "$17,034.48.",
  "Option B is the <i>levered</i> value, 17,034.48 + 0.35(2,200) = $17,804.48. Always check whether "
  "the question asks for V<sub>U</sub> or V<sub>L</sub>."),
 (16, "Levered cost of equity",
  "On the same facts, Nasuki Tea's levered cost of equity is approximately:",
  ["0.15", "0.14", "0.18"],
  "<b>A</b> \u2014 R<sub>S</sub> = 0.145 + (2,200/15,604.48)(1 \u2212 0.35)(0.145 \u2212 0.075) = "
  "15.14%.",
  "The weight uses S<sub>L</sub> = V<sub>L</sub> \u2212 B = 17,804.48 \u2212 2,200 = $15,604.48 "
  "(option A of the previous question), so the two questions are linked by design."),
 (17, "Bankruptcy",
  "Bankruptcy:", ["Creates value for a firm",
                  "Causes a firm to lose value equal to the bankruptcy costs",
                  "Costs are limited to legal and administrative fees"],
  "<b>B</b> \u2014 direct and indirect distress costs destroy value.",
  "Option C understates the cost: indirect costs (lost customers, departing staff, supplier terms) "
  "usually dwarf the legal and administrative fees."),
 (18, "Debt versus equity claims",
  "Which of the following statements is true?",
  ["Interest on debt is an expense, while dividends are a return on capital",
   "Unpaid common dividends can result in liquidation of the firm",
   "One cost of issuing equity is the possibility of financial distress, while no financial distress "
   "is associated with debt"],
  "<b>A</b> \u2014 interest is a tax-deductible expense; dividends are paid from after-tax profit as "
  "a return on capital.", None),
 (19, "Why V<sub>L</sub> \u2260 V<sub>U</sub> with taxes",
  "In the real world with corporate taxation, MM Proposition I (V<sub>L</sub> = V<sub>U</sub>) does "
  "not hold because:",
  ["Levered firms pay less tax than identical unlevered firms",
   "Bondholders require higher rates of return than stockholders",
   "Dividends are no longer relevant with taxes"],
  "<b>A</b> \u2014 the interest tax shield is exactly why V<sub>L</sub> = V<sub>U</sub> + "
  "T<sub>c</sub>B.", None),
 (20, "Risky debt pricing",
  "AI Robotics will earn $120 in one year if it does well, and debtholders are promised $80. If it "
  "does poorly, earnings will be $20 and repayment to debtholders only $10 because of financial "
  "distress costs. The probability of doing well is 60%. If bondholders are fully aware of these "
  "costs, what will they pay for the debt? The interest rate on the bonds is 7%.",
  ["$35.51", "$38.00", "$48.59"],
  "<b>C</b> \u2014 E[payoff] = 0.6($80) + 0.4($10) = $52; price = $52/1.07 = $48.59.",
  "The poor state pays only $10 <i>because</i> of distress costs, so do not use the promised $80 in "
  "both states. Option B comes from ignoring the shortfall."),
 (21, "After-tax cost of refunding",
  "Kowloon TV Mall has an outstanding bond callable at $1,340; the total value of the bond issue is "
  "$100 million. The company will issue a new bond and use the proceeds to buy back the old one; the "
  "transaction cost is $1,310,000 and the tax rate is 30%. The total after-tax cost of refunding is "
  "approximately:",
  ["$24.7 million", "$42.5 million", "$185.5 million"],
  "<b>A</b> \u2014 premium = $1,340 \u2212 $1,000 = $340 on 100,000 bonds = $34m, plus $1.31m of "
  "transaction cost; after tax at 30%: ($34m + $1.31m)(0.70) = $24.72m.",
  "$1,340 is the call <i>price</i>; the premium is the excess over par. Apply (1 \u2212 T<sub>c</sub>) "
  "to the pooled cost, premium plus transaction cost."),
 (22, "Retiring debt early",
  "If a firm retires or extinguishes a debt issue before maturity, the total amount it pays is:",
  ["The call premium", "The call price", "The sinking fund"],
  "<b>B</b> \u2014 the issuer pays the call price, which is par plus the premium; the premium alone is "
  "only the excess.", None),
 (23, "Will the bond be called?",
  "Quick-Quick-Move has a perpetual callable bond with a 4% annual coupon, callable in one year at a "
  "call price of $1,110. There is a 35% chance the long-term rate will be 5.5% in one year and a 65% "
  "chance it will be 3.3%; the current rate is 4%.",
  ["The bond will be called as soon as the contract allows",
   "The bond will not be called even though the contract allows",
   "This cannot be determined"],
  "<b>A</b> \u2014 compare the perpetual value with the call price. At 3.3% the bond is worth "
  "$40/0.033 = $1,212 &gt; $1,110, so calling pays; at 5.5% it is worth $727 &lt; $1,110, so it is "
  "left alone. Since calling is optimal in the high-value state, the bond will be called.",
  "The issuer calls to refinance cheaply, so compare C/r with the call price, not with par. The 65% "
  "probability governs how likely the call is, not whether the issuer would exercise it."),
]

for qid, topic, stem_text, opts, ans, note in MCQ:
    A((qcard(qid, topic, [P(stem_text, "qtext")],
                         options=opts, answer=[ans], note=note, note_label="Trap")))
    A(Spacer(1, 5))

# ---- key grid
key_letters = ["C", "B", "C", "A", "A", "C", "B", "B", "C", "B", "C",
               "B", "B", "B", "C", "A", "B", "A", "A", "C", "A", "B", "A"]
A(Spacer(1, 4))
hdr = [f"<b>{i+1}</b>" for i in range(23)]
cells = [[Paragraph(c, st("kc", fontSize=8, leading=10, alignment=1)) for c in hdr],
         [Paragraph(f"<b>{l}</b>", st("kl", fontSize=9, leading=11, alignment=1,
                                      textColor=ACCENT)) for l in key_letters]]
kt = Table(cells, colWidths=[FRAME_W / 23] * 23)
kt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), ACCENT_L),
    ("BACKGROUND", (0, 1), (-1, 1), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.4, RULE),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1),
    ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6)]))
A(KeepTogether([
    P("Part B quick-check grid \u2014 cover the answer lines, work all 23, then mark from here.", "small"),
    Spacer(1, 3), kt]))
A(Spacer(1, 10))

# ============================================================ audit
A(KeepTogether([
    band("4&nbsp;&nbsp;Audit summary \u2014 where the official solutions need care"),
    Spacer(1, 4),
    P("Findings from recomputing every item against the lecture slides. They are recorded here, not "
      "silently corrected, so that you can decide what to write in the exam.", "small"),
    Spacer(1, 5),
    datatable(["Item", "What the official solution does", "Correct position", "Exam strategy"], [
        ["A1(a)", "Reads \u201cdebt-to-equity 2 to 1\u201d as B/S = 2, so D/V = 2/3. Read literally "
                  "it is inconsistent (B/E = 2 and B = 2/3 V cannot both hold).",
         "Setter's answer <b>8.29%</b>", "State which weight basis you used."],
        ["A1(b)", "Writes \u201cmarket returns = MRP \u2212 R<sub>F</sub>\u201d, which yields 8%.",
         "R<sub>M</sub> = R<sub>F</sub> + MRP = <b>12%</b>", "Use 12%."],
        ["A2", "Quotes $17 as the ex-div price, but the declared dividend is $1, so the ex-div price "
               "is $18.",
         "Closing value <b>$1,700</b> + $200", "The final value is right; the intermediate line is "
         "wrong."],
        ["A4", "Prints E[EBIT] = \u2153(400,000) + \u2154(700,000), which cannot be reconciled with "
               "the question as set (40/60, downturn EBIT $450,000).",
         "E[EBIT] = <b>$600,000</b> either way", "State the probability table you used."],
        ["A7(b)", "Correct, but the asymmetry matters: only the lease term becomes an annuity due.",
         "NAL = <b>\u2212$11,210</b>", "Never multiply the depreciation shield by (1 + 0.065)."],
        ["B10", "Key answer <b>B</b> ($910) is right; the trap is assuming a sale on the ex-date "
                "forfeits the dividend.",
         "2,600 \u00d7 $0.35 = <b>$910</b>", "Cum-dividend sales give the dividend away."],
        ["B14", "The answer 167 implies a one-third debt ratio, not 1:1.",
         "Key answer <b>B</b>", "Match the key, but show the ratio you used."],
        ["B15/B16", "The two are linked: $17,034.48 is V<sub>U</sub>, and $15,604.48 is "
                    "S<sub>L</sub> = V<sub>L</sub> \u2212 B.",
         "B15 = <b>C</b>, B16 = <b>A</b>", "Compute V<sub>L</sub> before R<sub>S</sub>."],
    ], [16*mm, 68*mm, 40*mm, FRAME_W - 124*mm]),
]))
A(Spacer(1, 8))

A(KeepTogether([callout([P(
    "<b>Three checks before you hand in.</b> (1) <i>State the convention</i> at the top of the "
    "answer: after-tax discount rate for leasing, market weights for WACC, ex-dividend price for "
    "homemade dividends. (2) <i>Reconcile the level</i>: is your figure on the same basis as the "
    "question asks \u2014 unlevered versus levered, per share versus total, before versus after? "
    "(3) <i>Check the sign</i>: a positive NAL means lease, a negative refunding NPV means do not "
    "refund, a Z-score below 1.81 means distress.", "body")], GREEN_L, GREEN, pad=7)]))

Doc("/home/user/claude-code/FIN3004_Final_Revision_Note.pdf").build(story)
print("built ok")
