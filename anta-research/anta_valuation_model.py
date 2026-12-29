#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANTA Sports Products Limited (2020.HK)
Core-business relative valuation + Amer Sports / Puma SOTP
Valuation base date: 29 December 2026.  Presentation currency: HKD.

Input tags
  [F] financial fact  - company filing / exchange disclosure
  [C] market data     - exchange close or quoted market rate
  [E] estimate / modelling assumption - not a fact, must not be read as one

This script is a calculation aid. It contains no investment recommendation.
"""
import json, csv, pathlib, statistics as st

OUT = pathlib.Path(__file__).parent

# ============================================================================
# 1. FX - valuation date spot, 29 Dec 2026
# ============================================================================
FX = {
    "USD_HKD": 7.8376,   # [C] HKMA-adjacent spot, 29 Dec 2026
    "EUR_HKD": 8.3666,   # [C] 29 Dec 2026
    "CNY_HKD": 1.1720,   # [C] ECB-reference-consistent mid, late Dec 2026 (range 1.162-1.175)
}
FX["HKD_CNY"] = 1.0 / FX["CNY_HKD"]
FX["USD_CNY"] = FX["USD_HKD"] / FX["CNY_HKD"]
FX["EUR_CNY"] = FX["EUR_HKD"] / FX["CNY_HKD"]

rmb_hkd = lambda x: x * FX["CNY_HKD"]
hkd_rmb = lambda x: x * FX["HKD_CNY"]
usd_hkd = lambda x: x * FX["USD_HKD"]
eur_hkd = lambda x: x * FX["EUR_HKD"]

# ============================================================================
# 2. Market data - close 28 Dec 2026 (HK/US); Puma close 23 Dec 2026
# ============================================================================
MKT = {
    "ANTA":   {"px_hkd": 78.70, "sh_m": 2770.499587, "tick": "2020.HK",
               "rmb_counter": 67.15, "lo52": 66.85, "hi52": 88.80,
               "pe_ttm": 12.45, "pb": 2.66, "dps_hkd": 2.59, "ff_m": 1310.0},
    "LINING": {"px_hkd": 13.01, "sh_m": 2585.094154, "tick": "2331.HK",
               "lo52": 11.89, "hi52": 23.42, "pe_ttm": 9.59, "pb": 1.02, "dps_hkd": 0.68},
    "XTEP":   {"px_hkd": 3.69, "sh_m": 2733.053985, "tick": "1368.HK",
               "lo52": 3.275, "hi52": 6.05, "pe_ttm": 7.14, "pb": 0.80, "dps_hkd": 0.275},
    "DEG361": {"px_hkd": 4.41, "sh_m": 2167.682000, "tick": "1361.HK",
               "lo52": 3.95, "hi52": 7.25, "pe_ttm": 5.76, "pb": 0.70, "dps_hkd": 0.335},
    "AMER":   {"px_usd": 31.30, "sh_m": 581.822024, "tick": "NYSE:AS",
               "lo52": 26.10, "hi52": 42.76, "pe_ttm": 28.20, "pb": 2.46},
    "PUMA":   {"px_eur": 18.44, "sh_m": 147.208905, "tick": "ETR:PUM",
               "lo52": 18.03, "hi52": 30.31, "pe_ttm": None, "pb": 1.52},
}
for k, v in MKT.items():
    if "px_hkd" in v:
        v["mcap_hkd_bn"] = v["px_hkd"] * v["sh_m"] / 1000.0
    elif "px_usd" in v:
        v["mcap_usd_bn"] = v["px_usd"] * v["sh_m"] / 1000.0
        v["mcap_hkd_bn"] = usd_hkd(v["px_usd"]) * v["sh_m"] / 1000.0
    elif "px_eur" in v:
        v["mcap_eur_bn"] = v["px_eur"] * v["sh_m"] / 1000.0
        v["mcap_hkd_bn"] = eur_hkd(v["px_eur"]) * v["sh_m"] / 1000.0

SHARES = MKT["ANTA"]["sh_m"]          # m

# ============================================================================
# 3. ANTA reported financials (RMB million)  [F]
# ============================================================================
FIN = {
    "FY2025": dict(rev=80219, gp=49734, op=19091, assoc=1203, fin_inc=1151,
                   pbt=21446, tax=5784, net=15662, nci=2074, attr=13588, adj=12385,
                   ocf=20996, fcf=16106, da=6335, capex=2880,
                   net_cash=31720, nci_bs=6623, equity_attr=65782,
                   eps_basic=4.89, eps_dil=4.80,
                   seg_rev={"ANTA": 34754, "FILA": 28469, "OTHER": 16996},
                   seg_op={"ANTA": 7211, "FILA": 7418, "OTHER": 4736}),
    "1H2025": dict(rev=38544, gp=24425, op=10131, assoc=434, fin_inc=596,
                   net=8111, attr=7031, adj=6597, ocf=10931, fcf=7548,
                   net_cash=31500, eps_dil=2.48),
    "1H2026": dict(rev=43507, gp=27790, op=11760, assoc=708,
                   amer_placing_gain=1549, net=10919, attr=9487, adj=7230,
                   ocf=13081, fcf=11630, net_cash=39110, eps_dil=3.34,
                   seg_rev={"ANTA": 17771, "FILA": 15045, "OTHER": 10691}),
}
LTM = {k: FIN["FY2025"][k] + FIN["1H2026"][k] - FIN["1H2025"][k]
       for k in ["rev", "gp", "op", "assoc", "net", "attr", "adj", "fcf", "ocf"]}
LTM["da"] = 6800        # [E] FY25 6,335 + modest growth
LTM["capex"] = 2900     # [E]
EBITDA_LTM = LTM["op"] + LTM["da"]

# ============================================================================
# 4. Core earnings normalisation  (Approach A: strip associate income + one-offs)
# ============================================================================
CORE = {
    "LTM_2026H1": LTM["attr"] - LTM["assoc"] - FIN["1H2026"]["amer_placing_gain"],
    "FY2025":     FIN["FY2025"]["attr"] - FIN["FY2025"]["assoc"],
    "1H2026":     FIN["1H2026"]["adj"],
    "2H2025":     (FIN["FY2025"]["attr"] - FIN["FY2025"]["assoc"])
                  - FIN["1H2025"]["adj"],
}
# Forward core net income [E]
# FY26E: 1H26 core 7,230 + 2H26E ~5,770 (2H25 core 5,788, +0-2%)
# FY27E: Guosen 2027E attributable 16,209 less associate contribution ~2,000
CORE_FWD = {
    "FY2026E": {"bear": 11500, "base": 13000, "bull": 14500},
    "FY2027E": {"bear": 12600, "base": 14200, "bull": 15800},
}
ASSOC_FWD = {"FY2026E": 1900, "FY2027E": 2000}   # [E]

# ============================================================================
# 5. Stake valuations
# ============================================================================
OWN = {"AMER": 0.3763, "PUMA": 0.2906}           # [F]
PUMA_COST_EUR_M = 1505.5                          # [F] EUR m
AMER_MCAP_USD_M = MKT["AMER"]["mcap_usd_bn"] * 1000.0
PUMA_MCAP_EUR_M = MKT["PUMA"]["mcap_eur_bn"] * 1000.0

def amer_stake_rmb(mult=1.0):
    return AMER_MCAP_USD_M * OWN["AMER"] * mult * FX["USD_CNY"]

def puma_stake_rmb(mult=1.0):
    return PUMA_MCAP_EUR_M * OWN["PUMA"] * mult * FX["EUR_CNY"]

AMER_STAKE = amer_stake_rmb()
PUMA_STAKE = puma_stake_rmb()
PUMA_COST_RMB = PUMA_COST_EUR_M * 1000 * FX["EUR_CNY"] / 1000.0  # EUR m -> RMB m

# Net cash: company-stated 1H26 net cash less Puma consideration paid 7 Oct 2026 [E]
NETCASH_1H26 = FIN["1H2026"]["net_cash"]                       # 39,110 [F]
NETCASH_PF = NETCASH_1H26 - PUMA_COST_RMB                      # ~28.4bn [E]
NCI = 6600.0                                                  # FY25 NCI 6,623 [F]

# ============================================================================
# 6. Scenario framework
# ============================================================================
SCEN = {
    "bear": dict(ni=CORE_FWD["FY2026E"]["bear"], pe=9.0,
                 amer=0.80, puma=0.80, nc=24000.0, disc=0.20),
    "base": dict(ni=CORE_FWD["FY2026E"]["base"], pe=11.0,
                 amer=1.00, puma=1.00, nc=NETCASH_PF, disc=0.10),
    "bull": dict(ni=CORE_FWD["FY2026E"]["bull"], pe=13.5,
                 amer=1.20, puma=1.20, nc=32000.0, disc=0.05),
}

def sotp(s, disc=None):
    d = s["disc"] if disc is None else disc
    core = s["ni"] * s["pe"]
    am = amer_stake_rmb(s["amer"])
    pu = puma_stake_rmb(s["puma"])
    sub = core + am + pu + s["nc"] - NCI
    tot = sub * (1 - d)
    return dict(core_rmb=core, amer_rmb=am, puma_rmb=pu, netcash_rmb=s["nc"],
                nci_rmb=-NCI, subtotal_rmb=sub, disc=d, total_rmb=tot,
                total_hkd_bn=rmb_hkd(tot) / 1000.0,
                per_share=rmb_hkd(tot) / SHARES,
                core_pct=core / sub, amer_pct=am / sub, puma_pct=pu / sub,
                nc_pct=s["nc"] / sub)

SOTP = {k: sotp(v) for k, v in SCEN.items()}
SOTP_NODISC = {k: sotp(v, disc=0.0) for k, v in SCEN.items()}

# ============================================================================
# 7. Market-implied core valuation (reverse SOTP)
# ============================================================================
MCAP_RMB = hkd_rmb(MKT["ANTA"]["mcap_hkd_bn"] * 1000.0)
MI = dict(
    mcap_rmb=MCAP_RMB,
    amer_rmb=AMER_STAKE, puma_rmb=PUMA_STAKE,
    core_equity_rmb=MCAP_RMB - AMER_STAKE - PUMA_STAKE,
)
MI["core_pe_ltm"] = MI["core_equity_rmb"] / CORE["LTM_2026H1"]
MI["core_pe_26e"] = MI["core_equity_rmb"] / CORE_FWD["FY2026E"]["base"]
MI["core_pe_27e"] = MI["core_equity_rmb"] / CORE_FWD["FY2027E"]["base"]
MI["core_ev"] = MI["core_equity_rmb"] - NETCASH_PF + NCI
MI["core_ev_ebitda"] = MI["core_ev"] / EBITDA_LTM
MI["upside_base"] = SOTP["base"]["per_share"] / MKT["ANTA"]["px_hkd"] - 1
MI["upside_nodisc"] = SOTP_NODISC["base"]["per_share"] / MKT["ANTA"]["px_hkd"] - 1

# ============================================================================
# 8. Peer comparison
# ============================================================================
PEERS = {
    "ANTA":    dict(mcap_hkd_bn=MKT["ANTA"]["mcap_hkd_bn"], pe_f26=12.0, pe_f27=11.8,
                    ev_ebitda=11.4, pb=2.66, roe=0.216, dp=0.50, divyld=0.033),
    "LI NING": dict(mcap_hkd_bn=MKT["LINING"]["mcap_hkd_bn"], pe_f26=14.7, pe_f27=14.2,
                    ev_ebitda=2.4, pb=1.02, roe=0.080, dp=0.50, divyld=0.052),
    "XTEP":    dict(mcap_hkd_bn=MKT["XTEP"]["mcap_hkd_bn"], pe_f26=7.5, pe_f27=6.6,
                    ev_ebitda=3.0, pb=0.80, roe=0.145, dp=0.50, divyld=0.075),
    "361":     dict(mcap_hkd_bn=MKT["DEG361"]["mcap_hkd_bn"], pe_f26=6.1, pe_f27=5.6,
                    ev_ebitda=2.5, pb=0.70, roe=0.135, dp=0.45, divyld=0.075),
}
COMP = ["LI NING", "XTEP", "361"]
PSTAT = {m: {"mean": st.mean([PEERS[k][m] for k in COMP]),
             "median": st.median([PEERS[k][m] for k in COMP])}
         for m in ["pe_f26", "pe_f27", "ev_ebitda", "pb", "roe", "divyld"]}

# ============================================================================
# 9. DCF sanity check - core business only (RMB m)
# ============================================================================
def dcf(rev0=89496.0, growth=(0.07, 0.06, 0.05, 0.04, 0.04), op_margin=0.240,
        tax=0.25, da_pct=0.075, capex_pct=0.032, dnwc_pct=0.010,
        wacc=0.120, g=0.025, netcash=None):
    nc = NETCASH_PF if netcash is None else netcash
    rev, pv = rev0, 0.0
    last_f = None
    for i, gr in enumerate(growth, 1):
        rev *= (1 + gr)
        ebit = rev * op_margin
        f = ebit * (1 - tax) + rev * da_pct - rev * capex_pct - rev * dnwc_pct
        last_f = f
        pv += f / (1 + wacc) ** i
    tv = last_f * (1 + g) / (wacc - g)
    pv_tv = tv / (1 + wacc) ** len(growth)
    ev = pv + pv_tv
    eq = ev + nc - NCI
    return dict(ev=ev, equity=eq, ps=rmb_hkd(eq) / SHARES, tv_pct=pv_tv / ev,
                implied_core_pe=eq / CORE_FWD["FY2026E"]["base"])

DCF = dcf()
DCF_GRID = {f"WACC {w:.1%}": {f"g {gg:.1%}": round(dcf(wacc=w, g=gg)["ps"], 2)
                                for gg in (0.015, 0.020, 0.025, 0.030)}
            for w in (0.105, 0.115, 0.120, 0.125, 0.135)}

# ============================================================================
# 10. Sensitivity - SOTP per share (HKD): core NI x core P/E
# ============================================================================
def sens_ps(ni, pe, scen="base"):
    s = dict(SCEN[scen]); s["ni"] = ni; s["pe"] = pe
    return sotp(s)["per_share"]

SENS_ROWS = {}
for ni_lbl, ni in [("-10%", 11700), ("-5%", 12350), ("base 13.0bn", 13000),
                   ("+5%", 13650), ("+10%", 14300)]:
    SENS_ROWS[ni_lbl] = {f"{pe:.1f}x": round(sens_ps(ni, pe), 2)
                         for pe in [9.0, 10.0, 11.0, 12.0, 13.5]}

# ============================================================================
# 11. FX sensitivity (base SOTP per share)
# ============================================================================
FXS = {}
for du in (-0.02, 0.0, 0.02):
    row = {}
    for dc in (-0.02, 0.0, 0.02):
        u, c = FX["USD_HKD"] * (1 + du), FX["CNY_HKD"] * (1 + dc)
        e = FX["EUR_HKD"]
        hc = 1 / c
        core = SCEN["base"]["ni"] * SCEN["base"]["pe"]
        am = AMER_MCAP_USD_M * OWN["AMER"] * (u / c)
        pu = PUMA_MCAP_EUR_M * OWN["PUMA"] * (e / c)
        tot = (core + am + pu + NETCASH_PF - NCI) * (1 - SCEN["base"]["disc"])
        row[f"CNY/HKD {c:.4f}"] = round(tot * c / SHARES, 2)
    FXS[f"USD/HKD {u:.4f}"] = row

# ============================================================================
# Output
# ============================================================================
def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, float): return round(o, 4)
    return o

OUT_JSON = dict(
    fx=FX, shares_m=SHARES, market=MKT, fin=FIN, ltm=LTM, ebitda_ltm=EBITDA_LTM,
    core=CORE, core_fwd=CORE_FWD, assoc_fwd=ASSOC_FWD,
    own=OWN, amer_stake_rmb=AMER_STAKE, puma_stake_rmb=PUMA_STAKE,
    puma_cost_rmb=PUMA_COST_RMB, netcash_1h26=NETCASH_1H26, netcash_pf=NETCASH_PF,
    nci=NCI, scen=SCEN, sotp=SOTP, sotp_nodisc=SOTP_NODISC, market_implied=MI,
    peers=PEERS, peer_stats=PSTAT, dcf=DCF, dcf_grid=DCF_GRID,
    sens=SENS_ROWS, fx_sens=FXS,
    px=MKT["ANTA"]["px_hkd"],
)
(OUT / "anta_model_output.json").write_text(
    json.dumps(clean(OUT_JSON), indent=2, ensure_ascii=False), encoding="utf-8")

with open(OUT / "anta_model_output.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["section", "key", "value"])
    for sec, d in [("fx", FX), ("core", CORE), ("core_fwd", CORE_FWD),
                   ("peer_stats", PSTAT), ("market_implied", MI)]:
        for k, v in d.items():
            w.writerow([sec, k, json.dumps(v) if isinstance(v, dict) else v])
    for scen, d in SOTP.items():
        for k, v in d.items():
            w.writerow([f"SOTP_{scen}", k, v])

print(json.dumps(clean(OUT_JSON), indent=2, ensure_ascii=False))
