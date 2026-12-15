"""SF up/down uncertainties of the full Summer22 run (workflow Zb_Zc_ratio_full, sys_* histograms).

Reads hists_<RUN>/<campaign>/zbzc_run3/zbzc_run3_*.coffea (merged by zbzc_condor_chunks.py merge) and
lumi.json; MC scaled by xsec * lumi[channel] / sumw like plot_zbzc_run3.py. For every channel
(Zee, Zmm) and tag region (incl, btag<Tagger>_<WP>, ctag<Tagger>_<WP>):

- syst/syst_table.txt + syst.json: relative change of the MC yield (total, DY + b, DY + c,
  DY + light, tt, VV) and of data/MC for each SF source Up / Down, and the total (sum in
  quadrature of the larger shift per direction); plus the change of the MC b-tag / c-tag
  yield ratio per source (both regions moved together).
- syst/plots/<var>_<ch>_<region>.png: data vs stacked MC (DY + b / c / light, tt, VV) with the
  band = SF uncertainty (quadrature over sources) + MC stat.; lower panel data/MC.
- syst/plots/shifts_<var>_<ch>_<region>.png: relative shift of the total MC per source and bin.

Usage: ZBZC_RUN=zbzc_run3_full python plot_zbzc_syst.py [Summer22]
"""
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
from coffea.util import load

hep.style.use("CMS")

CAMP = sys.argv[1] if len(sys.argv) > 1 else "Summer22"
RUN = os.environ.get("ZBZC_RUN", "zbzc_run3_full")
D = f"hists_{RUN}/{CAMP}"
OD = f"{D}/syst"
os.makedirs(f"{OD}/plots", exist_ok=True)
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
LUMI = json.load(open(f"{D}/lumi.json"))
CHANNELS = ["Zee", "Zmm"]
CH_LABEL = {"Zee": r"Z$\to$ee", "Zmm": r"Z$\to\mu\mu$"}
VARS = {"sys_jet_pt": "pt", "sys_jet_eta": "eta", "sys_z_pt": "pt", "sys_lep0_pt": "pt", "sys_met_pt": "pt"}
SOURCE_LABEL = {"pu": "pileup", "muID": "muon ID", "muIso": "muon iso", "eleID": "electron ID",
                "eleReco": "electron reco", "trig": "trigger", "zpt": "DY Z pT weight",
                "tagB": "tag SF b jets", "tagC": "tag SF c jets", "tagL": "tag SF light jets"}

OUT = {}
for f in sorted(glob.glob(f"{D}/zbzc_run3/zbzc_run3_*.coffea")):
    OUT.update(load(f))
if not OUT:
    sys.exit(f"no outputs in {D}/zbzc_run3")
h0 = next(o["sys_jet_pt"] for ds, o in OUT.items() if not ds.startswith(("Muon", "SingleMuon", "EGamma")))
SYSTS = list(h0.axes["syst"])
SOURCES = sorted({s[:-2] for s in SYSTS if s.endswith("Up")}, key=list(SOURCE_LABEL).index)
REGIONS = list(h0.axes["tag"])
BREG = next((r for r in REGIONS if r.startswith("btag")), None)
CREG = next((r for r in REGIONS if r.startswith("ctag")), None)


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


COMPS = ["DY_l", "DY_c", "DY_b", "tt", "VV", "ST"]
LABEL = {"DY_l": "DY + light", "DY_c": "DY + c", "DY_b": "DY + b", "tt": r"$t\bar{t}$ (2L2Nu)",
         "VV": "VV (WW, WZ, ZZ)", "ST": ST_LABEL}
COLOR = {"DY_l": "#9e9e9e", "DY_c": "#7fb3e6", "DY_b": "#f2a65a", "tt": "#8e44ad", "VV": "#16a085", "ST": ST_COLOR}
LABEL["tt"] = tt_label(OUT)


def vals(x):
    """(values, variances) with the underflow added to the first and the overflow to the last bin,
    so the yields count every selected event (jets above the last edge included)."""
    out = []
    for a in (x.values(flow=True), x.variances(flow=True)):
        a = a.copy()
        a[1] += a[0]
        a[-2] += a[-1]
        out.append(a[1:-1])
    return tuple(out)


def get(var, ch, reg):
    """{component: {syst: (values, variances)}} for MC, data: (values, variances); edges."""
    mc, data, edges = {}, None, None
    for ds, o in OUT.items():
        k = kind(ds)
        h = o[var][{"channel": ch, "tag": reg}]
        edges = h.axes[-1].edges
        if k.startswith("data"):
            if k == f"data_{ch}":
                v = vals(h[{"flav": sum, "syst": "nominal"}])
                data = v if data is None else (data[0] + v[0], data[1] + v[1])
            continue
        sc = XS[ds] * LUMI[ch] / o["sumw"]
        parts = {f"DY_{f}": h[{"flav": f}] for f in ("l", "c", "b")} if k == "DY" else {k: h[{"flav": sum}]}
        for comp, hh in parts.items():
            d = mc.setdefault(comp, {})
            for s in SYSTS:
                v, w2 = vals(hh[{"syst": s}])
                v, w2 = v * sc, w2 * sc * sc
                d[s] = (v, w2) if s not in d else (d[s][0] + v, d[s][1] + w2)
    return mc, data, edges


def total(mc, s, comps=COMPS):
    return sum(mc[c][s][0] for c in comps if c in mc)


def band(mc):
    """per bin: (up, down) SF uncertainty of the total MC (quadrature over sources) and the
    per-source relative shifts."""
    nom = total(mc, "nominal")
    up2, dn2, rel = np.zeros_like(nom), np.zeros_like(nom), {}
    for src in SOURCES:
        du, dd = total(mc, src + "Up") - nom, total(mc, src + "Down") - nom
        up2 += np.maximum(np.maximum(du, dd), 0) ** 2
        dn2 += np.minimum(np.minimum(du, dd), 0) ** 2
        rel[src] = (np.divide(du, nom, out=np.zeros_like(nom), where=nom > 0),
                    np.divide(dd, nom, out=np.zeros_like(nom), where=nom > 0))
    return np.sqrt(up2), np.sqrt(dn2), rel


# ---------------- table ----------------
L, J = [], {}
L.append(f"SF up/down uncertainties, {CAMP}, run {RUN}, all selection cuts, leading-jet tag regions.")
L.append("Numbers: relative change in % of the scaled MC yield (Up / Down) per source; data/MC column = change of")
L.append("data/MC (= -MC change). 'total' = quadrature sum of the larger upward / downward shift per source.")
L.append("MC yields integrate sys_jet_pt with under/overflow (every selected event); in the plots the")
L.append("overflow is added to the last bin.")
for ch in CHANNELS:
    for reg in REGIONS:
        mc, data, _ = get("sys_jet_pt", ch, reg)
        cols = ["total MC", "DY_b", "DY_c", "DY_l", "tt", "VV", "ST"]
        sel = {"total MC": COMPS, "DY_b": ["DY_b"], "DY_c": ["DY_c"], "DY_l": ["DY_l"], "tt": ["tt"], "VV": ["VV"], "ST": ["ST"]}

        def y(s, comps):
            return float(sum(mc[c][s][0].sum() for c in comps if c in mc))

        nomy = {c: y("nominal", sel[c]) for c in cols}
        ndata = float(data[0].sum()) if data is not None else 0.0
        L.append("")
        L.append(f"== {ch} {reg}: data {ndata:.0f}, MC {nomy['total MC']:.1f} (DY+b {nomy['DY_b']:.1f}, "
                 f"DY+c {nomy['DY_c']:.1f}, DY+l {nomy['DY_l']:.1f}, tt {nomy['tt']:.1f}, VV {nomy['VV']:.1f}, ST {nomy['ST']:.1f}), "
                 f"data/MC {ndata / nomy['total MC']:.4f}")
        L.append(f"   {'source':18s}" + "".join(f"{c:>17s}" for c in cols))
        J.setdefault(ch, {})[reg] = {"data": ndata, "mc": nomy, "sources": {}}
        tot_u = {c: 0.0 for c in cols}
        tot_d = {c: 0.0 for c in cols}
        for src in SOURCES:
            row, js = f"   {SOURCE_LABEL[src]:18s}", {}
            for c in cols:
                u = y(src + "Up", sel[c]) / nomy[c] - 1 if nomy[c] else 0.0
                d = y(src + "Down", sel[c]) / nomy[c] - 1 if nomy[c] else 0.0
                tot_u[c] += max(u, d, 0) ** 2
                tot_d[c] += min(u, d, 0) ** 2
                row += f"   {100 * u:+6.2f}/{100 * d:+6.2f}"
                js[c] = [u, d]
            L.append(row)
            J[ch][reg]["sources"][src] = js
        L.append(f"   {'total':18s}" + "".join(f"   {100 * np.sqrt(tot_u[c]):+6.2f}/{-100 * np.sqrt(tot_d[c]):+6.2f}"
                                             for c in cols))
        J[ch][reg]["total"] = {c: [np.sqrt(tot_u[c]), -np.sqrt(tot_d[c])] for c in cols}
    # b-tag / c-tag MC yield ratio per WP (key "ratio_b_over_c" = the first WP, e.g. L; "ratio_b_over_c_<WP>")
    for breg in [r for r in REGIONS if r.startswith("btag")]:
        creg = "c" + breg[1:]
        if creg not in REGIONS:
            continue
        wp = breg.split("_")[-1]
        # all-jet method 1a regions (btagAll...): own keys "ratio_b_over_c_All_<WP>"
        key = "ratio_b_over_c" if breg == BREG else f"ratio_b_over_c_{'All_' if 'All' in breg else ''}{wp}"
        mb, _, _ = get("sys_jet_pt", ch, breg)
        mcc, _, _ = get("sys_jet_pt", ch, creg)
        r0 = total(mb, "nominal").sum() / total(mcc, "nominal").sum()
        L.append("")
        L.append(f"== {ch}: MC yield ratio {breg} / {creg} = {r0:.4f}; change in % per source (Up / Down):")
        J[ch][key] = {"nominal": r0}
        tu = td = 0.0
        for src in SOURCES:
            u = (total(mb, src + "Up").sum() / total(mcc, src + "Up").sum()) / r0 - 1
            d = (total(mb, src + "Down").sum() / total(mcc, src + "Down").sum()) / r0 - 1
            tu += max(u, d, 0) ** 2
            td += min(u, d, 0) ** 2
            L.append(f"   {SOURCE_LABEL[src]:18s}   {100 * u:+6.2f}/{100 * d:+6.2f}")
            J[ch][key][src] = [u, d]
        L.append(f"   {'total':18s}   {100 * np.sqrt(tu):+6.2f}/{-100 * np.sqrt(td):+6.2f}")
        J[ch][key]["total"] = [np.sqrt(tu), -np.sqrt(td)]
open(f"{OD}/syst_table.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{OD}/syst.json", "w"), indent=1)
print("\n".join(L))

# ---------------- plots ----------------
XLABEL = {"sys_jet_pt": r"Leading AK4 jet $p_T$ [GeV]", "sys_jet_eta": r"Leading AK4 jet $\eta$",
          "sys_z_pt": r"$p_T^{\ell\ell}$ [GeV]", "sys_lep0_pt": r"Leading lepton $p_T$ [GeV]",
          "sys_met_pt": r"PUPPI $p_T^{miss}$ [GeV]"}
XMAX = {"sys_z_pt": 500, "sys_lep0_pt": 400}
REG_LABEL = {r: ("no tag requirement" if r == "incl" else
                 f">= 1 {r[0]}-tagged jet ({r[7:].split('_')[0]} {r.split('_')[-1]}, w_SF)" if r[4:].startswith("All")
                 else f"{r[0]}-tagged jet ({r[4:].split('_')[0]} {r.split('_')[-1]})") for r in REGIONS}
for var in VARS:
    for ch in CHANNELS:
        for reg in REGIONS:
            mc, data, e = get(var, ch, reg)
            nom = total(mc, "nominal")
            stat2 = sum(mc[c]["nominal"][1] for c in COMPS if c in mc)
            up, dn, rel = band(mc)
            eu, ed = np.sqrt(up ** 2 + stat2), np.sqrt(dn ** 2 + stat2)
            fig, (ax, rx) = plt.subplots(2, 1, figsize=(10, 10), gridspec_kw={"height_ratios": (3, 1)}, sharex=True)
            order = sorted([c for c in COMPS if c in mc], key=lambda c: mc[c]["nominal"][0].sum())
            hep.histplot([mc[c]["nominal"][0] for c in order], e, stack=True, histtype="fill", ax=ax,
                         label=[LABEL[c] for c in order], color=[COLOR[c] for c in order])
            ax.stairs(nom + eu, e, baseline=nom - ed, fill=True, hatch="///", facecolor="none",
                      edgecolor="k", linewidth=0, label="SF syst. + MC stat.")
            if data is not None:
                hep.histplot(data[0], e, yerr=np.sqrt(data[1]), histtype="errorbar", color="k", ax=ax, label="Data")
                r = np.divide(data[0], nom, out=np.full_like(nom, np.nan), where=nom > 0)
                rerr = np.divide(np.sqrt(data[1]), nom, out=np.zeros_like(nom), where=nom > 0)
                rx.errorbar(0.5 * (e[1:] + e[:-1]), r, yerr=rerr, fmt="o", color="k", ms=4)
            ok = nom > 0
            rx.stairs(np.where(ok, 1 + eu / np.where(ok, nom, 1), 1), e,
                      baseline=np.where(ok, 1 - ed / np.where(ok, nom, 1), 1), fill=True, color="#bbbbbb",
                      alpha=0.6, label="SF syst. + MC stat.")
            rx.stairs(np.where(ok, 1 + up / np.where(ok, nom, 1), 1), e,
                      baseline=np.where(ok, 1 - dn / np.where(ok, nom, 1), 1), fill=True, color="#e67e22",
                      alpha=0.5, label="SF syst.")
            rx.axhline(1, color="k", lw=0.8)
            rx.set_ylim(0.5, 1.5)
            rx.set_ylabel("Data / MC")
            rx.set_xlabel(XLABEL[var])
            rx.legend(fontsize=13, ncol=2, loc="upper left")
            if var != "sys_jet_eta":
                ax.set_yscale("log")
                ax.set_ylim(max(1e-1, nom[nom > 0].min() * 0.3) if (nom > 0).any() else 0.1, nom.max() * 300)
            else:
                ax.set_ylim(0, nom.max() * 1.6)
            if var in XMAX:
                ax.set_xlim(e[0], XMAX[var])
            ax.set_ylabel("Events / bin")
            ax.legend(fontsize=13, ncol=1, loc="upper right")
            ax.text(0.03, 0.95, f"{CH_LABEL[ch]}\n{REG_LABEL[reg]}", transform=ax.transAxes, fontsize=16, va="top")
            hep.cms.label("Preliminary", data=True, lumi=round(LUMI[ch] / 1000, 2), com=13.6, ax=ax, fontsize=18)
            fig.savefig(f"{OD}/plots/{var[4:]}_{ch}_{reg}.png", dpi=110, bbox_inches="tight")
            plt.close(fig)

            fig, ax = plt.subplots(figsize=(10, 6.5))
            cmap = plt.get_cmap("tab10")
            # y range from the bins with a relative MC stat. error < 20 % (sparse tail bins with
            # negative-weight cancellations otherwise set the scale)
            good = (nom > 0) & (np.sqrt(stat2) < 0.2 * np.abs(nom))
            ymax = 1.0
            for i, src in enumerate(SOURCES):
                u, d = rel[src]
                if np.max(np.abs(np.r_[u, d])) < 1e-6:
                    continue
                ax.stairs(100 * u, e, color=cmap(i), lw=1.8, label=SOURCE_LABEL[src])
                ax.stairs(100 * d, e, color=cmap(i), lw=1.8, ls="--")
                if good.any():
                    ymax = max(ymax, 100 * np.max(np.abs(np.r_[u[good], d[good]])))
            ax.set_ylim(-1.5 * ymax, 1.8 * ymax)
            ax.axhline(0, color="k", lw=0.8)
            ax.set_xlabel(XLABEL[var])
            ax.set_ylabel("Shift of total MC [%]")
            ax.text(0.99, 0.02, "solid: Up, dashed: Down; y range from bins with MC stat. < 20 %",
                    transform=ax.transAxes, ha="right", fontsize=11)
            if var in XMAX:
                ax.set_xlim(e[0], XMAX[var])
            ax.legend(fontsize=12, ncol=3)
            ax.set_title(f"{CH_LABEL[ch]}, {REG_LABEL[reg]}", fontsize=16)
            fig.savefig(f"{OD}/plots/shifts_{var[4:]}_{ch}_{reg}.png", dpi=110, bbox_inches="tight")
            plt.close(fig)
print(f"wrote {OD}/syst_table.txt, syst.json, plots/")
