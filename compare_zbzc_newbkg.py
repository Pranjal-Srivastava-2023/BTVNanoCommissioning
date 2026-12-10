"""How much do the extra backgrounds the group asked for add? (20-file test, 2026-12-10; full run: ZBZC_NEWBKG_DIR)

Inputs:
  test run  hists_zbzc_run3_20f_newbkg/Summer22/zbzc_run3/   (workflow Zb_Zc_ratio_v2_jmefull, 20 files/sample:
            tt semilep, tt had, tt dilep ext1, single top t-/s-channel, tW; ZH not run: no cross-section yet)
  reference hists_zbzc_run3_full_v2jme/Summer22/zbzc_run3/   (full Summer22 run, same workflow: DY, tt dilep, VV, data)
Each MC sample is scaled by xsec * lumi[channel] / sumw (sumw of the processed files, so a 20-file sample is
scaled to the full sample), lumi = the full run's lumi.json, xsec from metadata/Zb_Zc_ratio_xsections_run3.json.
Yields = jet_pt histogram summed (all weights and SFs), same as yields*.txt of the full run.

Outputs (hists_zbzc_run3_20f_newbkg/Summer22/):
  newbkg_yields.txt / newbkg_yields.json   per region and channel: raw events, yield +- stat, % of total MC, % of tt dilep,
                                          data/MC before/after adding them; raw cutflow per sample; tt dilep ext1 check
  newbkg_fraction.png                      % of total MC per new group and region
  newbkg_shape_<var>_<region>.png          shapes of tt dilep (full run) vs the new groups
"""
import glob
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
from coffea.util import load

hep.style.use("CMS")

import os  # noqa: E402

NEW = os.environ.get("ZBZC_NEWBKG_DIR", "hists_zbzc_run3_20f_newbkg/Summer22")  # full run: hists_zbzc_run3_full_newbkg/Summer22
REF = "hists_zbzc_run3_full_v2jme/Summer22"
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
LUMI = json.load(open(f"{REF}/lumi.json"))
CHANNELS = ["Zee", "Zmm"]
REGIONS = ["incl", "btagRobustParT_L", "btagRobustParT_M", "btagRobustParT_T",
           "ctagRobustParT_L", "ctagRobustParT_M", "ctagRobustParT_T"]
RLABEL = {"incl": "no tag", "btagRobustParT_L": "b-tag L", "btagRobustParT_M": "b-tag M",
          "btagRobustParT_T": "b-tag T", "ctagRobustParT_L": "c-tag L", "ctagRobustParT_M": "c-tag M",
          "ctagRobustParT_T": "c-tag T"}
GROUPS = {  # new group -> dataset prefixes (tt dilep ext1 is a cross-check, not a new process)
    "tW": ["TWminus", "TbarWplus"],
    "tt semilep": ["TTtoLNu2Q"],
    "tt had": ["TTto4Q"],
    "t-channel": ["TBbarQ", "TbarBQ"],
    "s-channel": ["TBbartoLplusNuBbar", "TbarBtoLminusNuB"],
}
COLOR = {"tW": "#c0392b", "tt semilep": "#e67e22", "tt had": "#f1c40f", "t-channel": "#2980b9",
         "s-channel": "#27ae60", "tt dilep": "#8e44ad"}


def loadall(d):
    out = {}
    for f in sorted(glob.glob(f"{d}/zbzc_run3/zbzc_run3_*.coffea")):
        out.update(load(f))
    return out


NEWO, REFO = loadall(NEW), loadall(REF)


def scale(o, ds, ch):
    return XS[ds] * LUMI[ch] / o[ds]["sumw"]


def hsum(o, ds, var, ch, reg, scaled=True):
    h = o[ds][var][{"channel": ch, "tag": reg, "flav": sum, "pflav": sum}]
    return h * scale(o, ds, ch) if scaled else h


def group_of(ds):
    for g, pre in GROUPS.items():
        if ds.startswith(tuple(pre)):
            return g
    return "tt dilep ext1" if ds.startswith("TTto2L2Nu") else None


def ref_kind(ds):
    if ds.startswith(("Muon", "SingleMuon")):
        return "data_Zmm"
    if ds.startswith("EGamma"):
        return "data_Zee"
    return "tt dilep" if ds.startswith("TTto2L2Nu") else "mc"


L, J = [], {}
NF = "20 files per sample" if "20f" in NEW else "all files"
L.append(f"Extra Summer22 backgrounds, {NF} (JME recipe workflow Zb_Zc_ratio_v2_jmefull), scaled to the full")
L.append(f"run lumi (Zee {LUMI['Zee']:.1f} /pb, Zmm {LUMI['Zmm']:.1f} /pb); reference = full Summer22 run zbzc_run3_full_v2jme.")
L.append("ZH (H->bb, Z->ll) not included (no cross-section yet).")
L.append("")
L.append(f"== raw events passing each step ({NF})")
for ch in CHANNELS:
    steps = list(next(iter(NEWO.values()))["cutflow_raw"][ch].keys())
    L.append(f"-- {ch}")
    L.append(f"{'dataset':22s}" + "".join(f"{s:>12s}" for s in steps))
    for ds, o in NEWO.items():
        L.append(f"{ds.split('_TuneCP5')[0][:22]:22s}" + "".join(f"{o['cutflow_raw'][ch][s]:>12d}" for s in steps))
L.append("")

def raw(o, ds, ch, reg):
    """unweighted MC events passing the full selection in a region"""
    if reg == "incl":
        return sum(o[ds]["nevt_flav"][ch].values())
    return sum(n for k, n in o[ds]["nevt_tag"][ch].items() if k.split("|")[0] == reg)


L.append("== yields after the full selection (all weights), per region; % = of total MC of the full run")
L.append(f"   raw = unweighted MC events passing ({NF}); stat = MC stat. uncertainty of the yield")
for reg in REGIONS:
    J[reg] = {}
    L.append(f"-- {RLABEL[reg]} ({reg})")
    L.append(f"{'':6s}{'group':16s}{'raw':>7s}{'yield':>11s}{'stat':>9s}{'% of MC':>9s}{'% of tt':>9s}")
    for ch in CHANNELS:
        mc = sum(hsum(REFO, ds, "jet_pt", ch, reg).sum(flow=True).value for ds in REFO if ref_kind(ds) != f"data_{ch}"
                 and not ref_kind(ds).startswith("data"))
        tt = sum(hsum(REFO, ds, "jet_pt", ch, reg).sum(flow=True).value for ds in REFO if ref_kind(ds) == "tt dilep")
        data = sum(hsum(REFO, ds, "jet_pt", ch, reg, scaled=False).sum(flow=True).value
                   for ds in REFO if ref_kind(ds) == f"data_{ch}")
        J[reg][ch] = {"MC_full": mc, "tt_full": tt, "data": data}
        add, addv = 0.0, 0.0
        for g in list(GROUPS) + ["tt dilep ext1"]:
            y = v = 0.0
            n = 0
            for ds in NEWO:
                if group_of(ds) != g:
                    continue
                s = hsum(NEWO, ds, "jet_pt", ch, reg).sum(flow=True)
                y, v, n = y + s.value, v + s.variance, n + raw(NEWO, ds, ch, reg)
            J[reg][ch][g] = {"raw": n, "yield": y, "stat": float(np.sqrt(v))}
            if g != "tt dilep ext1":
                add, addv = add + y, addv + v
            L.append(f"{ch:6s}{g:16s}{n:7d}{y:11.2f}{np.sqrt(v):9.2f}{100 * y / mc:9.3f}{100 * y / tt:9.2f}")
        J[reg][ch]["new_total"] = {"yield": add, "stat": float(np.sqrt(addv))}
        L.append(f"{ch:6s}{'sum of new':16s}{'':7s}{add:11.2f}{np.sqrt(addv):9.2f}{100 * add / mc:9.3f}"
                 f"{100 * add / tt:9.2f}   data/MC {data / mc:.4f} -> {data / (mc + add):.4f}")
        e = J[reg][ch]["tt dilep ext1"]
        L.append(f"{ch:6s}tt dilep ext1 / tt dilep full run = {e['yield'] / tt:.3f} +- {e['stat'] / tt:.3f}"
                 "  (same process: must be 1)")
    L.append("")

L.append("== b/c-tag ratio data/MC, change from adding the new samples (b-tag region / c-tag region, same WP)")
for wp in "LMT":
    for ch in CHANNELS:
        b, c = J[f"btagRobustParT_{wp}"][ch], J[f"ctagRobustParT_{wp}"][ch]
        r0 = (b["data"] / b["MC_full"]) / (c["data"] / c["MC_full"])
        r1 = (b["data"] / (b["MC_full"] + b["new_total"]["yield"])) / (c["data"] / (c["MC_full"] + c["new_total"]["yield"]))
        J.setdefault("bc", {}).setdefault(wp, {})[ch] = [r0, r1]
        L.append(f"{wp}  {ch}  {r0:.4f} -> {r1:.4f}  ({100 * (r1 / r0 - 1):+.2f} %)")
L.append("")
open(f"{NEW}/newbkg_yields.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{NEW}/newbkg_yields.json", "w"), indent=1)
print("\n".join(L))

# ------------------------------------------------ summary plot: % of total MC per group and region
fig, axs = plt.subplots(1, 2, figsize=(18, 7), sharey=True)
x = np.arange(len(REGIONS))
for ax, ch in zip(axs, CHANNELS):
    w = 0.8 / (len(GROUPS) + 1)
    for i, g in enumerate(["tt dilep"] + list(GROUPS)):
        if g == "tt dilep":
            y = np.array([J[r][ch]["tt_full"] / J[r][ch]["MC_full"] for r in REGIONS]) * 100
            e = np.zeros_like(y)
            lab = "tt dilep (already in)"
        else:
            y = np.array([J[r][ch][g]["yield"] / J[r][ch]["MC_full"] for r in REGIONS]) * 100
            e = np.array([J[r][ch][g]["stat"] / J[r][ch]["MC_full"] for r in REGIONS]) * 100
            lab = g
        ax.bar(x - 0.4 + (i + 0.5) * w, np.maximum(y, 1e-5), w, yerr=e, color=COLOR[g], label=lab,
               hatch="//" if g == "tt dilep" else None, edgecolor="k", lw=0.5)
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 3000)
    ax.set_xticks(x, [RLABEL[r] for r in REGIONS], rotation=30, fontsize=16)
    ax.set_title({"Zee": r"Z$\to$ee", "Zmm": r"Z$\to\mu\mu$"}[ch], fontsize=20)
    ax.axhline(1, color="grey", ls="--", lw=1)
    ax.grid(axis="y", alpha=0.3)
axs[0].set_ylabel("% of total MC (full Summer22 run)")
axs[1].legend(fontsize=13, ncol=3, loc="upper center")
fig.suptitle(f"Extra backgrounds ({'20-file test, ' if '20f' in NEW else 'all files, '}scaled to 8 /fb), after all cuts", fontsize=20)
fig.tight_layout()
fig.savefig(f"{NEW}/newbkg_fraction.png", dpi=90)
plt.close(fig)

# ------------------------------------------------ shapes vs tt dilep
XL = {"z_mass": r"m($\ell\ell$) [GeV]", "z_pt": r"p$_T$($\ell\ell$) [GeV]", "jet_pt": "leading jet p$_T$ [GeV]",
      "n_jet": "N jets"}
for var in XL:
    for reg in ["incl", "btagRobustParT_T", "ctagRobustParT_T"]:
        fig, axs = plt.subplots(1, 2, figsize=(18, 7))
        for ax, ch in zip(axs, CHANNELS):
            hs = {"tt dilep": sum(hsum(REFO, ds, var, ch, reg) for ds in REFO if ref_kind(ds) == "tt dilep")}
            for g in GROUPS:
                parts = [hsum(NEWO, ds, var, ch, reg) for ds in NEWO if group_of(ds) == g]
                if parts:
                    hs[g] = sum(parts[1:], parts[0])
            for g, h in hs.items():
                v, e2 = h.values(), h.variances()
                if v.sum() <= 0:
                    continue
                edges = h.axes[0].edges
                hep.histplot(v, edges, yerr=np.sqrt(e2), ax=ax, color=COLOR[g], lw=2,
                             label=f"{g} ({v.sum():.1f})")
            ax.set_yscale("log")
            ax.set_xlabel(XL[var])
            ax.set_ylabel("events / bin")
            if var in ("z_pt", "jet_pt"):
                ax.set_xlim(0, 600)
            ax.set_title(f"{ {'Zee': 'Z->ee', 'Zmm': 'Z->mumu'}[ch]}, {RLABEL[reg]}", fontsize=18)
            ax.legend(fontsize=13)
        fig.tight_layout()
        fig.savefig(f"{NEW}/newbkg_shape_{var}_{reg}.png", dpi=80)
        plt.close(fig)
print("plots in", NEW)
