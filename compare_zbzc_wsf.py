"""Leading-jet tag regions (BTV SF of the leading jet) vs all-jet regions (BTV method 1a weight w_SF), same run.

Run zbzc_run3_full_wsf (workflow Zb_Zc_ratio_v2_jmefull_wsf, 2026-12-15): regions "<k>tagRobustParT_<WP>" = leading jet
tagged, MC x SF of that jet (as in all earlier runs); "<k>tagAllRobustParT_<WP>" = >= 1 of all selected jets tagged,
MC x w_SF = prod(tagged) SF x prod(untagged) (1 - SF eps) / (1 - eps) with the full-statistics MC efficiency maps.
Per channel and region: data, MC, data/MC (stat.), MC fractions by LEADING-jet flavour, fraction of the data kept by
the tag, data/MC slopes vs pT(ll) and leading-jet pT; b-tag / c-tag yield ratio per WP for both region types with the
SF uncertainty (syst/syst.json); closure of w_SF (wsf_closure: >= 1 tag + 0 tag, both x w_SF, vs all events; MC,
xsec-scaled) per flavour; MC event-flavour fractions in the all-jet regions (any b jet > any c jet > light).

Usage:  python compare_zbzc_wsf.py [run dir]   (default hists_zbzc_run3_full_wsf/Summer22)
Output: <run dir>/wsf_vs_lead/{compare.txt, compare.json, datamc_regions.png, bc_ratio.png}
"""
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from coffea.util import load  # noqa: E402

RD = sys.argv[1] if len(sys.argv) > 1 else "hists_zbzc_run3_full_wsf/Summer22"
OD = f"{RD}/wsf_vs_lead"
os.makedirs(OD, exist_ok=True)
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
CH = {"Zee": "Z→ee", "Zmm": "Z→μμ"}
FIT = {"z_pt": (0, 400), "jet_pt": (30, 300)}
COMP = ("b", "c", "l", "bkg")
WPS = "LMT"
LEAD = {f"{k}{wp}": f"{k}tagRobustParT_{wp}" for k in "bc" for wp in WPS}
ALL = {f"{k}{wp}": f"{k}tagAllRobustParT_{wp}" for k in "bc" for wp in WPS}


def kind(ds):
    if ds.startswith("DYto2L"):
        return "DY"
    if ds.startswith(("TTto", "WW", "WZ", "ZZ", "TBbar", "TbarB", "TWminus", "TbarWplus")):
        return "bkg"
    return "data_Zmm" if ds.startswith(("Muon", "SingleMuon")) else "data_Zee"


OUT = {}
for f in sorted(glob.glob(f"{RD}/zbzc_run3/zbzc_run3_*.coffea")):
    OUT.update(load(f))
LUMI = json.load(open(f"{RD}/lumi.json"))
SY = json.load(open(f"{RD}/syst/syst.json")) if os.path.exists(f"{RD}/syst/syst.json") else {}


def scale(ds, ch):
    return XS[ds] * LUMI[ch] / OUT[ds]["sumw"]


def arrays(var, ch, reg):
    """{comp: (values, variances)} incl. flow folded into the edge bins, + edges (comp: DY by leading-jet flavour)."""
    res, edges = {k: [0, 0] for k in COMP + ("data",)}, None
    for ds, o in OUT.items():
        k = kind(ds)
        h = o[var][{"channel": ch, "tag": reg, "pflav": sum}]
        edges = h.axes[-1].edges
        if k.startswith("data") and k != f"data_{ch}":
            continue
        sc = 1.0 if k.startswith("data") else scale(ds, ch)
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


L, J = [f"run dir {RD}; lumi Zee {LUMI['Zee']:.1f} /pb, Zmm {LUMI['Zmm']:.1f} /pb",
        "lead = leading jet tagged, MC x SF of the leading jet; all = >= 1 selected jet tagged, MC x w_SF (method 1a)",
        ""], {}
for ch in CH:
    J[ch] = {}
    L.append(f"== {ch}: all cuts; fractions of the MC by LEADING-jet flavour; kept = data in region / data, no tag")
    L.append(f"{'region':22s}{'data':>9s}{'MC':>11s}{'data/MC':>17s}{'DY+b':>7s}{'DY+c':>7s}{'DY+l':>7s}"
             f"{'tt+VV':>7s}{'kept':>7s}{'slope pT(ll)':>16s}{'slope jet pT':>16s}")
    d0 = np.sum(arrays("jet_pt", ch, "incl")[0]["data"][0])
    for reg in ["incl"] + [r for key in LEAD for r in (LEAD[key], ALL[key])]:
        a, e = arrays("jet_pt", ch, reg)
        az, ez = arrays("z_pt", ch, reg)
        d, dv = np.sum(a["data"][0]), np.sum(a["data"][1])
        m, mv = sum(np.sum(a[k][0]) for k in COMP), sum(np.sum(a[k][1]) for k in COMP)
        r = d / m
        re = r * np.sqrt(dv / d ** 2 + mv / m ** 2)
        fr = {k: np.sum(a[k][0]) / m for k in COMP}
        sz, sj = slope("z_pt", az, ez), slope("jet_pt", a, e)
        L.append(f"{reg:22s}{d:9.0f}{m:11.1f}{r:10.4f}+-{re:.4f}" + "".join(f"{fr[k]:7.3f}" for k in COMP)
                 + f"{d / d0:7.3f}{sz[0]:+9.1f}+-{sz[1]:.1f}{sj[0]:+9.1f}+-{sj[1]:.1f}")
        J[ch][reg] = dict(data=d, mc=m, r=r, re=re, frac=fr, kept=d / d0, slope_zpt=sz, slope_jetpt=sj)
    L.append("")
    L.append(f"-- {ch}: b-tag / c-tag yield ratio per WP: data, MC, data/MC (stat.), MC SF uncertainty on the ratio")
    for wp in WPS:
        for typ, regs, skey in (("lead", LEAD, f"ratio_b_over_c{'' if wp == 'L' else '_' + wp}"),
                                ("all", ALL, f"ratio_b_over_c_All_{wp}")):
            b, c = J[ch][regs[f"b{wp}"]], J[ch][regs[f"c{wp}"]]
            rd, rm = b["data"] / c["data"], b["mc"] / c["mc"]
            ed = rd * np.sqrt(1 / b["data"] + 1 / c["data"])
            su = SY.get(ch, {}).get(skey, {}).get("total", [np.nan, np.nan])
            L.append(f"   {wp} {typ:4s}: data {rd:.4f}+-{ed:.4f}  MC {rm:.4f}  data/MC {rd / rm:.4f}+-{ed / rm:.4f}"
                     f"  SF unc. {100 * su[0]:+.1f}/{100 * su[1]:+.1f} %")
            J[ch][f"bc_{typ}_{wp}"] = dict(data=rd, data_e=ed, mc=rm, dr=rd / rm, dr_e=ed / rm, sf_unc=su)
    L.append("")

# ---------------- closure of w_SF and event-flavour fractions (MC, xsec-scaled)
L.append("== closure of w_SF: [sum(w x w_SF, >= 1 tag) + sum(w x w_SF, 0 tag)] / sum(w, all events), MC, per flavour")
L.append("   (= 1 if the efficiency maps describe the MC); mean w_SF of the tagged events; untagged factors < 0 set to 0")
for ch in CH:
    clo = {}
    neg = 0.0
    for ds, o in OUT.items():
        if kind(ds).startswith("data") or "wsf_closure" not in o:
            continue
        s = scale(ds, ch)
        grp = "DY" if kind(ds) == "DY" else "bkg"
        for key, v in o["wsf_closure"][ch].items():
            if key == "neg_untagged":
                neg += v
                continue
            w = v if ("_raw|" in key) else v * s
            clo[(grp, key)] = clo.get((grp, key), 0.0) + w
            clo[("all", key)] = clo.get(("all", key), 0.0) + w
    J[ch]["closure"] = {}
    L.append(f"-- {ch} (untagged factors set to 0: {neg:.0f} jets)")
    L.append(f"{'region':22s}{'flav':>10s}" + "".join(f"{x:>12s}" for x in ("closure", "<w_SF> tag", "<w_SF> 0tag")))
    for reg in ALL.values():
        for lab in ("event", "lead"):
            for f in "bcl":
                a = clo.get(("all", f"all|{lab}|{f}"), 0.0)
                p = clo.get(("all", f"{reg}|pass|{lab}|{f}"), 0.0)
                q = clo.get(("all", f"{reg}|fail|{lab}|{f}"), 0.0)
                p0 = clo.get(("all", f"{reg}|pass_noSF|{lab}|{f}"), 0.0)
                q0 = clo.get(("all", f"{reg}|fail_noSF|{lab}|{f}"), 0.0)
                if not a:
                    continue
                row = [(p + q) / a, p / p0 if p0 else np.nan, q / q0 if q0 else np.nan]
                J[ch]["closure"][f"{reg}|{lab}|{f}"] = row
                L.append(f"{reg:22s}{lab + ' ' + f:>10s}" + "".join(f"{x:12.4f}" for x in row))
    L.append(f"-- {ch}: MC fractions in the all-jet regions by EVENT flavour (any b jet > any c jet > light), after w_SF")
    for reg in ALL.values():
        dy = {f: clo.get(("DY", f"{reg}|pass|event|{f}"), 0.0) for f in "bcl"}
        bk = sum(clo.get(("bkg", f"{reg}|pass|event|{f}"), 0.0) for f in "bcl")
        tot = sum(dy.values()) + bk
        fr = {**{f"DY+{f}": dy[f] / tot for f in "bcl"}, "tt+VV": bk / tot}
        J[ch].setdefault("event_frac", {})[reg] = fr
        L.append(f"   {reg:22s}" + "".join(f"{k}={v:.3f}  " for k, v in fr.items()))
    L.append("")
open(f"{OD}/compare.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{OD}/compare.json", "w"), indent=1, default=float)
print("\n".join(L))

# ---------------- plots: data/MC per region, b/c double ratio
fig, axes = plt.subplots(1, 2, figsize=(18, 6), sharey=True)
for ax, ch in zip(axes, CH):
    keys = list(LEAD)
    x = np.arange(len(keys))
    for off, typ, regs, col in ((-0.15, "leading jet tagged, SF", LEAD, "#1f5fa8"),
                                (0.15, r"$\geq$1 jet tagged, $w_{SF}$", ALL, "#d62728")):
        r = [J[ch][regs[k]]["r"] for k in keys]
        e = [J[ch][regs[k]]["re"] for k in keys]
        ax.errorbar(x + off, r, yerr=e, fmt="o", color=col, label=typ, ms=8)
    ax.axhline(J[ch]["incl"]["r"], color="gray", ls="--", label="no tag requirement")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{k[0]}-tag {k[1]}" for k in keys], fontsize=14)
    ax.set_title(CH[ch], fontsize=16)
    ax.set_ylabel("data / MC", fontsize=15)
    ax.legend(fontsize=12)
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OD}/datamc_regions.png", dpi=90)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(16, 6), sharey=True)
for ax, ch in zip(axes, CH):
    for off, typ, col in ((-0.12, "lead", "#1f5fa8"), (0.12, "all", "#d62728")):
        x = np.arange(3) + off
        dr = [J[ch][f"bc_{typ}_{wp}"]["dr"] for wp in WPS]
        de = [J[ch][f"bc_{typ}_{wp}"]["dr_e"] for wp in WPS]
        su = np.array([J[ch][f"bc_{typ}_{wp}"]["sf_unc"] for wp in WPS], dtype=float)
        ax.errorbar(x, dr, yerr=de, fmt="o", color=col, ms=8,
                    label="leading jet tagged, SF" if typ == "lead" else r"$\geq$1 jet tagged, $w_{SF}$")
        if np.all(np.isfinite(su)):
            for xi, d, (u, dn) in zip(x, dr, su):
                ax.add_patch(plt.Rectangle((xi - 0.08, d * (1 + dn)), 0.16, d * (u - dn), color=col, alpha=0.2))
    ax.axhline(1, color="gray", ls="--")
    ax.set_xticks(range(3))
    ax.set_xticklabels(["Loose", "Medium", "Tight"], fontsize=14)
    ax.set_ylabel("(b-tag / c-tag) data / MC", fontsize=15)
    ax.set_title(f"{CH[ch]}: bars = stat., boxes = MC SF unc.", fontsize=15)
    ax.legend(fontsize=12)
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OD}/bc_ratio.png", dpi=90)
plt.close(fig)
print("wrote", OD)
