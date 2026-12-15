"""Data/MC plots, cutflow and yield tables for the Zb_Zc_ratio Run 3 run (AK4).

Reads the per-dataset outputs in hists_zbzc_run3/<campaign>/zbzc_run3/ (run_zbzc_run3.sh) and
the processed lumi per channel (zbzc_lumi.py -> lumi.json). Each MC sample is scaled
by xsec * lumi[channel] / sumw (metadata/Zb_Zc_ratio_xsections_run3.json); data in
each channel come from its own PD only (Zmm: Muon/Muon0, Zee: EGamma/EGamma0).

Stack: DY split by leading-jet flavour (hadronFlavour b/c/light; *_parton.png:
partonFlavour), ttbar (TTto2L2Nu [+ LNu2Q]), single top (if run) and VV (WW+WZ+ZZ), smallest component at the
bottom of the log stack (order from Zee + Zmm together, same in both panels; fixed
legend order); hatched band = MC stat. uncertainty; lower panel data/MC.
N_jet >= 5 is merged into one bin. "all" sums the four campaigns.

Tag regions (AK4 outputs from 2026-11-05 on, axis "tag"): ZBZC_TAG=incl (default) | btag_<WP> |
ctag_<WP> (PNet; WP = L, M, T) | btag<Tagger>_<WP> | ctag<Tagger>_<WP> (Tagger = DeepJet,
RobustParT; outputs from 2026-11-08 on) selects the leading-jet region; tagged regions go to plots_<tag>/ and
yields_<tag>.txt, with the mean BTV SF per flavour and the b-tag/c-tag overlap at the same WP
appended to the table.

Usage:
    python plot_zbzc_run3.py Summer22      # one campaign
    python plot_zbzc_run3.py all           # all four, summed
Output: hists_zbzc_run3/<campaign|all>/plots/*.png and yields.txt
"""
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplhep as hep
import hist
import numpy as np
from coffea.util import load

hep.style.use("CMS")

CAMPAIGNS = ["Summer22", "Summer22EE", "Summer23", "Summer23BPix"]
ERAS = {"Summer22": "2022 C-D", "Summer22EE": "2022 E-G", "Summer23": "2023 C",
        "Summer23BPix": "2023 D", "all": "2022 + 2023"}
CHANNELS = ["Zee", "Zmm"]
CH_LABEL = {"Zee": r"Z$\to$ee", "Zmm": r"Z$\to\mu\mu$"}
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))

which = sys.argv[1]
camps = CAMPAIGNS if which == "all" else [which]
# ZBZC_RUN=<run>: read hists_<run>/<campaign>/zbzc_run3/ and plot into hists_<run>/<campaign>/
# (e.g. zbzc_run3_1j); lumi.json is taken from there if present, else from hists_zbzc_run3/
RUN = os.environ.get("ZBZC_RUN", "zbzc_run3")
outdir = f"hists_{RUN}/{which}"
# ZBZC_DIAG=<variant>: replace the datasets that have a diag_zbzc_met.py output (DY, data)
# by hists_zbzc_diag/<campaign>/diag_<variant>_*.coffea (same files); ttbar and VV stay
# nominal. Plots go to hists_zbzc_diag/<campaign>/stack_<variant>/.
DIAG = os.environ.get("ZBZC_DIAG")
if DIAG:
    outdir = f"hists_zbzc_diag/{which}/stack_{DIAG}"
TAG = os.environ.get("ZBZC_TAG", "incl")
WP_NAME = {"L": "Loose", "M": "Medium", "T": "Tight"}
# region names: btag_<WP> / ctag_<WP> (PNet), btag<Tagger>_<WP> / ctag<Tagger>_<WP> (DeepJet, RobustParT)
# "<kind>All<Tagger>_<WP>" (2026-12-15): >= 1 tagged jet among all selected jets, BTV method 1a weight w_SF
ALLJETS = TAG != "incl" and TAG[4:].startswith("All")
TAGGER = (TAG[4:].split("_")[0].removeprefix("All") or "PNet") if TAG != "incl" else ""
TAG_LABEL = "" if TAG == "incl" else (
    f"$\\geq$1 {TAG[0]}-tagged jet ({TAGGER} {WP_NAME[TAG.split('_')[-1]]}, $w_{{SF}}$)" if ALLJETS
    else f"{TAG[0]}-tagged jet ({TAGGER} {WP_NAME[TAG.split('_')[-1]]})")
plotdir = os.path.join(outdir, "plots" if TAG == "incl" else f"plots_{TAG}")
os.makedirs(plotdir, exist_ok=True)

# per campaign: {dataset: output}, {channel: lumi in /pb}
OUT, LUMI = {}, {}
for c in camps:
    OUT[c] = {}
    for f in sorted(glob.glob(f"hists_{RUN}/{c}/zbzc_run3/zbzc_run3_*.coffea")):
        OUT[c].update(load(f))
    if DIAG:
        for f in sorted(glob.glob(f"hists_zbzc_diag/{c}/diag_{DIAG}_*.coffea")):
            OUT[c].update(load(f))
    lumi_file = f"hists_{RUN}/{c}/lumi.json"
    if not os.path.exists(lumi_file):
        lumi_file = f"hists_zbzc_run3/{c}/lumi.json"
    LUMI[c] = json.load(open(lumi_file))
LUMI_TOT = {ch: sum(LUMI[c][ch] for c in camps) for ch in CHANNELS}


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
    """Process group of a dataset."""
    if ds.startswith("DYto2L"):
        return "DY"
    if ds.startswith(TT_PRE):  # tt dilep, + semilep / hadronic from 2026-12-10
        return "tt"
    if ds.startswith(ST_PRE):  # single top t-, s-channel, tW (2026-12-10)
        return "ST"
    if ds.split("_")[0] in ("WW", "WZ", "ZZ"):
        return "VV"
    if ds.startswith(("Muon", "SingleMuon")):  # SingleMuon: start of 2022C (full run v2)
        return "data_Zmm"
    if ds.startswith("EGamma"):
        return "data_Zee"
    raise KeyError(ds)


def scale(c, ds, ch):
    return XS[ds] * LUMI[c][ch] / OUT[c][ds]["sumw"]


HADRON = {"axis": "flav", "dy": ["l", "c", "b"],
          "label": {"l": "DY + light", "c": "DY + c", "b": "DY + b"},
          "color": {"l": "#9e9e9e", "c": "#7fb3e6", "b": "#f2a65a"}}
PARTON = {"axis": "pflav", "dy": ["none", "g", "uds", "c", "b"],
          "label": {"none": "DY + no parton", "g": "DY + g", "uds": "DY + uds",
                    "c": "DY + c (parton)", "b": "DY + b (parton)"},
          "color": {"none": "#d9d9d9", "g": "#6aa84f", "uds": "#9e9e9e",
                    "c": "#7fb3e6", "b": "#f2a65a"}}
# diboson label lists the samples actually run (Summer22 WW was dropped: reads too slow)
VV_HAVE = sorted({ds.split("_")[0] for c in camps for ds in OUT[c] if ds.split("_")[0] in ("WW", "WZ", "ZZ")})
ALL_DS = {ds for c in camps for ds in OUT[c]}
BKG = {"tt": (tt_label(ALL_DS), "#8e44ad"), "VV": (f"VV ({', '.join(VV_HAVE)})", "#16a085")}
if any(kind(ds) == "ST" for ds in ALL_DS):
    BKG["ST"] = (ST_LABEL, ST_COLOR)


# plot name -> (histogram, extra slice) for the MET study plots (ZBZC_MET=1, 2026-11-16): one
# slice of a multi-axis histogram, drawn with the standard stack (DY + b/c/light, tt, VV, data)
SLICES = {}
# drawn with a linear y axis (like z_mass)
LINEAR = set()
# x range cut to (lo, hi) without the zoom style (e.g. the 150-1000 GeV last bin of stage_jany pT)
CROP = {}
# data/MC panel range other than the default 0.5-1.5 (MET > 50 bins: data/MC ~0.4-0.8)
RRANGE = {}


def components(var, ch, flav):
    """{component: hist over the variable axes} for one channel: DY per flavour
    (flav = HADRON or PARTON), tt, VV (scaled MC) and data."""
    comp = {}
    hname, extra = SLICES.get(var, (var, {}))

    def add(key, h):
        comp[key] = h if key not in comp else comp[key] + h

    other = "pflav" if flav["axis"] == "flav" else "flav"
    for c in camps:
        for ds, o in OUT[c].items():
            k = kind(ds)
            h = o[hname][{"channel": ch, **extra}]
            if "tag" in h.axes.name:
                h = h[{"tag": TAG}]
            if k == "DY":
                h = h[{other: sum}] * scale(c, ds, ch)
                for f in flav["dy"]:
                    add(f, h[{flav["axis"]: f}])
            elif k in BKG:
                add(k, h[{"flav": sum, "pflav": sum}] * scale(c, ds, ch))
            elif k == f"data_{ch}":
                add("data", h[{"flav": sum, "pflav": sum}])
    # empty histogram for any component without a sample (e.g. a partial run)
    zero = next(iter(comp.values())) * 0
    for k in flav["dy"] + list(BKG) + ["data"]:
        comp.setdefault(k, zero)
    return comp


def arrays(h, var, zoom=None):
    """values, variances, edges; N_jet >= 5 merged into the last bin;
    zoom = (lo, hi): only the bins inside [lo, hi]."""
    v, w2, e = h.values(), h.variances(), h.axes[0].edges
    if zoom is None and var in CROP:
        zoom = CROP[var]
    if var == "n_jet":
        v = np.append(v[:5], v[5:].sum())
        w2 = np.append(w2[:5], w2[5:].sum())
        e = e[:7]
    if zoom is not None:
        inside = (e[:-1] >= zoom[0] - 1e-9) & (e[1:] <= zoom[1] + 1e-9)
        v, w2 = v[inside], w2[inside]
        e = e[np.append(inside, False) | np.insert(inside, 0, False)]
    return v, w2, e


def cms_label(ax, ch=None, fontsize=18):
    lumi = LUMI_TOT[ch] if ch else sum(LUMI_TOT.values()) / 2
    hep.cms.label("Preliminary", data=True, lumi=round(lumi / 1000, 2), com=13.6,
                  ax=ax, fontsize=fontsize)


# statistics box (2026-11-16): straight-line fit of data/MC for these pT variables, range in GeV
FIT = {"z_pt": (0, 400), "lep0_pt": (35, 300), "lep1_pt": (None, 200), "jet_pt": (30, 300),
       "jet1_pt": (30, 300)}
STATBOX = os.environ.get("ZBZC_STATBOX", "1") == "1"


def stat_lines(var, edges, d, m, mv):
    """Data and MC yields, data/MC (stat.), mean and RMS, chi2/ndf of data vs MC (expected error MC + MC stat.)
    and, for the pT variables in FIT, the slope of a straight-line fit to data/MC in % per 100 GeV
    (weighted by the expected error sqrt(MC + MC var) / MC)."""
    cen = edges[:-1] if var == "n_jet" else 0.5 * (edges[1:] + edges[:-1])

    def mom(v):
        n = v.sum()
        if n <= 0:
            return np.nan, np.nan
        mu = (v * cen).sum() / n
        return mu, np.sqrt(max((v * (cen - mu) ** 2).sum() / n, 0))

    D, M = d.sum(), m.sum()
    r = D / M if M > 0 else np.nan
    re = r * np.sqrt(1 / D + mv.sum() / M ** 2) if D > 0 and M > 0 else np.nan
    # Pearson chi2 with the expected error (MC + MC stat.), bins with MC > 0; robust for empty data bins
    ok = m > 0
    chi2 = float(((d - m) ** 2 / np.where(ok, m + mv, 1))[ok].sum())
    unit = "" if var == "n_jet" or "eta" in var or "phi" in var or "dR" in var or "PNet" in var \
        or "DeepJet" in var or "RobustParT" in var or var in ("pt_balance", "npv") else " GeV"
    (md, rd), (mm, rm) = mom(d), mom(m)
    lines = [f"Data {D:.0f}   MC {M:.0f}", f"data/MC {r:.3f} ± {re:.3f}",
             f"mean  data {md:.2f}  MC {mm:.2f}{unit}", f"RMS   data {rd:.2f}  MC {rm:.2f}{unit}",
             f"χ²/ndf {chi2:.1f}/{int(ok.sum())}"]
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
            lines.append(f"slope {1e4 * p[0]:+.1f} ± {1e4 * np.sqrt(cov[0, 0]):.1f} %/100 GeV ({lo:.0f}-{hi:.0f})")
    return lines


def stack(var, flav, suffix="", zoom=None):
    """zoom = (lo, hi): x range restricted to the high-statistics bins, linear y,
    data/MC panel 0.8-1.2 (file <var>_zoom.png)."""
    fig, axes = plt.subplots(2, 2, figsize=(20, 10.5), sharex="col",
                             gridspec_kw={"height_ratios": [3, 1], "hspace": 0.05})
    comps = {ch: components(var, ch, flav) for ch in CHANNELS}
    # one stack order for both channels (smallest at the bottom, from Zee + Zmm
    # together), so the two panels always stack in the same order
    mc = [k for k in list(BKG) + flav["dy"] if all(k in comps[ch] for ch in CHANNELS)]
    mc = sorted(mc, key=lambda k: sum(comps[ch][k].values().sum() for ch in CHANNELS))
    # fixed legend order, independent of the yields: Data, MC stat., VV, tt,
    # then DY from the heaviest flavour down (DY + b, DY + c, DY + light)
    legend_order = (["Data", "MC stat. unc."]
                    + [BKG[k][0] for k in ("VV", "ST", "tt") if k in BKG]
                    + [flav["label"][k] for k in flav["dy"][::-1]])
    for ax, rax, ch in zip(axes[0], axes[1], CHANNELS):
        comp = comps[ch]
        vals = [arrays(comp[k], var, zoom) for k in mc]
        edges = vals[0][2]
        tot = sum(v for v, _, _ in vals)
        totvar = sum(w for _, w, _ in vals)
        hep.histplot([v for v, _, _ in vals], edges, ax=ax, stack=True, histtype="fill",
                     color=[flav["color"].get(k, BKG.get(k, ("", ""))[1]) for k in mc],
                     label=[flav["label"].get(k, BKG.get(k, ("", ""))[0]) for k in mc])
        err = np.sqrt(totvar)
        ax.stairs(tot + err, edges, baseline=tot - err, fill=True, hatch="////",
                  facecolor="none", edgecolor="#555555", lw=0, label="MC stat. unc.")
        has_data = "data" in comp and var != "lhe_vpt"
        if has_data:
            d, _, _ = arrays(comp["data"], var, zoom)
            hep.histplot(d, edges, ax=ax, histtype="errorbar", color="black",
                         yerr=np.sqrt(d), label="Data")
        ax.set_ylabel("Events / bin")
        top = max(tot.max(), d.max() if has_data else 0, 1.0)
        # with the statistics box the highest point must stay below ~55% of the frame (box bottom at ~60%)
        peak = 0.55 if STATBOX and has_data else None
        if var == "z_mass" or zoom is not None or var in LINEAR:
            ax.set_ylim(0, top * (1 / peak if peak and var != "z_mass" else 1.5))
            if var in LINEAR and zoom is None:
                ax.set_ylim(0, top * (1 / peak if peak else 1.5))
        else:
            ax.set_yscale("log")
            ax.set_ylim(0.1, max(top * 80, 0.1 * (top / 0.1) ** (1 / peak)) if peak else top * 80)
        ax.text(0.04, 0.94, CH_LABEL[ch], transform=ax.transAxes, fontsize=20, va="top")
        if TAG_LABEL:
            ax.text(0.04, 0.86, TAG_LABEL, transform=ax.transAxes, fontsize=16, va="top")
        if STATBOX and has_data:
            ax.text(0.04, 0.80 if TAG_LABEL else 0.86, "\n".join(stat_lines(var, edges, d, tot, totvar)),
                    transform=ax.transAxes, va="top", ha="left", fontsize=12, family="DejaVu Sans Mono",
                    bbox=dict(boxstyle="round", facecolor="white", edgecolor="#888888", alpha=0.9), zorder=5)
        hdl, lab = ax.get_legend_handles_labels()
        byname = dict(zip(lab, hdl))
        keep = [n for n in legend_order if n in byname]
        ax.legend([byname[n] for n in keep], keep, fontsize=13 if len(keep) <= 7 else 11, loc="upper right", ncol=2,
                  columnspacing=1.0 if len(keep) <= 7 else 0.6, handlelength=2.0 if len(keep) <= 7 else 1.4)
        cms_label(ax, ch)
        xlabel = comp[mc[0]].axes[0].label
        ax.set_xlabel("")
        # data / MC, MC stat. band around 1
        with np.errstate(divide="ignore", invalid="ignore"):
            rel = np.where(tot > 0, err / tot, 0)
            rax.stairs(1 + rel, edges, baseline=1 - rel, fill=True, hatch="////",
                       facecolor="none", edgecolor="#555555", lw=0)
            if has_data:
                ratio = np.where(tot > 0, d / tot, np.nan)
                rerr = np.where(tot > 0, np.sqrt(d) / tot, np.nan)
                hep.histplot(ratio, edges, ax=rax, histtype="errorbar", color="black", yerr=rerr)
        rax.axhline(1, color="black", lw=1, ls="--")
        rax.set_ylim(*((0.8, 1.2) if zoom is not None else RRANGE.get(var, (0.5, 1.5))))
        rax.set_ylabel("Data / MC", fontsize=20)
        if var == "n_jet":
            rax.set_xticks(np.arange(6) + 0.5, ["0", "1", "2", "3", "4", "≥5"])
        rax.set_xlabel(xlabel)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.94, bottom=0.11, wspace=0.2)
    fig.savefig(os.path.join(plotdir, f"{var}{suffix}.png"), dpi=90)
    plt.close(fig)


VARS = ["z_mass", "z_pt", "lep0_pt", "lep1_pt", "jet_pt", "jet_eta", "jet_PNetB",
        "jet_PNetCvL", "jet_PNetCvB", "n_jet", "lhe_vpt"]
# kinematics added 2026-10-28 (only in outputs from that run on)
NEW_VARS = ["z_eta", "lep0_eta", "lep1_eta", "lep0_phi", "lep1_phi", "dR_ll", "dphi_ll",
            "jet_phi", "jet1_pt", "jet1_eta", "dR_jj", "dphi_jj", "m_jj", "dphi_zj", "dR_zj",
            "dR_lj_min", "pt_balance", "met_pt", "npv",
            # 2026-11-08: MET without the MET cut; DeepJet / RobustParT scores
            "met_pt_nm1"] + [f"jet_{t}{s}" for t in ("DeepJet", "RobustParT") for s in ("B", "CvL", "CvB")]
VARS += [v for v in NEW_VARS if all(v in o for c in camps for o in OUT[c].values())]
for var in VARS:
    stack(var, HADRON)
    stack(var, PARTON, "_parton")

# zoom on the high-statistics low end of the distributions (linear y, ratio 0.8-1.2)
ZOOM = {"z_pt": (0, 200), "lep0_pt": (30, 200), "lep1_pt": (20, 150), "jet_pt": (30, 200),
        "lhe_vpt": (0, 200), "jet1_pt": (30, 150), "met_pt_nm1": (0, 100), "npv": (10, 50),
        "m_jj": (0, 400), "pt_balance": (0, 2)}
for var, rng in ZOOM.items():
    if var in VARS:
        stack(var, HADRON, "_zoom", zoom=rng)

# MET > 50 study (ZBZC_MET=1, runs zbzc_run3_metxy / _metxy_nojer): slices of dphi_met,
# stage_dphi_met, stage_jany, met_phi_nm1 and recoil, standard stack, into plots/met/
MET_PLOTS = []
if os.environ.get("ZBZC_MET") == "1" and all("recoil" in o for c in camps for o in OUT[c].values()):
    for mb in ("0-50", "50-100", "100+"):
        tag = mb.replace("+", "plus")
        for obj in ("j1", "jmin", "z", "lep0", "lep1"):
            MET_PLOTS.append((f"dphi_met_{obj}_{tag}", "dphi_met", {"obj": obj, "metbin": mb}, True))
        for obj in ("z", "jany"):
            MET_PLOTS.append((f"stage_dphi_met_{obj}_{tag}", "stage_dphi_met",
                              {"obj": obj, "metbin": mb, "stage": sum}, True))
        MET_PLOTS.append((f"stage_jany_pt_{tag}", "stage_jany",
                          {"stage": sum, "metbin": mb, "dphireg": sum, "abseta": sum}, False))
        CROP[f"stage_jany_pt_{tag}"] = (15, 150)
        MET_PLOTS.append((f"stage_jany_abseta_{tag}", "stage_jany",
                          {"stage": sum, "metbin": mb, "dphireg": sum, "pt": sum}, True))
    for xy in ("noXY", "XY"):
        MET_PLOTS.append((f"met_phi_nm1_{xy}", "met_phi_nm1", {"xy": xy, "metbin": sum}, True))
        MET_PLOTS.append((f"met_phi_nm1_{xy}_50-100", "met_phi_nm1", {"xy": xy, "metbin": "50-100"}, True))
    zb = OUT[camps[0]][next(iter(OUT[camps[0]]))]["recoil"].axes["zpt"].edges
    for sel in ("Z", "Z+jet"):
        for comp in ("upar_qt", "uperp"):
            for i in range(len(zb) - 1):
                MET_PLOTS.append((f"recoil_{sel.replace('+', '')}_{comp}_qt{zb[i]:.0f}-{zb[i + 1]:.0f}", "recoil",
                                  {"sel": sel, "comp": comp, "zpt": i}, True))
    metdir = os.path.join(plotdir, "met")
    os.makedirs(metdir, exist_ok=True)
    plotdir_std = plotdir
    plotdir = metdir
    for name, hname, extra, linear in MET_PLOTS:
        SLICES[name] = (hname, extra)
        if name.endswith(("50-100", "100plus")):
            RRANGE[name] = (0.2, 1.6)
        if linear:
            LINEAR.add(name)
        stack(name, HADRON)
    plotdir = plotdir_std

# PNet CvL vs CvB per DY flavour and data, both channels summed, unit-normalized
fig, axes = plt.subplots(1, 4, figsize=(34, 8))
groups = {"DY + b": "b", "DY + c": "c", "DY + light": "l", "Data": "data"}
c2d = {ch: components("jet_CvL_CvB", ch, HADRON) for ch in CHANNELS}
for ax, (title, key) in zip(axes, groups.items()):
    hh = c2d["Zee"][key] + c2d["Zmm"][key]
    vals = hh.values()
    vals = vals / vals.sum() if vals.sum() > 0 else vals
    m = ax.pcolormesh(hh.axes[0].edges, hh.axes[1].edges, np.clip(vals.T, 1e-5, None),
                      norm=matplotlib.colors.LogNorm(1e-4, 1), cmap="viridis")
    fig.colorbar(m, ax=ax, label="fraction of jets")
    ax.set_xlabel("PNet CvL")
    ax.set_ylabel("PNet CvB")
    ax.text(0.04, 0.94, title, transform=ax.transAxes, fontsize=20, va="top", color="white")
    cms_label(ax, fontsize=13)
fig.tight_layout()
fig.savefig(os.path.join(plotdir, "jet_CvL_CvB.png"), dpi=90)
plt.close(fig)

# lepton eta-phi: data/MC per channel (both Z leptons; shows e.g. the 2023D BPix hole)
if all("lep_eta_phi" in o for c in camps for o in OUT[c].values()):
    fig, axes = plt.subplots(1, 2, figsize=(22, 8))
    for ax, ch in zip(axes, CHANNELS):
        comp = components("lep_eta_phi", ch, HADRON)
        # coarse cells (1.0 in eta x pi/4 in phi): ~1000 electrons per cell instead of ~50
        comp = {k: v[::hist.rebin(5), ::hist.rebin(4)] for k, v in comp.items()}
        mc = sum(comp[k] for k in list(BKG) + HADRON["dy"])
        d, m = comp["data"].values(), mc.values()
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(m > 0, d / (m * d.sum() / m.sum()), np.nan)
        e = comp["data"].axes
        im = ax.pcolormesh(e[0].edges, e[1].edges, r.T, cmap="RdBu_r", vmin=0.85, vmax=1.15)
        fig.colorbar(im, ax=ax, label="data / MC (MC normalised to data)")
        for i, x in enumerate(e[0].centers):
            for j, y in enumerate(e[1].centers):
                ax.text(x, y, f"{r[i, j]:.2f}", ha="center", va="center", fontsize=11)
        ax.set_xlabel(e[0].label)
        ax.set_ylabel(e[1].label)
        ax.set_title(CH_LABEL[ch], fontsize=20, loc="center", pad=28)
        cms_label(ax, ch, fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(plotdir, "lep_eta_phi_ratio.png"), dpi=90)
    plt.close(fig)

# ---------------------------------------------------------------- tables
NFILES = ("all files of every MC sample and data PD" if "full" in RUN
          else "20 files per MC sample and per data channel")
L = [f"Zb_Zc_ratio Run 3, AK4, {which} ({ERAS[which]}), 13.6 TeV, {NFILES}", ""]
L.append("== processed lumi [/pb] (brilcalc on the golden-JSON lumisections seen; 2023 x0.5 for the half PDs)")
L.append(f"{'campaign':14s}{'Zee':>10s}{'Zmm':>10s}")
for c in camps:
    L.append(f"{c:14s}{LUMI[c]['Zee']:10.2f}{LUMI[c]['Zmm']:10.2f}")
if len(camps) > 1:
    L.append(f"{'total':14s}{LUMI_TOT['Zee']:10.2f}{LUMI_TOT['Zmm']:10.2f}")
L.append("")

for c in camps:
    for ch in CHANNELS:
        steps = list(next(iter(OUT[c].values()))["cutflow_raw"][ch].keys())
        L.append(f"== {c} {ch}: raw events passing each step")
        L.append(f"{'dataset':22s}" + "".join(f"{s:>12s}" for s in steps))
        for ds, o in OUT[c].items():
            k = kind(ds)
            if k.startswith("data") and k != f"data_{ch}":
                continue
            short = ds.split("_TuneCP5")[0].replace("DYto2L-2Jets_MLL-50", "DY").replace("DY_", "DY")
            L.append(f"{short:22s}" + "".join(f"{o['cutflow_raw'][ch][s]:>12d}" for s in steps))
        L.append(f"-- {c} {ch}: MC sum(genWeight) scaled to lumi (no SFs) vs data, per step "
                 "(data PD is trigger-selected: data/MC means something from 'trigger' on)")
        mc = np.zeros(len(steps))
        dat = np.zeros(len(steps))
        for ds, o in OUT[c].items():
            k = kind(ds)
            if k in ("DY", "tt", "VV", "ST"):
                mc += np.array([o["cutflow"][ch][s] for s in steps]) * scale(c, ds, ch)
            elif k == f"data_{ch}":
                dat += np.array([o["cutflow_raw"][ch][s] for s in steps])
        L.append(f"{'MC':22s}" + "".join(f"{v:12.0f}" for v in mc))
        L.append(f"{'data':22s}" + "".join(f"{v:12.0f}" for v in dat))
        with np.errstate(divide="ignore", invalid="ignore"):
            L.append(f"{'data/MC':22s}" + "".join(f"{v:12.3f}" for v in dat / mc))
        L.append("")


def yield_table(flav, title):
    L.append(f"== {title}: yields after full selection (MC with all weights)")
    keys = flav["dy"] + list(BKG)
    L.append(f"{'':6s}" + "".join(f"{k:>10s}" for k in keys)
             + f"{'MC':>10s}{'data':>10s}{'data/MC':>10s}")
    for ch in CHANNELS:
        comp = components("jet_pt", ch, flav)
        y = [comp[k].sum(flow=True).value for k in keys]
        e2 = [comp[k].sum(flow=True).variance for k in keys]
        d = comp["data"].sum(flow=True).value if "data" in comp else 0
        mc = sum(y)
        L.append(f"{ch:6s}" + "".join(f"{v:10.1f}" for v in y)
                 + f"{mc:10.1f}{d:10.0f}{d / mc:10.3f}")
        L.append(f"{'  +-':6s}" + "".join(f"{np.sqrt(v):10.1f}" for v in e2)
                 + f"{np.sqrt(sum(e2)):10.1f}{np.sqrt(d):10.0f}"
                 + f"{d / mc * np.hypot(np.sqrt(d) / max(d, 1), np.sqrt(sum(e2)) / mc):10.3f}")
        if flav is HADRON:
            yb, yc = y[keys.index("b")], y[keys.index("c")]
            dy = sum(y[: len(flav["dy"])])
            L.append(f"{'  DY':6s} b frac {yb / dy:.3f}   c frac {yc / dy:.3f}   c/b {yc / yb:.2f}")
    L.append("")


yield_table(HADRON, "hadronFlavour")
yield_table(PARTON, "partonFlavour")

if TAG != "incl" and not ALLJETS and all("nevt_tag" in o for c in camps for o in OUT[c].values()):
    L.append(f"== {TAG}: raw tagged events and mean BTV SF of the leading jet per hadron flavour (MC),")
    WP = TAG.split("_")[-1]
    L.append(f"   and raw events in both the b-tag and the c-tag region at WP {WP}")
    for c in camps:
        for ch in CHANNELS:
            L.append(f"-- {c} {ch}")
            L.append(f"{'dataset':22s}" + "".join(f"{f'n_{f}':>10s}{f'SF_{f}':>8s}" for f in "bcl")
                     + f"{'n_tag':>10s}{'n_both':>10s}")
            for ds, o in OUT[c].items():
                k = kind(ds)
                if k.startswith("data") and k != f"data_{ch}":
                    continue
                short = ds.split("_TuneCP5")[0].replace("DYto2L-2Jets_MLL-50", "DY").replace("DY_", "DY")
                n, ssf = o["nevt_tag"][ch], o["sumsf_tag"][ch]
                row = ""
                for f in "bcl":
                    nf = n.get(f"{TAG}|{f}", 0)
                    row += f"{nf:10d}" + (f"{ssf[f'{TAG}|{f}'] / nf:8.3f}" if nf and not k.startswith("data") else f"{'':8s}")
                ntag = sum(v for key, v in n.items() if key.startswith(f"{TAG}|"))
                tg = "" if TAGGER == "PNet" else TAGGER
                nboth = sum(v for key, v in n.items() if key.startswith(f"btag{tg}_{WP}&ctag{tg}_{WP}|"))
                L.append(f"{short:22s}{row}{ntag:10d}{nboth:10d}")
            L.append("")

open(os.path.join(outdir, "yields.txt" if TAG == "incl" else f"yields_{TAG}.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
print("plots in", plotdir)
