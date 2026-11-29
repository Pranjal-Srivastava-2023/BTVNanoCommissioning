"""DY Z pT weights for Z + jet, from the full Summer22 run (2026-11-29).

The weights of derive_zbzc_zpt_weights.py were derived on all Z events before the MET and jet
cuts (20-file stage run) but are applied to the Z + jet selection; after all cuts the full run
still shows data/MC rising by ~7% per 100 GeV in pT(ll). Here the weights are derived where they
are used: Z->mumu events passing all cuts (stage "MET+jet" = the full selection: MET < 50 and
>= 1 jet), from the full run hists_zbzc_run3_full/Summer22 (all files), whose DY MC already
carries the old weights w_old. Per bin of reco pT(ll):

    w_new = w_old * [(data - non-DY MC) / DY MC]  /  same ratio over all bins

(the bins are subsets of the old bins, so w_old is constant within each). The normalisation keeps
the DY yield after all cuts unchanged; the DY normalisation at the Z stage changes accordingly.
Z->ee is not used and serves as the check (printed: data/MC per bin before and after).

Output: src/BTVNanoCommissioning/data/ZbZc/zpt_weights_run3_zjet.json
        {campaign: {"edges", "weights", "errors", "norm", "stage", "source"}} (Summer22 only)
        + hists_zbzc_run3_full/Summer22/zpt_weights_zjet.txt (the printout)
"""
import glob
import json

import numpy as np
from coffea.util import load

CAMP = "Summer22"
RD = f"hists_zbzc_run3_full/{CAMP}"
STAGE = "MET+jet"
EDGES = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 1000]
OLD = json.load(open("src/BTVNanoCommissioning/data/ZbZc/zpt_weights_run3.json"))[CAMP]
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
LUMI = json.load(open(f"{RD}/lumi.json"))
OUT = {}
for f in sorted(glob.glob(f"{RD}/zbzc_run3/zbzc_run3_*.coffea")):
    OUT.update(load(f))


def is_data(ds, ch):
    return ds.startswith(("Muon", "SingleMuon") if ch == "Zmm" else ("EGamma",))


def rebin(values, edges):
    """Sum into EDGES (a subset of the histogram edges); overflow into the last bin."""
    idx = [int(np.where(np.isclose(edges, e))[0][0]) for e in EDGES[:-1]]
    v = values[1:-1].copy()
    v[-1] += values[-1]
    v[0] += values[0]
    return np.array([v[a:b].sum() for a, b in zip(idx, idx[1:] + [len(v)])])


def components(ch, stage):
    d = dy = bkg = dyw2 = 0
    for ds, o in OUT.items():
        h = o["stage_z_pt"][{"channel": ch, "flav": sum, "pflav": sum, "stage": stage}]
        e = h.axes[0].edges
        vals, var = h.values(flow=True), h.variances(flow=True)
        if is_data(ds, ch):
            d = d + rebin(vals, e)
        elif ds.startswith(("Muon", "SingleMuon", "EGamma")):
            continue
        else:
            s = XS[ds] * LUMI[ch] / o["sumw"]
            if ds.startswith("DYto2L"):
                dy = dy + rebin(vals, e) * s
                dyw2 = dyw2 + rebin(var, e) * s * s
            else:
                bkg = bkg + rebin(vals, e) * s
    return d, dy, bkg, dyw2


def old_w():
    """old weight in each new bin (new bins lie inside old bins; last old bin open)."""
    oe, ow = np.array(OLD["edges"], float), np.array(OLD["weights"])
    lo = np.array(EDGES[:-1], float)
    return ow[np.clip(np.searchsorted(oe, lo, side="right") - 1, 0, len(ow) - 1)]


P = []
d, dy, bkg, dyw2 = components("Zmm", STAGE)
norm = (d.sum() - bkg.sum()) / dy.sum()
r = (d - bkg) / dy
err = np.sqrt(d + dyw2 * r ** 2) / dy
wo = old_w()
wn = wo * r / norm
en = wo * err / norm
P.append(f"{CAMP}, Z->mumu, stage {STAGE} (all cuts), full run {RD}")
P.append(f"(data - nonDY) / DY over all bins with the OLD weights = {norm:.4f}")
P.append(f"{'bin':10s}{'data':>9s}{'w_old':>8s}{'ratio/norm':>12s}{'w_new':>8s}{'+-':>7s}")
lab = [f"{a:g}-{b:g}" for a, b in zip(EDGES[:-1], EDGES[1:])]
for i, l in enumerate(lab):
    P.append(f"{l:10s}{d[i]:9.0f}{wo[i]:8.3f}{r[i] / norm:12.3f}{wn[i]:8.3f}{en[i]:7.3f}")

# Z->ee check: MC with the new weights = DY * (w_new / w_old), DY normalised as for Zmm
for stage in (STAGE, "jet"):
    de, dye, bkge, _ = components("Zee", stage)
    f = r / norm
    before = de / (dye + bkge)
    after = de / (dye * f + bkge)
    P.append("")
    P.append(f"Z->ee check, stage {stage}" + (" (all cuts)" if stage == STAGE else
             " (>= 1 jet but MET > 50 GeV, i.e. FAILS the MET cut: not a closure test, shows the known MC MET excess)")
             + ": data/MC per bin, old weights -> new weights")
    for i, l in enumerate(lab):
        P.append(f"  {l:10s}{before[i]:7.3f} -> {after[i]:.3f}")
    tb, ta = de.sum() / (dye + bkge).sum(), de.sum() / (dye * f + bkge).sum()
    sel = de > 100
    P.append(f"  total {tb:.4f} -> {ta:.4f}; rms of (data/MC)/total over bins with > 100 data events "
             f"{np.std(before[sel] / tb):.4f} -> {np.std(after[sel] / ta):.4f}")
# the Zmm closure at the other stage (not used for the derivation)
dj, dyj, bkgj, _ = components("Zmm", "jet")
f = r / norm
P.append("")
P.append("Z->mumu, stage jet (>= 1 jet but MET > 50 GeV, fails the MET cut; not used, not a closure test): "
         "data/MC per bin, old -> new")
for i, l in enumerate(lab):
    P.append(f"  {l:10s}{dj[i] / (dyj[i] + bkgj[i]):7.3f} -> {dj[i] / (dyj[i] * f[i] + bkgj[i]):.3f}")

print("\n".join(P))
open(f"{RD}/zpt_weights_zjet.txt", "w").write("\n".join(P) + "\n")
json.dump({CAMP: {"edges": EDGES, "weights": [round(float(x), 4) for x in wn],
                  "errors": [round(float(x), 4) for x in en], "norm": round(float(norm), 4), "stage": STAGE,
                  "source": f"{RD} (Zmm, all cuts, old weights zpt_weights_run3.json x correction)"}},
          open("src/BTVNanoCommissioning/data/ZbZc/zpt_weights_run3_zjet.json", "w"), indent=1)
print("wrote src/BTVNanoCommissioning/data/ZbZc/zpt_weights_run3_zjet.json")
