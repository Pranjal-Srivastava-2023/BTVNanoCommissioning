"""Does the JME forward-jet recipe change anything besides the MET? Shape check of the 20-file test runs (2026-12-06).

For every distribution of the kinematics deck (30 variables) x 7 regions x 2 channels: shape chi2 of data vs MC with the
MC scaled to the data total (so the overall normalisation change does not enter), using only bins with >= 10 expected
MC events; and the slope of data/MC for the pT variables. Runs: zbzc_run3_20f_v2base / _v2jmejer / _v2jmefull.
A change baseline -> full recipe is flagged if |delta chi2| > 2 sqrt(2 ndf). Also data/MC (shape only) in bins of npv
and of the number of jets.

Usage:  python shape_zbzc_jmefwd.py
Output: hists_zbzc_run3_20f_jmefwd/Summer22/shape_check.{json,txt}
"""
import glob
import json
import os

import numpy as np
from coffea.util import load

OUTD = os.environ.get("JMEFWD_OUT", "hists_zbzc_run3_20f_jmefwd/Summer22")
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
RUNS = {"base": "zbzc_run3_20f_v2base", "jer": "zbzc_run3_20f_v2jmejer", "full": "zbzc_run3_20f_v2jmefull"}
# JMEFWD_RUNS="base:<run>;full:<run>" (full Summer22 run: v2 vs v2 + JME recipe)
if os.environ.get("JMEFWD_RUNS"):
    RUNS = dict(x.split(":")[:2] for x in os.environ["JMEFWD_RUNS"].split(";"))
VARS = ["z_mass", "z_pt", "z_eta", "lep0_pt", "lep0_eta", "lep0_phi", "lep1_pt", "lep1_eta", "lep1_phi", "dR_ll",
        "dphi_ll", "n_jet", "jet_pt", "jet_eta", "jet_phi", "jet1_pt", "jet1_eta", "dR_jj", "dphi_jj", "m_jj", "dphi_zj",
        "dR_zj", "dR_lj_min", "pt_balance", "met_pt", "met_pt_nm1", "npv", "jet_RobustParTB", "jet_RobustParTCvL",
        "jet_RobustParTCvB"]
REGS = ["incl"] + [f"{k}tagRobustParT_{w}" for k in "bc" for w in "LMT"]
CHS = ["Zee", "Zmm"]
FIT = {"z_pt": (0, 400), "lep0_pt": (35, 300), "lep1_pt": (25, 200), "jet_pt": (30, 300), "jet1_pt": (30, 300)}
GROUPS = {"npv": [(0, 15), (15, 25), (25, 35), (35, 45), (45, 1000)], "n_jet": [(0, 1), (1, 2), (2, 3), (3, 4), (4, 100)]}
MMIN = 10.0

H = {}
for key, run in RUNS.items():
    lumi = json.load(open(f"hists_{run}/Summer22/lumi.json"))
    H[key] = {}
    for f in sorted(glob.glob(f"hists_{run}/Summer22/zbzc_run3/*.coffea")):
        for ds, o in load(f).items():
            data = ds.startswith(("Muon", "SingleMuon", "EGamma"))
            for v in VARS:
                for reg in REGS:
                    for ch in CHS:
                        if data and (ch == "Zmm") != ds.startswith(("Muon", "SingleMuon")):
                            continue
                        hh = o[v][{"channel": ch, "tag": reg, "flav": sum, "pflav": sum}]
                        d, m, mv, _ = H[key].get((v, reg, ch), (0, 0, 0, None))
                        if data:
                            d = d + hh.values()
                        else:
                            s = XS[ds] * lumi[ch] / o["sumw"]
                            m, mv = m + hh.values() * s, mv + hh.variances() * s * s
                        H[key][(v, reg, ch)] = (d, m, mv, hh.axes[0].edges)


def shape(d, m, mv, e, v):
    n = d.sum() / m.sum()
    mm, vv = m * n, mv * n * n
    ok = mm >= MMIN
    chi2 = float(((d - mm) ** 2 / np.where(ok, mm + vv, 1))[ok].sum())
    out = {"chi2": chi2, "ndf": int(ok.sum()) - 1, "norm": float(n)}
    if v in FIT:
        c = 0.5 * (e[1:] + e[:-1])
        lo, hi = FIT[v]
        with np.errstate(all="ignore"):
            rr, ee = d / mm, np.sqrt(mm + vv) / mm
        sel = (c > lo) & (c < hi) & np.isfinite(rr) & np.isfinite(ee) & (ee > 0) & (m > 0)
        if sel.sum() >= 3:
            p, cov = np.polyfit(c[sel], rr[sel], 1, w=1 / ee[sel], cov="unscaled")
            out["slope"] = [float(1e4 * p[0]), float(1e4 * np.sqrt(cov[0, 0]))]
    if v in GROUPS:
        out["groups"] = [float(d[(e[:-1] >= lo) & (e[:-1] < hi)].sum() / (n * m[(e[:-1] >= lo) & (e[:-1] < hi)].sum()))
                         for lo, hi in GROUPS[v]]
    return out


RES = {f"{v}|{reg}|{ch}": {k: shape(*H[k][(v, reg, ch)], v) for k in RUNS} for v in VARS for reg in REGS for ch in CHS}
flags = []
for key, r in RES.items():
    b, f = r["base"], r["full"]
    if b["ndf"] > 0 and abs(f["chi2"] - b["chi2"]) > 2 * np.sqrt(2 * b["ndf"]):
        flags.append([key, b["chi2"], b["ndf"], f["chi2"], f["ndf"], "worse" if f["chi2"] > b["chi2"] else "better"])
json.dump({"results": RES, "flags": flags, "groups": {k: v for k, v in GROUPS.items()}, "mmin": MMIN},
          open(f"{OUTD}/shape_check.json", "w"), indent=1)
with open(f"{OUTD}/shape_check.txt", "w") as t:
    t.write(f"shape chi2 (MC scaled to data, bins with >= {MMIN:g} MC events), baseline -> rule 1 -> full recipe\n")
    for key, r in RES.items():
        if key.split("|")[1] != "incl":
            continue
        line = f"{key:28s} " + " -> ".join(f"{r[k]['chi2']:7.1f}" for k in RUNS) + f" /{r['base']['ndf']}"
        if "slope" in r["base"]:
            line += "  slope " + " -> ".join(f"{r[k]['slope'][0]:+.1f}" for k in RUNS) + f" (±{r['base']['slope'][1]:.1f})"
        if "groups" in r["base"]:
            line += "  groups " + " | ".join(" ".join(f"{x:.3f}" for x in r[k]["groups"]) for k in RUNS)
        t.write(line + "\n")
    t.write(f"\nflagged (|delta chi2| > 2 sqrt(2 ndf)), baseline -> full: {len(flags)} of {len(RES)}\n")
    for fl in flags:
        t.write(f"{fl[0]:40s} {fl[1]:7.1f}/{fl[2]} -> {fl[3]:7.1f}/{fl[4]}  {fl[5]}\n")
print(open(f"{OUTD}/shape_check.txt").read().split("flagged")[1])
