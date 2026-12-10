"""Full Summer22 run v2 (zbzc_run3_full_v2) vs the first full run (zbzc_run3_full).

v2 = v1 + DY Z pT weights derived after all cuts (zpt_weights_run3_zjet.json), + RobustParT M and T,
+ SingleMuon 2022C in the Z->mumu data. Per channel and region: data, MC, data/MC (stat.), MC flavour
fractions, fraction of all selected events kept by the tag, and the slopes of data/MC vs pT(ll)
(0-400 GeV) and vs leading-jet pT (30-300 GeV) (same straight-line fit as the plot stat boxes:
weights 1 / expected error sqrt(MC + MC var) / MC); the b-tag / c-tag yield ratio per WP.

Output: hists_zbzc_run3_full_v2/Summer22/compare_v1/{compare_v1.txt, compare_v1.json, ratio_vs_pt.png}
Usage:  python compare_zbzc_full_v2.py
"""
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from coffea.util import load

RUNS = {"v1": os.environ.get("ZBZC_V1_DIR", "hists_zbzc_run3_full/Summer22"), "v2": os.environ.get("ZBZC_V2_DIR", "hists_zbzc_run3_full_v2/Summer22")}
OD = os.environ.get("ZBZC_CMP_OUT", f"{RUNS['v2']}/compare_v1")
os.makedirs(OD, exist_ok=True)
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
CH = {"Zee": "Z→ee", "Zmm": "Z→μμ"}
FIT = {"z_pt": (0, 400), "jet_pt": (30, 300)}
COMP = ("b", "c", "l", "bkg")


def kind(ds):
    if ds.startswith("DYto2L"):
        return "DY"
    if ds.startswith(("TTto", "WW", "WZ", "ZZ", "TBbar", "TbarB", "TWminus", "TbarWplus")):  # + single top (2026-12-10)
        return "bkg"
    return "data_Zmm" if ds.startswith(("Muon", "SingleMuon")) else "data_Zee"


def load_run(d):
    out = {}
    for f in sorted(glob.glob(f"{d}/zbzc_run3/zbzc_run3_*.coffea")):
        out.update(load(f))
    return out, json.load(open(f"{d}/lumi.json"))


def arrays(out, lumi, var, ch, reg):
    """{comp: (values, variances)} incl. flow folded into the edge bins, + edges."""
    res, edges = {k: [0, 0] for k in COMP + ("data",)}, None
    for ds, o in out.items():
        k = kind(ds)
        h = o[var][{"channel": ch, "tag": reg, "pflav": sum}]
        edges = h.axes[-1].edges
        if k.startswith("data") and k != f"data_{ch}":
            continue
        sc = 1.0 if k.startswith("data") else XS[ds] * lumi[ch] / o["sumw"]
        for f in (("b", "c", "l") if k == "DY" else ("data",) if k.startswith("data") else ("bkg",)):
            x = h[{"flav": f if k == "DY" else sum}]
            v, w2 = x.values(flow=True).copy(), x.variances(flow=True).copy()
            for a in (v, w2):
                a[1] += a[0]
                a[-2] += a[-1]
            res[f][0] = res[f][0] + v[1:-1] * sc
            res[f][1] = res[f][1] + w2[1:-1] * sc * sc
    return res, edges


def slope(var, a, edges):
    cen = 0.5 * (edges[1:] + edges[:-1])
    d = a["data"][0]
    m = sum(a[k][0] for k in COMP)
    mv = sum(a[k][1] for k in COMP)
    lo, hi = FIT[var]
    with np.errstate(divide="ignore", invalid="ignore"):
        rr = np.where(m > 0, d / m, np.nan)
        ee = np.sqrt(m + mv) / m
    sel = (cen > lo) & (cen < hi) & np.isfinite(rr) & np.isfinite(ee) & (ee > 0)
    p, cov = np.polyfit(cen[sel], rr[sel], 1, w=1 / ee[sel], cov="unscaled")
    return 1e4 * p[0], 1e4 * np.sqrt(cov[0, 0])


R = {n: load_run(d) for n, d in RUNS.items()}
L, J = [], {}
for n, d in RUNS.items():
    L.append(f"{n}: {d}, lumi Zee {R[n][1]['Zee']:.1f} /pb, Zmm {R[n][1]['Zmm']:.1f} /pb")
L.append("")
for ch in CH:
    regs = ["incl"] + [f"{k}tagRobustParT_{wp}" for wp in "LMT" for k in "bc"]
    L.append(f"== {ch}: all cuts; frac = fraction of the MC yield; kept = data in region / data without tag")
    L.append(f"{'region':20s}{'run':>4s}{'data':>9s}{'MC':>11s}{'data/MC':>17s}{'DY+b':>7s}{'DY+c':>7s}{'DY+l':>7s}"
             f"{'tt+VV':>7s}{'kept':>7s}{'slope pT(ll)':>16s}{'slope jet pT':>16s}")
    for reg in regs:
        for n in RUNS:
            out, lumi = R[n]
            if reg not in out[next(iter(out))]["jet_pt"].axes["tag"]:
                continue
            a, e = arrays(out, lumi, "jet_pt", ch, reg)
            az, ez = arrays(out, lumi, "z_pt", ch, reg)
            d, dv = a["data"][0].sum(), a["data"][1].sum()
            m, mv = sum(a[k][0].sum() for k in COMP), sum(a[k][1].sum() for k in COMP)
            r = d / m
            re = r * np.sqrt(dv / d ** 2 + mv / m ** 2)
            fr = {k: a[k][0].sum() / m for k in COMP}
            d0 = arrays(out, lumi, "jet_pt", ch, "incl")[0]["data"][0].sum()
            sz, sj = slope("z_pt", az, ez), slope("jet_pt", a, e)
            L.append(f"{reg:20s}{n:>4s}{d:9.0f}{m:11.1f}{r:10.4f}+-{re:.4f}" + "".join(f"{fr[k]:7.3f}" for k in COMP)
                     + f"{d / d0:7.3f}{sz[0]:+9.1f}+-{sz[1]:.1f}{sj[0]:+9.1f}+-{sj[1]:.1f}")
            J.setdefault(n, {}).setdefault(ch, {})[reg] = dict(data=d, mc=m, r=r, re=re, frac=fr, kept=d / d0,
                                                               slope_zpt=sz, slope_jetpt=sj)
    L.append("")
    L.append(f"-- {ch}: b-tag / c-tag yield ratio per WP (data, MC, data/MC)")
    for wp in "LMT":
        for n in RUNS:
            if f"btagRobustParT_{wp}" not in J[n][ch]:
                continue
            b, c = J[n][ch][f"btagRobustParT_{wp}"], J[n][ch][f"ctagRobustParT_{wp}"]
            rd, rm = b["data"] / c["data"], b["mc"] / c["mc"]
            ed = rd * np.sqrt(1 / b["data"] + 1 / c["data"])
            L.append(f"   {wp} {n}: data {rd:.4f}+-{ed:.4f}  MC {rm:.4f}  data/MC {rd / rm:.4f}")
            J[n][ch][f"bc_{wp}"] = dict(data=rd, data_e=ed, mc=rm)
    L.append("")
open(f"{OD}/compare_v1.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{OD}/compare_v1.json", "w"), indent=1, default=float)
print("\n".join(L))

# data/MC vs pT(ll) and vs jet pT, no tag requirement, v1 vs v2
fig, axes = plt.subplots(2, 2, figsize=(16, 10), sharey=True)
for i, (var, lab, xr) in enumerate((("z_pt", r"$p_T^{\ell\ell}$ [GeV]", (0, 400)),
                                    ("jet_pt", "leading-jet $p_T$ [GeV]", (30, 400)))):
    for j, ch in enumerate(CH):
        ax = axes[i, j]
        for n, col, mk in (("v1", "#9e9e9e", "s"), ("v2", "#1f5fa8", "o")):
            a, e = arrays(*R[n], var, ch, "incl")
            d = a["data"][0]
            m = sum(a[k][0] for k in COMP)
            cen = 0.5 * (e[1:] + e[:-1])
            with np.errstate(divide="ignore", invalid="ignore"):
                r = d / m
                er = r * np.sqrt(1 / d + sum(a[k][1] for k in COMP) / m ** 2)
            s = J[n][ch]["incl"]["slope_zpt" if var == "z_pt" else "slope_jetpt"]
            ax.errorbar(cen, r, er, fmt=mk, color=col, ms=5, capsize=2,
                        label=f"{'first full run' if n == 'v1' else 'v2 (new Z pT weights)'}: slope "
                              f"{s[0]:+.1f} ± {s[1]:.1f} %/100 GeV")
        ax.axhline(1, color="k", lw=0.8)
        ax.set_xlim(*xr)
        ax.set_ylim(0.8, 1.25)
        ax.set_xlabel(lab)
        ax.set_ylabel("data / MC (stat.)")
        ax.set_title(f"{CH[ch]}, all cuts, no tag requirement", fontsize=14)
        ax.legend(fontsize=11, loc="upper left")
fig.tight_layout()
fig.savefig(f"{OD}/ratio_vs_pt.png", dpi=110)
print("wrote", OD)

# old (before MET + jet cuts, 20 files) vs new (after all cuts, first full run) Z pT weights
W = {n: json.load(open(f"src/BTVNanoCommissioning/data/ZbZc/{f}"))["Summer22"]
     for n, f in (("old", "zpt_weights_run3.json"), ("new", "zpt_weights_run3_zjet.json"))}
fig, ax = plt.subplots(figsize=(10, 6))
for n, col, lab in (("old", "#9e9e9e", "old: Z→μμ, before MET and jet cuts (20 files), used in the first full run"),
                    ("new", "#1f5fa8", "new: Z→μμ, after all cuts (first full run), used in v2")):
    e = np.array(W[n]["edges"], float)
    e[-1] = min(e[-1], 500)
    w = np.array(W[n]["weights"])
    ax.stairs(w, e, color=col, lw=2.2, label=lab)
    if "errors" in W[n]:
        ax.errorbar(0.5 * (e[1:] + e[:-1]), w, np.array(W[n]["errors"]), fmt="none", color=col, capsize=2)
ax.axhline(1, color="k", lw=0.8)
ax.set_xlim(0, 500)
ax.set_xlabel(r"reconstructed $p_T^{\ell\ell}$ [GeV] (last bin: up to 1000 GeV)")
ax.set_ylabel("DY weight")
ax.legend(fontsize=10.5, loc="lower left")
ax.set_title("DY Z pT weights, Summer22", fontsize=13)
fig.tight_layout()
fig.savefig(f"{OD}/zpt_weights_old_new.png", dpi=120)
print("wrote", f"{OD}/zpt_weights_old_new.png")
