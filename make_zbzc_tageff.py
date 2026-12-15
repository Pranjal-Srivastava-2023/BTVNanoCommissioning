"""MC b/c-tagging efficiency maps for the BTV fixed-WP method 1a (2026-12-15).

eps(pT, |eta|, flav) = N(jets of hadron flavour flav passing the WP) / N(all jets of flavour flav)
(btv-wiki PerformanceCalibration/fixedWPSFRecommendations), from the tageff histograms of workflow
Zb_Zc_ratio_v2_jmefull_eff: selected jet candidates (pT > 30, |eta| < 2.5, jet ID, lepton cleaning) of events
passing the full selection, no tag requirement, MC weight without any tag SF.

Samples are scaled by xsec * lumi[channel] / sumw (metadata/Zb_Zc_ratio_xsections_run3.json, lumi of the full
Summer22 run) and summed over the samples of a process group and over the two channels (ee + mumu).
Groups: DY (5 LHE pT(ll) slices), top (tt dilep + tt semilep + tW), VV (WW, WZ, ZZ), all MC.
Three estimators (see efficiency()): "sample" (nominal: unweighted jets, each sample weighted by its mean weight per
jet), "weighted" (full event weights, literal BTV definition, noisy for amc@NLO DY) and "raw" (plain pooled counts,
biased towards the high-pT(ll) DY slices). Binomial uncertainty with weights:
var = [(1-eps)^2 sum w^2(pass) + eps^2 sum w^2(fail)] / (sum w)^2.

Usage: python make_zbzc_tageff.py [run]   (default zbzc_run3_20f_tageff)
Output: hists_<run>/Summer22/tageff/
  maps/<group>_<jets>/<wp>.png           2D maps (sample-weighted counts), one figure per WP, b / c / light panels
  maps_weighted/<group>_all/<wp>.png     same with full event weights
  maps_raw/<group>_all/<wp>.png          same with plain pooled counts
  pt/<jets>/<wp>.png                     eps vs pT (|eta| integrated), groups overlaid
  all_vs_lead/<group>/<wp>.png           eps vs pT, all selected jets vs leading jet
  modes/<group>/<wp>.png                 eps vs pT, the three estimators
  tageff_Summer22.json                   all maps (eff = sample-weighted, eff_weighted, eff_raw, err, raw counts)
  tageff_summary.txt                     integrated efficiencies, three estimators
"""
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402
from coffea.util import load  # noqa: E402

plt.style.use(hep.style.CMS)
RUN = sys.argv[1] if len(sys.argv) > 1 else "zbzc_run3_20f_tageff"
C = "Summer22"
RD = os.environ.get("ZBZC_TAGEFF_DIR", f"hists_{RUN}/{C}")  # override: local tests
OD = f"{RD}/tageff"
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
LUMI = json.load(open("hists_zbzc_run3_full_v2jme/Summer22/lumi.json"))
CHANNELS = ["Zee", "Zmm"]
FLAV = [("b", "b jets"), ("c", "c jets"), ("l", "light jets")]
WP_NAME = {"L": "Loose", "M": "Medium", "T": "Tight"}
TAGGERS = ["RobustParT", "PNet", "DeepJet"]
GROUPS = {
    "DY": ("DYto2L",),
    "top": ("TTto2L2Nu", "TTtoLNu2Q", "TWminus", "TbarWplus"),
    "VV": ("WW_", "WZ_", "ZZ_"),
}
GROUP_LABEL = {"DY": "DY+jets", "top": r"$t\bar{t}$ + tW", "VV": "VV", "all": "all MC"}
GROUP_COLOR = {"DY": "#1f77b4", "top": "#d62728", "VV": "#2ca02c", "all": "black"}
JETS_LABEL = {"all": "all selected jets", "lead": "leading jet"}
MIN_RAW = 10  # cells with fewer raw denominator jets are greyed out

OUT = {}
for f in sorted(glob.glob(f"{RD}/zbzc_run3/zbzc_run3_*.coffea")):
    OUT.update(load(f))
if not OUT:
    sys.exit(f"no outputs in {RD}/zbzc_run3")
missing = [d for d in OUT if d not in XS]
if missing:
    sys.exit(f"no cross-section for {missing}")


def group_of(ds):
    for g, pre in GROUPS.items():
        if ds.startswith(pre):
            return g
    raise KeyError(ds)


H0 = next(iter(OUT.values()))["tageff"]
WPS = [w for w in H0.axes["wp"] if w != "all"]
PT = H0.axes["pt"].edges
ETA = H0.axes["abseta"].edges


def sums(group, jets, channels=CHANNELS):
    """{wp: [sum w, sum w^2, n, wbar n, wbar^2 n]} arrays [flav, pt, eta], summed over the group's samples and
    channels. w = event weight x xsec * lumi / sumw of the sample; n = unweighted jets; wbar = the sample's mean
    weight per jet in this channel (sum w / n over the whole map, denominator "all")."""
    acc = {}
    for ds, o in OUT.items():
        if group != "all" and group_of(ds) != group:
            continue
        for ch in channels:
            s = XS[ds] * LUMI[ch] / o["sumw"]
            h = o["tageff"][{"channel": ch, "jets": jets}]
            r = o["tageff_raw"][{"channel": ch, "jets": jets}]
            n_all = r[{"wp": "all"}].values().sum()
            wbar = h[{"wp": "all"}].values().sum() * s / n_all if n_all > 0 else 0.0
            for wp in ["all"] + WPS:
                v = np.stack([h[{"wp": wp, "flav": f}].values() for f, _ in FLAV]) * s
                v2 = np.stack([h[{"wp": wp, "flav": f}].variances() for f, _ in FLAV]) * s * s
                n = np.stack([r[{"wp": wp, "flav": f}].values() for f, _ in FLAV])
                a = acc.setdefault(wp, [0.0] * 5)
                for k, x in enumerate((v, v2, n, wbar * n, wbar * wbar * n)):
                    a[k] = a[k] + x
    return acc


# efficiency modes: indices of (sum, sum of squares) in the sums() entries
MODES = {"weighted": (0, 1), "raw": (2, 2), "sample": (3, 4)}
MODE_LABEL = {"weighted": "event weights", "raw": "plain counts", "sample": "sample-weighted counts"}


def efficiency(acc, wp, axis=None, mode="sample"):
    """(eff, err, raw den, raw num); axis=2 integrates |eta|, axis=(1, 2) everything.
    Modes (2026-12-15, 20-file test):
      "weighted": full event weights (xsec-scaled, all SFs but no tag SF) = the literal BTV definition. Noisy: the
                  DY slices differ ~1e4 in weight per event and amc@NLO has negative weights, so a few inclusive-DY
                  jets (LHE pT(ll) < 100) decide sparse high-pT cells (e.g. 187 % +- 329 %).
      "raw":      unweighted jets of all samples pooled. Biased: at fixed jet pT the efficiency depends on the DY
                  slice (b-tag T b jets 100-140 GeV: 80.7 % inclusive ... 72.3 % PTLL-600), and pooling
                  over-weights the high-pT(ll) slices.
      "sample":   (nominal) unweighted jets, each sample weighted by its mean weight per jet (wbar): the
                  cross-section mix of the slices is kept, the per-event sign noise removed; always in [0, 1]."""
    def red(x):
        return x if axis is None else x.sum(axis=axis)
    i, i2 = MODES[mode]
    A, A2, NA = red(acc["all"][i]), red(acc["all"][i2]), red(acc["all"][2])
    P, P2, NP = red(acc[wp][i]), red(acc[wp][i2]), red(acc[wp][2])
    with np.errstate(divide="ignore", invalid="ignore"):
        eff = np.where(A > 0, P / A, np.nan)
        var = ((1 - eff) ** 2 * P2 + eff ** 2 * np.clip(A2 - P2, 0, None)) / A ** 2
    return eff, np.sqrt(var), NA, NP


def wp_title(wp):
    kind, rest = wp[:4], wp[4:]
    tagger, w = rest.rsplit("_", 1)
    return f"{tagger} {kind[0]}-tag {WP_NAME[w]}", kind


def label(ax, text):
    hep.cms.label(llabel="Simulation Preliminary", rlabel="2022 C-D (13.6 TeV)", ax=ax, fontsize=15)
    ax.set_title(text, fontsize=14, pad=34, loc="left")


def map_figure(acc, wp, group, jets, path, mode="sample"):
    title, kind = wp_title(wp)
    eff, err, NA, _ = efficiency(acc, wp, mode=mode)
    fig, axes = plt.subplots(1, 3, figsize=(27, 8.5))
    nx, ny = len(PT) - 1, len(ETA) - 1
    for i, (ax, (f, flab)) in enumerate(zip(axes, FLAV)):
        e = eff[i]
        tagged = (kind == "btag" and f == "b") or (kind == "ctag" and f == "c")
        what = "efficiency" if tagged else "mistag rate"
        vmax = np.nanmax(np.where(NA[i] >= MIN_RAW, e, np.nan)) if np.any(NA[i] >= MIN_RAW) else 1.0
        vmax = min(vmax, 1.0) if np.isfinite(vmax) and vmax > 0 else 1.0
        m = ax.pcolormesh(np.arange(nx + 1), np.arange(ny + 1), np.where(NA[i] >= MIN_RAW, e, np.nan).T,
                          cmap="viridis", vmin=0, vmax=vmax)
        cb = fig.colorbar(m, ax=ax, pad=0.01)
        cb.set_label(f"{flab} {what}", fontsize=16)
        cb.ax.tick_params(labelsize=13)
        for ix in range(nx):
            for iy in range(ny):
                if NA[i][ix, iy] < MIN_RAW:
                    ax.add_patch(plt.Rectangle((ix, iy), 1, 1, color="0.85"))
                    ax.text(ix + 0.5, iy + 0.5, f"n={int(NA[i][ix, iy])}", ha="center", va="center", fontsize=9)
                    continue
                v, u = e[ix, iy], err[i][ix, iy]
                txt = f"{100 * v:.1f}\n±{100 * u:.1f}" if v >= 0.01 else f"{100 * v:.2f}\n±{100 * u:.2f}"
                col = "white" if v < 0.6 * vmax else "black"
                ax.text(ix + 0.5, iy + 0.5, txt, ha="center", va="center", fontsize=10, color=col)
        ax.set_xticks(np.arange(nx + 1))
        ax.set_xticklabels([f"{x:g}" for x in PT], fontsize=12)
        ax.set_yticks(np.arange(ny + 1))
        ax.set_yticklabels([f"{x:g}" for x in ETA], fontsize=12)
        ax.set_xlabel(r"jet $p_T$ [GeV]", fontsize=16)
        ax.set_ylabel(r"jet $|\eta|$", fontsize=16)
        mlab = ", " + MODE_LABEL[mode]
        label(ax, f"{title}: {flab} {what} [%]\n{GROUP_LABEL[group]}, {JETS_LABEL[jets]}, ee + $\\mu\\mu${mlab}")
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)


def centres():
    return 0.5 * (PT[1:] + PT[:-1]), 0.5 * (PT[1:] - PT[:-1])


def pt_figure(curves, wp, path, subtitle, mode="sample", extra=()):
    """curves: [(label, color, acc)] (+ extra: [(label, color, acc, mode)]); eps vs pT per flavour, |eta|
    integrated."""
    curves = [(lab, col, acc, mode) for lab, col, acc in curves] + list(extra)
    title, kind = wp_title(wp)
    x, xe = centres()
    fig, axes = plt.subplots(1, 3, figsize=(24, 7.5))
    for i, (ax, (f, flab)) in enumerate(zip(axes, FLAV)):
        tagged = (kind == "btag" and f == "b") or (kind == "ctag" and f == "c")
        for k, (lab, col, acc, md) in enumerate(curves):
            eff, err, NA, _ = efficiency(acc, wp, axis=2, mode=md)
            ok = NA[i] >= MIN_RAW
            dx = (k - (len(curves) - 1) / 2) * 0.03 * x
            ax.errorbar((x + dx)[ok], eff[i][ok], yerr=err[i][ok], xerr=xe[ok], fmt="o", ms=5, color=col,
                        label=lab, capsize=0, lw=1.3)
        ax.set_xscale("log")
        ax.set_xlim(PT[0], PT[-1])
        ax.set_xlabel(r"jet $p_T$ [GeV]", fontsize=16)
        ax.set_ylabel(f"{flab} {'efficiency' if tagged else 'mistag rate'}", fontsize=16)
        ax.set_ylim(bottom=0)
        ax.legend(fontsize=13, loc="best")
        ax.tick_params(labelsize=13)
        label(ax, f"{title}, {subtitle}, $|\\eta| < 2.5$, ee + $\\mu\\mu$")
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)


def tolist(a):
    return [[None if not np.isfinite(v) else round(float(v), 6) for v in row] for row in a]


os.makedirs(OD, exist_ok=True)
groups = [g for g in list(GROUPS) + ["all"] if g == "all" or any(group_of(d) == g for d in OUT)]
ACC = {(g, j): sums(g, j) for g in groups for j in ("all", "lead")}
J = {"pt_edges": list(map(float, PT)), "abseta_edges": list(map(float, ETA)), "run": RUN, "campaign": C,
     "definition": "eps = N(flav jets passing WP) / N(flav jets), all selected jets (pT>30, |eta|<2.5, ID, lepton "
                   "cleaning) of fully selected Z+jet events, no tag requirement. eff: unweighted jets, each sample "
                   "weighted by its mean weight per jet (xsec-scaled, all SFs but no tag SF); eff_weighted: full "
                   "event weights; eff_raw: plain pooled jet counts. ee+mumu summed (per channel under 'channels')",
     "maps": {}}
summary = [f"Integrated MC tagging efficiencies [%], run {RUN}, ee + mumu (raw jets in the denominator in brackets)",
           "sample = sample-weighted counts (nominal); weighted = full event weights; raw = plain pooled counts"]
for (g, j), acc in ACC.items():
    os.makedirs(f"{OD}/maps/{g}_{j}", exist_ok=True)
    if j == "all":
        for m in ("weighted", "raw"):
            os.makedirs(f"{OD}/maps_{m}/{g}_{j}", exist_ok=True)
    chan = {ch: sums(g, j, [ch]) for ch in CHANNELS}
    for wp in WPS:
        map_figure(acc, wp, g, j, f"{OD}/maps/{g}_{j}/{wp}.png")
        if j == "all":
            for m in ("weighted", "raw"):
                map_figure(acc, wp, g, j, f"{OD}/maps_{m}/{g}_{j}/{wp}.png", mode=m)
        eff, err, NA, NP = efficiency(acc, wp)
        other = {m: efficiency(acc, wp, mode=m)[:2] for m in ("weighted", "raw")}
        for f_i, (f, _) in enumerate(FLAV):
            d = {"eff": tolist(eff[f_i]), "err": tolist(err[f_i]),
                 "n_raw_den": NA[f_i].astype(int).tolist(), "n_raw_num": NP[f_i].astype(int).tolist()}
            for m, (e2, u2) in other.items():
                d[f"eff_{m}"], d[f"err_{m}"] = tolist(e2[f_i]), tolist(u2[f_i])
            d["channels"] = {}
            for ch in CHANNELS:
                e2, u2, _, _ = efficiency(chan[ch], wp)
                d["channels"][ch] = {"eff": tolist(e2[f_i]), "err": tolist(u2[f_i])}
            J["maps"].setdefault(g, {}).setdefault(j, {}).setdefault(wp, {})[f] = d
    glab = GROUP_LABEL[g].replace("$", "").replace("\\bar{t}", "tbar")
    for mode in ("sample", "weighted", "raw"):
        summary.append(f"\n== {glab}, {JETS_LABEL[j]}, {mode}")
        summary.append(f"{'WP':<20}" + "".join(f"{lab:>27}" for _, lab in FLAV))
        for wp in WPS:
            eff, err, NA, _ = efficiency(acc, wp, axis=(1, 2), mode=mode)
            summary.append(f"{wp:<20}" + "".join(
                f"{100 * eff[i]:>9.3f} ±{100 * err[i]:6.3f} ({int(NA[i]):>8})" if NA[i] else f"{'-':>27}"
                for i in range(3)))
for j in ("all", "lead"):
    os.makedirs(f"{OD}/pt/{j}", exist_ok=True)
    for wp in WPS:
        pt_figure([(GROUP_LABEL[g], GROUP_COLOR[g], ACC[(g, j)]) for g in groups], wp, f"{OD}/pt/{j}/{wp}.png",
                  JETS_LABEL[j])
for g in groups:
    os.makedirs(f"{OD}/all_vs_lead/{g}", exist_ok=True)
    os.makedirs(f"{OD}/modes/{g}", exist_ok=True)
    for wp in WPS:
        pt_figure([("all selected jets", "black", ACC[(g, "all")]), ("leading jet", "#ff7f0e", ACC[(g, "lead")])],
                  wp, f"{OD}/all_vs_lead/{g}/{wp}.png", GROUP_LABEL[g])
        pt_figure([], wp, f"{OD}/modes/{g}/{wp}.png", f"{GROUP_LABEL[g]}, all jets",
                  extra=[(MODE_LABEL[m], c, ACC[(g, "all")], m) for m, c in
                         (("sample", "black"), ("weighted", "#d62728"), ("raw", "#9467bd"))])
json.dump(J, open(f"{OD}/tageff_Summer22.json", "w"), indent=1)
open(f"{OD}/tageff_summary.txt", "w").write("\n".join(summary) + "\n")
print("\n".join(summary))
print(f"wrote {OD}: {len(groups)} groups x 2 jet choices x {len(WPS)} WPs")
