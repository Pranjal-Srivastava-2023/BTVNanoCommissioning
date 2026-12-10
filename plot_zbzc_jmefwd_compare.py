"""Kinematic data/MC plots of three runs side by side: v2 baseline / JME JER rule / JME full recipe.

The JetMET forward-jet mitigations for 2022-2024 (A. Benecke, "Jet performance & calibration in Run 3 data",
JetMET, 4 Dec 2025, slide 14; src/BTVNanoCommissioning/20251204_JetMET_PerformanceRun3.pdf), tested on the same
20 files per sample (Summer22, 2026-12-06):
  zbzc_run3_20f_v2base    workflow Zb_Zc_ratio_full_v2     (nominal v2 setup)
  zbzc_run3_20f_v2jmejer  workflow Zb_Zc_ratio_v2_jmejer   (+ JER only for gen-matched jets in 2.5 <= |eta| < 3;
                                                             data identical to the baseline, linked)
  zbzc_run3_20f_v2jmefull workflow Zb_Zc_ratio_v2_jmefull  (+ jets with pT < 50 GeV in 2.5 <= |eta| < 5 removed from
                                                             the jets and from the type-1 MET, data and MC)

Every figure: one channel, three columns (one per run), each the standard stack of plot_zbzc_run3.py (DY + b / c /
light by leading-jet hadron flavour, tt (2L2Nu), VV with its samples named, data, MC stat. band, statistics box) with
the data/MC panel; in columns 2 and 3 the baseline data/MC is drawn as a grey dashed line for comparison. Same y range in
the three columns.

Usage:  python plot_zbzc_jmefwd_compare.py <region>     (incl, btagRobustParT_L, ..., ctagRobustParT_T)
Output: hists_zbzc_run3_20f_jmefwd/Summer22/plots_<region>/<var>_<channel>.png and numbers_<region>.json
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402
from coffea.util import load  # noqa: E402
import glob  # noqa: E402

hep.style.use("CMS")
CAMP = "Summer22"
TAG = sys.argv[1] if len(sys.argv) > 1 else "incl"
RUNS = [("base", "zbzc_run3_20f_v2base", "v2 baseline (JER for all jets)"),
        ("jer", "zbzc_run3_20f_v2jmejer", "JME rule 1: JER only for gen-matched jets, 2.5<|η|<3"),
        ("full", "zbzc_run3_20f_v2jmefull", "JME full recipe: rule 1 + jets pT<50 GeV in 2.5<|η|<5 removed")]
SHORT = {"base": "v2 baseline", "jer": "JME rule 1 (JER gen-matched only)", "full": "JME full recipe (+ pT > 50 GeV fwd)"}
# JMEFWD_RUNS="key:run:title;key:run:title" (2026-12-06, full run: v2 vs v2 + JME recipe, two columns); the first run
# is the reference (stack order, dashed data/MC line); keys must include "base"
if os.environ.get("JMEFWD_RUNS"):
    RUNS = [tuple(x.split(":", 2)) + (x.split(":", 2)[2],) for x in os.environ["JMEFWD_RUNS"].split(";")]
    RUNS = [(k, r, t) for k, r, t, _ in RUNS]
    SHORT = {k: t for k, _, t in RUNS}
NCOL = len(RUNS)
OUTD = os.environ.get("JMEFWD_OUT", f"hists_zbzc_run3_20f_jmefwd/{CAMP}")
PLOTD = f"{OUTD}/plots_{TAG}"
os.makedirs(PLOTD, exist_ok=True)
CHANNELS = ["Zee", "Zmm"]
CH_LABEL = {"Zee": r"Z$\to$ee", "Zmm": r"Z$\to\mu\mu$"}
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
TAG_LABEL = "" if TAG == "incl" else f"{TAG[0]}-tagged jet (RobustParT {WPN[TAG[-1]]})"

# (plot name, histogram, extra slice, zoom (lo, hi) or None, linear y)
ZOOM = {"z_pt": (0, 200), "lep0_pt": (30, 200), "lep1_pt": (20, 150), "jet_pt": (30, 200), "jet1_pt": (30, 150),
        "met_pt_nm1": (0, 100), "npv": (10, 50), "m_jj": (0, 400), "pt_balance": (0, 2)}
BASE_VARS = ["z_mass", "z_pt", "z_eta", "lep0_pt", "lep0_eta", "lep0_phi", "lep1_pt", "lep1_eta", "lep1_phi",
             "dR_ll", "dphi_ll", "n_jet", "jet_pt", "jet_eta", "jet_phi", "jet1_pt", "jet1_eta", "dR_jj", "dphi_jj",
             "m_jj", "dphi_zj", "dR_zj", "dR_lj_min", "pt_balance", "met_pt", "met_pt_nm1", "npv",
             "jet_RobustParTB", "jet_RobustParTCvL", "jet_RobustParTCvB"]
PLOTS = []
for v in BASE_VARS:
    PLOTS.append((v, v, {}, None))
    if v in ZOOM:
        PLOTS.append((f"{v}_zoom", v, {}, ZOOM[v]))
if TAG == "incl":
    # leading jet of any |eta| (pT > 15 GeV), all cuts (stage MET+jet): where the JME recipe acts
    for ax in ("abseta", "pt"):
        PLOTS.append((f"jany_{ax}", "stage_jany", {"stage": "MET+jet", "metbin": sum, "dphireg": sum, "_axis": ax}, None))
LINEAR = {"z_mass"}
FIT = {"z_pt": (0, 400), "lep0_pt": (35, 300), "lep1_pt": (None, 200), "jet_pt": (30, 300), "jet1_pt": (30, 300)}
CROP = {"jany_pt": (15, 150)}

HADRON = {"dy": ["l", "c", "b"], "label": {"l": "DY + light", "c": "DY + c", "b": "DY + b"},
          "color": {"l": "#9e9e9e", "c": "#7fb3e6", "b": "#f2a65a"}}


# background groups (2026-12-10: tt semilep and single top added to the nominal)
TT_PRE = ("TTto2L2Nu", "TTtoLNu2Q", "TTto4Q")
ST_PRE = ("TBbarQ", "TbarBQ", "TBbartoLplusNuBbar", "TbarBtoLminusNuB", "TWminus", "TbarWplus")
TT_NAME = {"TTto2L2Nu": "2L2Nu", "TTtoLNu2Q": "LNu2Q", "TTto4Q": "4Q"}


def tt_label(datasets):
    have = [v for k, v in TT_NAME.items() if any(d.startswith(k) for d in datasets)]
    return "$t\\bar{t}$ (" + " + ".join(have or ["2L2Nu"]) + ")"


ST_LABEL = "single top (tW, t-, s-ch.)"
ST_COLOR = "#c0392b"


def kind(ds):
    if ds.startswith("DYto2L"):
        return "DY"
    if ds.startswith(TT_PRE):  # tt dilep, + semilep / hadronic from 2026-12-10
        return "tt"
    if ds.startswith(ST_PRE):  # single top t-, s-channel, tW (2026-12-10)
        return "ST"
    if ds.split("_")[0] in ("WW", "WZ", "ZZ"):
        return "VV"
    if ds.startswith(("Muon", "SingleMuon")):
        return "data_Zmm"
    if ds.startswith("EGamma"):
        return "data_Zee"
    raise KeyError(ds)


# load: per run {dataset: {hist name: hist reduced to the region}, "sumw": ...}
NEEDED = {p[1] for p in PLOTS}
OUT, LUMI = {}, {}
for key, run, _ in RUNS:
    rd = f"{os.environ.get('JMEFWD_ROOT', '.')}/hists_{run}/{CAMP}"
    OUT[key] = {}
    files = sorted(glob.glob(f"{rd}/zbzc_run3/zbzc_run3_*.coffea"))
    if not files:
        sys.exit(f"no outputs in {rd}/zbzc_run3")
    for f in files:
        for ds, o in load(f).items():
            red = {"sumw": o["sumw"]}
            for n in NEEDED:
                h = o[n]
                if "tag" in h.axes.name:
                    h = h[{"tag": TAG}]
                red[n] = h
            OUT[key][ds] = red
    LUMI[key] = json.load(open(f"{rd}/lumi.json"))
VV_HAVE = sorted({ds.split("_")[0] for ds in OUT["base"] if ds.split("_")[0] in ("WW", "WZ", "ZZ")})
ALL_DS = {ds for o in OUT.values() for ds in o}
BKG = {"tt": (tt_label(ALL_DS), "#8e44ad"), "VV": (f"VV ({', '.join(VV_HAVE)})", "#16a085")}
if any(kind(ds) == "ST" for ds in ALL_DS):
    BKG["ST"] = (ST_LABEL, ST_COLOR)


def components(key, hname, extra, ch):
    comp = {}
    extra = dict(extra)
    axis = extra.pop("_axis", None)

    def add(k, h):
        comp[k] = h if k not in comp else comp[k] + h

    for ds, o in OUT[key].items():
        k = kind(ds)
        h = o[hname][{"channel": ch, **extra}]
        if axis is not None:
            h = h.project("flav", "pflav", axis)
        if k == "DY":
            h = h[{"pflav": sum}] * (XS[ds] * LUMI[key][ch] / o["sumw"])
            for f in HADRON["dy"]:
                add(f, h[{"flav": f}])
        elif k in BKG:
            add(k, h[{"flav": sum, "pflav": sum}] * (XS[ds] * LUMI[key][ch] / o["sumw"]))
        elif k == f"data_{ch}":
            add("data", h[{"flav": sum, "pflav": sum}])
    zero = next(iter(comp.values())) * 0
    for k in HADRON["dy"] + list(BKG) + ["data"]:
        comp.setdefault(k, zero)
    return comp


def arrays(h, var, zoom):
    v, w2, e = h.values(), h.variances(), h.axes[0].edges
    if zoom is None and var in CROP:
        zoom = CROP[var]
    if var == "n_jet":
        v, w2, e = np.append(v[:5], v[5:].sum()), np.append(w2[:5], w2[5:].sum()), e[:7]
    if zoom is not None:
        inside = (e[:-1] >= zoom[0] - 1e-9) & (e[1:] <= zoom[1] + 1e-9)
        v, w2 = v[inside], w2[inside]
        e = e[np.append(inside, False) | np.insert(inside, 0, False)]
    return v, w2, e


def stats(var, edges, d, m, mv):
    cen = edges[:-1] if var == "n_jet" else 0.5 * (edges[1:] + edges[:-1])
    D, M = d.sum(), m.sum()
    r = D / M if M > 0 else np.nan
    re = r * np.sqrt(1 / D + mv.sum() / M ** 2) if D > 0 and M > 0 else np.nan
    ok = m > 0
    chi2 = float(((d - m) ** 2 / np.where(ok, m + mv, 1))[ok].sum())

    def mom(v):
        n = v.sum()
        if n <= 0:
            return np.nan, np.nan
        mu = (v * cen).sum() / n
        return mu, np.sqrt(max((v * (cen - mu) ** 2).sum() / n, 0))

    out = {"data": float(D), "mc": float(M), "r": float(r), "re": float(re), "chi2": chi2, "ndf": int(ok.sum()),
           "mean": [float(x) for x in (mom(d)[0], mom(m)[0])], "rms": [float(x) for x in (mom(d)[1], mom(m)[1])]}
    if var == "met_pt_nm1":
        # data/MC in the MET bins 0-50 / 50-100 / 100-200 GeV
        out["metbins"] = {}
        for lo, hi in ((0, 50), (50, 100), (100, 200)):
            sel = (edges[:-1] >= lo) & (edges[1:] <= hi)
            dd, mm, vv = d[sel].sum(), m[sel].sum(), mv[sel].sum()
            rr = dd / mm if mm > 0 else np.nan
            out["metbins"][f"{lo}-{hi}"] = [float(rr), float(rr * np.sqrt(1 / dd + vv / mm ** 2)) if dd > 0 and mm > 0
                                            else float("nan"), float(dd), float(mm)]
    if var in FIT:
        lo, hi = FIT[var]
        lo = edges[0] if lo is None else max(lo, edges[0])
        hi = min(hi, edges[-1])
        with np.errstate(divide="ignore", invalid="ignore"):
            rr = np.where(m > 0, d / m, np.nan)
            ee = np.sqrt(m + mv) / m
        sel = (cen > lo) & (cen < hi) & np.isfinite(rr) & np.isfinite(ee) & (ee > 0)
        if sel.sum() >= 3:
            p, cov = np.polyfit(cen[sel], rr[sel], 1, w=1 / ee[sel], cov="unscaled")
            out["slope"] = [float(1e4 * p[0]), float(1e4 * np.sqrt(cov[0, 0])), float(lo), float(hi)]
    return out


def stat_text(s):
    lines = [f"Data {s['data']:.0f}   MC {s['mc']:.0f}", f"data/MC {s['r']:.3f} ± {s['re']:.3f}",
             f"mean  data {s['mean'][0]:.2f}  MC {s['mean'][1]:.2f}", f"RMS   data {s['rms'][0]:.2f}  MC {s['rms'][1]:.2f}",
             f"χ²/ndf {s['chi2']:.1f}/{s['ndf']}"]
    if "slope" in s:
        lines.append(f"slope {s['slope'][0]:+.1f} ± {s['slope'][1]:.1f} %/100 GeV")
    return "\n".join(lines)


NUM = {}
for name, hname, extra, zoom in PLOTS:
    for ch in CHANNELS:
        comps = {k: components(k, hname, extra, ch) for k, _, _ in RUNS}
        mc = [k for k in list(BKG) + HADRON["dy"] if k in comps["base"]]
        mc = sorted(mc, key=lambda k: comps["base"][k].values().sum())
        fig, axes = plt.subplots(2, NCOL, figsize=(9 * NCOL, 10), sharex="col",
                                 gridspec_kw={"height_ratios": [3, 1], "hspace": 0.05})
        drawn, top_all = [], 1.0
        for i, (key, _, title) in enumerate(RUNS):
            comp = comps[key]
            vals = [arrays(comp[k], name.split("_zoom")[0] if zoom else name, zoom) for k in mc]
            var = name.replace("_zoom", "")
            edges = vals[0][2]
            tot, totvar = sum(v for v, _, _ in vals), sum(w for _, w, _ in vals)
            d = arrays(comp["data"], var, zoom)[0]
            drawn.append((vals, edges, tot, totvar, d))
            top_all = max(top_all, tot.max(), d.max())
        var = name.replace("_zoom", "")
        lin = var in LINEAR or zoom is not None
        base_ratio = None
        for i, ((key, _, title), (vals, edges, tot, totvar, d)) in enumerate(zip(RUNS, drawn)):
            ax, rax = axes[0][i], axes[1][i]
            hep.histplot([v for v, _, _ in vals], edges, ax=ax, stack=True, histtype="fill",
                         color=[HADRON["color"].get(k, BKG.get(k, ("", ""))[1]) for k in mc],
                         label=[HADRON["label"].get(k, BKG.get(k, ("", ""))[0]) for k in mc])
            err = np.sqrt(totvar)
            ax.stairs(tot + err, edges, baseline=tot - err, fill=True, hatch="////", facecolor="none",
                      edgecolor="#555555", lw=0, label="MC stat. unc.")
            hep.histplot(d, edges, ax=ax, histtype="errorbar", color="black", yerr=np.sqrt(d), label="Data")
            if lin:
                ax.set_ylim(0, top_all / 0.55)
            else:
                ax.set_yscale("log")
                ax.set_ylim(0.1, max(top_all * 80, 0.1 * (top_all / 0.1) ** (1 / 0.55)))
            ax.text(0.03, 0.95, CH_LABEL[ch] + (f"   {TAG_LABEL}" if TAG_LABEL else ""), transform=ax.transAxes,
                    fontsize=16, va="top")
            s = stats(var, edges, d, tot, totvar)
            NUM.setdefault(name, {}).setdefault(ch, {})[key] = s
            ax.text(0.03, 0.87, stat_text(s), transform=ax.transAxes, va="top", ha="left", fontsize=11,
                    family="DejaVu Sans Mono",
                    bbox=dict(boxstyle="round", facecolor="white", edgecolor="#888888", alpha=0.9), zorder=5)
            if i == NCOL - 1:
                order = ["Data", "MC stat. unc."] + [BKG[k][0] for k in ("VV", "ST", "tt") if k in BKG] + \
                        [HADRON["label"][k] for k in HADRON["dy"][::-1]]
                hdl, lab = ax.get_legend_handles_labels()
                byname = dict(zip(lab, hdl))
                keep = [n for n in order if n in byname]
                ax.legend([byname[n] for n in keep], keep, fontsize=12 if len(keep) <= 7 else 10, loc="upper right", ncol=2,
                          columnspacing=1.0 if len(keep) <= 7 else 0.6, handlelength=2.0 if len(keep) <= 7 else 1.4)
            ax.set_ylabel("Events / bin" if i == 0 else "", fontsize=18)
            ax.tick_params(labelsize=14)
            with np.errstate(divide="ignore", invalid="ignore"):
                rel = np.where(tot > 0, err / tot, 0)
                ratio = np.where(tot > 0, d / tot, np.nan)
                rerr = np.where(tot > 0, np.sqrt(d) / tot, np.nan)
            rax.stairs(1 + rel, edges, baseline=1 - rel, fill=True, hatch="////", facecolor="none",
                       edgecolor="#555555", lw=0)
            if base_ratio is not None:
                rax.stairs(np.nan_to_num(base_ratio, nan=0), edges, color="#666666", lw=2.2, ls="--",
                           label="baseline data/MC (left plot), for comparison")
                rax.legend(fontsize=14, loc="lower left", frameon=True, framealpha=0.85)
            hep.histplot(ratio, edges, ax=rax, histtype="errorbar", color="black", yerr=rerr)
            if i == 0:
                base_ratio = ratio
            rax.axhline(1, color="black", lw=1, ls="--")
            rax.set_ylim(*((0.8, 1.2) if zoom is not None else (0.5, 1.5)))
            rax.set_ylabel("Data / MC" if i == 0 else "", fontsize=18)
            rax.tick_params(labelsize=14)
            if var == "n_jet":
                rax.set_xticks(np.arange(6) + 0.5, ["0", "1", "2", "3", "4", "≥5"])
            label = comps[key][mc[0]].axes[0].label
            rax.set_xlabel(label, fontsize=18)
            hep.cms.label("Preliminary", data=True, lumi=round(LUMI[key][ch] / 1000, 3), com=13.6, ax=ax,
                          fontsize=14)
        fig.subplots_adjust(left=0.05 if NCOL == 3 else 0.07, right=0.99, top=0.875, bottom=0.11, wspace=0.17)
        for i, (key, _, _) in enumerate(RUNS):
            bb = axes[0][i].get_position()
            fig.text((bb.x0 + bb.x1) / 2, 0.965, SHORT[key], ha="center", va="center", fontsize=20,
                     fontweight="bold", color=["#333333", "#1f5fa8", "#b5420e"][i if NCOL == 3 else 2 * i])
        fig.savefig(f"{PLOTD}/{name}_{ch}.png", dpi=72)
        plt.close(fig)
    print(name, flush=True)

json.dump(NUM, open(f"{OUTD}/numbers_{TAG}.json", "w"), indent=1)
print("wrote", PLOTD, f"{OUTD}/numbers_{TAG}.json")
