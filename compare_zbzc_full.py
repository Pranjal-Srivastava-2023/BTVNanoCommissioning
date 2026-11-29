"""Full Summer22 run (zbzc_run3_full, all files) vs the 20-file run A (zbzc_run3_metxy, same setup:
muon pT > 26, Z pT weights, MET XY correction, JER in jets and MET), RobustParT Loose regions.

Per channel and region (incl, btagRobustParT_L, ctagRobustParT_L): data, MC, data/MC with statistical
error, DY + b / c / light and tt + VV fractions of the MC, and the b-tag / c-tag yield ratio in data and MC.
Yields = jet_pt summed with under/overflow (every selected event), MC scaled by xsec * lumi[channel] / sumw.

Output: hists_zbzc_run3_full/Summer22/compare_20files.txt, compare_20files.json,
        compare_20files.png (data/MC per region, both runs)
Usage:  python compare_zbzc_full.py
"""
import glob
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from coffea.util import load

RUNS = {"full": "hists_zbzc_run3_full/Summer22", "20 files (run A)": "hists_zbzc_run3_metxy/Summer22"}
OUTD = RUNS["full"]
REGIONS = ["incl", "btagRobustParT_L", "ctagRobustParT_L"]
RLAB = {"incl": "no tag", "btagRobustParT_L": "b-tag L", "ctagRobustParT_L": "c-tag L"}
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))


def kind(ds):
    if ds.startswith("DYto2L"):
        return "DY"
    if ds.startswith(("TTto", "WW", "WZ", "ZZ")):
        return "bkg"
    return "data_Zmm" if ds.startswith(("Muon", "SingleMuon")) else "data_Zee"


def yields(d):
    out = {}
    for f in sorted(glob.glob(f"{d}/zbzc_run3/zbzc_run3_*.coffea")):
        out.update(load(f))
    lumi = json.load(open(f"{d}/lumi.json"))
    res = {}
    for ch in ("Zee", "Zmm"):
        for reg in REGIONS:
            y = {k: np.zeros(2) for k in ("b", "c", "l", "bkg", "data")}
            for ds, o in out.items():
                k = kind(ds)
                h = o["jet_pt"][{"channel": ch, "tag": reg}]
                if k.startswith("data"):
                    if k == f"data_{ch}":
                        s = h[{"flav": sum, "pflav": sum}].sum(flow=True)
                        y["data"] += [s.value, s.variance]
                    continue
                sc = XS[ds] * lumi[ch] / o["sumw"]
                for f in ("b", "c", "l") if k == "DY" else (sum,):
                    s = h[{"flav": f, "pflav": sum}].sum(flow=True)
                    y[f if k == "DY" else "bkg"] += [s.value * sc, s.variance * sc * sc]
            res[(ch, reg)] = y
    return res, lumi


def ratio(a, ea2, b, eb2):
    r = a / b
    return r, r * np.sqrt(ea2 / a ** 2 + eb2 / b ** 2)


L, J = [], {}
Y = {}
for name, d in RUNS.items():
    Y[name], lumi = yields(d)
    L.append(f"{name}: {d}, lumi Zee {lumi['Zee']:.1f} /pb, Zmm {lumi['Zmm']:.1f} /pb")
L.append("")
hdr = f"{'':26s}{'data':>10s}{'MC':>12s}{'data/MC':>17s}{'DY+b':>8s}{'DY+c':>8s}{'DY+l':>8s}{'tt+VV':>8s}"
for ch in ("Zee", "Zmm"):
    for reg in REGIONS:
        L.append(f"== {ch} {RLAB[reg]} ({reg}); fractions of the MC yield")
        L.append(hdr)
        for name in RUNS:
            y = Y[name][(ch, reg)]
            mc = sum(y[k][0] for k in ("b", "c", "l", "bkg"))
            mce2 = sum(y[k][1] for k in ("b", "c", "l", "bkg"))
            r, e = ratio(y["data"][0], y["data"][1], mc, mce2)
            fr = [y[k][0] / mc for k in ("b", "c", "l", "bkg")]
            L.append(f"{name:26s}{y['data'][0]:10.0f}{mc:12.1f}{r:10.4f}+-{e:.4f}" + "".join(f"{x:8.3f}" for x in fr))
            J.setdefault(name, {}).setdefault(ch, {})[reg] = dict(data=y["data"][0], mc=mc, r=r, re=e,
                                                                  frac=dict(zip(("b", "c", "l", "bkg"), fr)))
        L.append("")
    L.append(f"== {ch}: b-tag L / c-tag L yield ratio")
    for name in RUNS:
        yb, yc = Y[name][(ch, REGIONS[1])], Y[name][(ch, REGIONS[2])]
        mb = sum(yb[k][0] for k in ("b", "c", "l", "bkg"))
        mc_ = sum(yc[k][0] for k in ("b", "c", "l", "bkg"))
        # b-tag and c-tag L overlap (not independent): plain ratio with the data error from both counts
        rd, ed = ratio(yb["data"][0], yb["data"][1], yc["data"][0], yc["data"][1])
        L.append(f"{name:26s} data {rd:.4f}+-{ed:.4f}   MC {mb / mc_:.4f}   data/MC {rd / (mb / mc_):.4f}")
        J[name][ch]["bc"] = dict(data=rd, data_e=ed, mc=mb / mc_)
    L.append("   (error: from both counts as if independent; the regions overlap, so it is only indicative)")
    L.append("")
open(f"{OUTD}/compare_20files.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{OUTD}/compare_20files.json", "w"), indent=1)
print("\n".join(L))

fig, ax = plt.subplots(figsize=(10, 6))
for i, (name, mk) in enumerate(zip(RUNS, ("o", "s"))):
    for j, ch in enumerate(("Zee", "Zmm")):
        x = np.arange(3) + (j * 2 + i - 1.5) * 0.12
        r = [J[name][ch][reg]["r"] for reg in REGIONS]
        e = [J[name][ch][reg]["re"] for reg in REGIONS]
        ax.errorbar(x, r, e, fmt=mk, color=("#1f5fa8", "#c0392b")[j], mfc="white" if i else None, ms=8, capsize=3,
                    label=f"{'Z→ee' if ch == 'Zee' else 'Z→μμ'}, {name}")
ax.axhline(1, color="k", lw=0.8)
ax.set_xticks(range(3), [RLAB[r] for r in REGIONS])
ax.set_ylabel("data / MC (stat. only)")
ax.set_ylim(0.85, 1.1)
ax.legend(fontsize=11, ncol=2, loc="upper left")
ax.set_title("Summer22, all selection cuts, RobustParT Loose", fontsize=13)
fig.tight_layout()
fig.savefig(f"{OUTD}/compare_20files.png", dpi=120)
print("wrote", f"{OUTD}/compare_20files.txt/.json/.png")
