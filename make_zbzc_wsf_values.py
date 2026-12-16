"""w_SF values of the BTV fixed-WP method 1a (2026-12-15), for the comparison with the BTV recommendation.

Run zbzc_run3_full_wsf (workflow Zb_Zc_ratio_v2_jmefull_wsf, code 3564efe): histograms
  wsf_value / wsf_value_raw  per MC event with >= 1 selected jet: channel x region (b/ctagAllRobustParT_<WP>) x sel
                             (pass = >= 1 selected jet tagged, fail = 0 tagged) x evflav (any b > any c > light) x
                             njet (6 = >= 6) x w_SF (nominal SFs); event weight without tag SF / unweighted
  wsf_jetfac                 per selected jet: SF if tagged, (1 - SF eps) / (1 - eps) if not (before the clipping at
                             0 of negative factors), x hadron flavour; unweighted
BTV wiki (Recommendations for fixedWP SFs): w_SF = prod(tagged) SF x prod(untagged) (1 - SF eps) / (1 - eps).
Checks: (a) mean w_SF over ALL events (pass + fail) = 1 x closure; (b) w_SF of >= 1-tag events vs the SF of the
leading jet in the leading-jet regions (sumsf_tag / nevt_tag); (c) spread / tails of w_SF and of the per-jet factors,
negative untagged factors; (d) dependence on the number of jets.
Means are xsec-weighted (event weight x xsec x lumi / sumw); quantiles and tails from the unweighted events.

Usage:  python make_zbzc_wsf_values.py [run dir]   (default hists_zbzc_run3_full_wsf/Summer22)
Output: <run dir>/wsf_values/{wsf_values.txt, wsf_values.json, dist_<region>.png, jetfac_<region>.png,
        mean_vs_njet.png}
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
RD = sys.argv[1] if len(sys.argv) > 1 else "hists_zbzc_run3_full_wsf/Summer22"
OD = f"{RD}/wsf_values"
os.makedirs(OD, exist_ok=True)
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
LF = f"{RD}/lumi.json" if os.path.exists(f"{RD}/lumi.json") else "hists_zbzc_run3_full_v2jme/Summer22/lumi.json"
LUMI = json.load(open(LF))
CHANNELS = ["Zee", "Zmm"]
GROUPS = {"DY": ("DYto2L",), "top": ("TTto", "TW", "TbarW"), "VV": ("WW_", "WZ_", "ZZ_")}
GLABEL = {"DY": "DY+jets", "top": r"$t\bar{t}$ + tW", "VV": "VV", "all": "all MC"}
FLAB = {"b": "b jets", "c": "c jets", "l": "light jets"}

OUT = {}
for f in sorted(glob.glob(f"{RD}/zbzc_run3/zbzc_run3_*.coffea")):
    # data outputs also carry the (empty) w_SF histograms: keep MC only
    OUT.update({k: v for k, v in load(f).items() if "wsf_value" in v and k in XS})
if not OUT:
    sys.exit(f"no MC outputs with wsf_value in {RD}/zbzc_run3")


def group_of(ds):
    for g, pre in GROUPS.items():
        if ds.startswith(pre):
            return g
    return None


H0 = next(iter(OUT.values()))["wsf_value"]
REGIONS = list(H0.axes["region"])
WC = H0.axes["w"].centers
WE = H0.axes["w"].edges
NJ = list(H0.axes["njet"])  # 1..6 (6 = >= 6)
F0 = next(iter(OUT.values()))["wsf_jetfac"]
FC = F0.axes["fac"].centers
FE = F0.axes["fac"].edges


def collect(group):
    """{region: {sel: dict(wv [njet, evflav, w] xsec-weighted values incl. flow, raw [njet, evflav, w])}},
    {region: {status: {flav: counts incl. flow}}}, closure sums, leading-jet SF sums"""
    vals, fac, clo, lead = {}, {}, {}, {}
    for ds, o in OUT.items():
        if group != "all" and group_of(ds) != group:
            continue
        for ch in CHANNELS:
            s = XS[ds] * LUMI[ch] / o["sumw"]
            hw = o["wsf_value"][{"channel": ch}]
            hr = o["wsf_value_raw"][{"channel": ch}]
            hj = o["wsf_jetfac"][{"channel": ch}]
            for r in REGIONS:
                for sel in ("pass", "fail"):
                    # axes after selection: evflav, njet, w
                    w = hw[{"region": r, "sel": sel}].values(flow=True) * s
                    n = hr[{"region": r, "sel": sel}].values(flow=True)
                    d = vals.setdefault(r, {}).setdefault(sel, {"wv": 0, "raw": 0})
                    d["wv"] = d["wv"] + w
                    d["raw"] = d["raw"] + n
                for st in ("tagged", "untagged"):
                    for f in "bcl":
                        x = hj[{"region": r, "status": st, "hflav": f}].values(flow=True)
                        dd = fac.setdefault(r, {}).setdefault(st, {})
                        dd[f] = dd.get(f, 0) + x
            for k, v in o["wsf_closure"][ch].items():
                if k == "neg_untagged":
                    clo["neg_untagged"] = clo.get("neg_untagged", 0) + v
                    continue
                if "|event|" not in k:
                    continue
                if k.startswith("all_raw"):
                    continue
                kk = k.rsplit("|", 2)[0] if not k.startswith("all|") else "all"
                clo[kk] = clo.get(kk, 0) + v * s
            for k, v in o["nevt_tag"][ch].items():
                if "&" in k or "All" in k:
                    continue
                t, f = k.split("|")
                lead.setdefault(t, [0.0, 0])
                lead[t][1] += v
                lead[t][0] += o["sumsf_tag"][ch][k]
    return vals, fac, clo, lead


def wcenters():
    # w axis incl. underflow / overflow: use the edge values for the flow bins
    return np.concatenate([[WE[0]], WC, [WE[-1]]])


def stats(raw_w, wv_w):
    """raw / xsec-weighted 1D arrays over the w axis (incl. flow) -> dict"""
    c = wcenters()
    n = raw_w.sum()
    if n <= 0:
        return None
    cdf = np.cumsum(raw_w) / n

    def q(p):
        return float(c[min(np.searchsorted(cdf, p), len(c) - 1)])

    sw = wv_w.sum()
    mean = float((wv_w * c).sum() / sw) if sw != 0 else float("nan")
    rmean = float((raw_w * c).sum() / n)
    rms = float(np.sqrt(max((raw_w * c * c).sum() / n - rmean ** 2, 0)))
    return dict(n=int(n), mean=mean, mean_raw=rmean, rms=rms, q01=q(0.01), q50=q(0.5), q99=q(0.99),
                frac_lt05=float(raw_w[c < 0.5].sum() / n), frac_gt2=float(raw_w[c >= 2.0].sum() / n),
                overflow=int(raw_w[-1]))


def facstats(x):
    c = np.concatenate([[FE[0]], FC, [FE[-1]]])
    n = x.sum()
    if n <= 0:
        return None
    cdf = np.cumsum(x) / n

    def q(p):
        return float(c[min(np.searchsorted(cdf, p), len(c) - 1)])
    return dict(n=int(n), mean=float((x * c).sum() / n), q001=q(0.001), q01=q(0.01), q50=q(0.5), q99=q(0.99),
                q999=q(0.999), neg=int(x[c < 0].sum()), lt05=float(x[c < 0.5].sum() / n),
                gt2=float(x[c >= 2].sum() / n))


COLL = {g: collect(g) for g in ("all", "DY", "top", "VV")}
J, L = {}, []
L.append(f"w_SF values, BTV method 1a, run dir {RD}; ee + mumu summed; MC samples: {len(OUT)}")
L.append("mean = xsec-weighted; n, q01/q50/q99 (1 / 50 / 99 % quantiles), rms, frac <0.5 / >=2: unweighted events")
for g in ("all", "DY", "top", "VV"):
    vals, fac, clo, lead = COLL[g]
    if not vals:
        continue
    J[g] = {}
    L.append("\n==================== " + {"top": "tt + tW"}.get(g, GLABEL[g]))
    L.append(f"negative untagged factors (set to 0 in w_SF): {int(clo.get('neg_untagged', 0))} jets")
    hdr = f"{'region':22s}{'sel':>6s}{'events':>10s}{'<w>':>8s}{'rms':>7s}{'q01':>7s}{'q50':>7s}{'q99':>7s}" \
          f"{'<0.5':>8s}{'>=2':>8s}"
    L.append(hdr)
    for r in REGIONS:
        J[g][r] = {}
        for sel in ("pass", "fail"):
            d = vals[r][sel]
            st = stats(d["raw"].sum(axis=(0, 1)), d["wv"].sum(axis=(0, 1)))
            J[g][r][sel] = st
            if st:
                L.append(f"{r:22s}{sel:>6s}{st['n']:>10d}{st['mean']:>8.3f}{st['rms']:>7.3f}{st['q01']:>7.3f}"
                         f"{st['q50']:>7.3f}{st['q99']:>7.3f}{100 * st['frac_lt05']:>7.2f}%{100 * st['frac_gt2']:>7.2f}%")
        # (a) mean w_SF over all events = closure
        tot = clo.get("all", 0)
        p, f_ = clo.get(f"{r}|pass", 0), clo.get(f"{r}|fail", 0)
        J[g][r]["closure"] = (p + f_) / tot if tot else None
        # (b) leading-jet region mean SF
        lr = r.replace("All", "")
        if lr in lead and lead[lr][1]:
            J[g][r]["lead_mean_sf"] = lead[lr][0] / lead[lr][1]
        # per-jet factors
        J[g][r]["jetfac"] = {st: {f: facstats(fac[r][st][f]) for f in "bcl"} for st in ("tagged", "untagged")}
        # per njet means (pass, fail)
        J[g][r]["mean_vs_njet"] = {}
        for sel in ("pass", "fail"):
            d = vals[r][sel]
            row = []
            for i in range(len(NJ)):
                wv = d["wv"].sum(axis=0)[i, :]  # axes (evflav, njet, w) incl. flow; njet index i = i + 1 jets
                sw = wv.sum()
                row.append(float((wv * wcenters()).sum() / sw) if sw > 0 else None)
            J[g][r]["mean_vs_njet"][sel] = row
    L.append("")
    L.append(f"{'region':22s}{'closure':>9s}{'<w_SF> >=1 tag':>16s}{'<SF> lead jet':>15s}")
    for r in REGIONS:
        c = J[g][r]["closure"]
        L.append(f"{r:22s}{(c if c else float('nan')):>9.4f}{J[g][r]['pass']['mean']:>16.3f}"
                 f"{J[g][r].get('lead_mean_sf', float('nan')):>15.3f}")
    L.append("")
    L.append("per-jet factors (unweighted jets): tagged = SF, untagged = (1 - SF eps)/(1 - eps) before clipping")
    L.append(f"{'region':22s}{'status':>9s}{'flav':>5s}{'jets':>11s}{'mean':>7s}{'q0.1%':>8s}{'q1%':>7s}{'q50%':>7s}"
             f"{'q99%':>7s}{'q99.9%':>8s}{'neg':>6s}{'<0.5':>7s}{'>=2':>7s}")
    for r in REGIONS:
        for st in ("tagged", "untagged"):
            for f in "bcl":
                s_ = J[g][r]["jetfac"][st][f]
                if s_:
                    L.append(f"{r:22s}{st:>9s}{f:>5s}{s_['n']:>11d}{s_['mean']:>7.3f}{s_['q001']:>8.3f}{s_['q01']:>7.3f}"
                             f"{s_['q50']:>7.3f}{s_['q99']:>7.3f}{s_['q999']:>8.3f}{s_['neg']:>6d}"
                             f"{100 * s_['lt05']:>6.2f}%{100 * s_['gt2']:>6.2f}%")

    if g != "all":
        continue
    # ---------------- plots (all MC)
    for r in REGIONS:
        fig, ax = plt.subplots(figsize=(11, 8))
        for sel, col in (("pass", "#d62728"), ("fail", "#1f77b4")):
            for gg, ls in (("DY", "-"), ("top", "--"), ("VV", ":")):
                v2 = COLL[gg][0]
                if not v2:
                    continue
                y = v2[r][sel]["raw"].sum(axis=(0, 1))[1:-1]
                if y.sum() <= 0:
                    continue
                ax.stairs(y / y.sum(), WE, color=col, ls=ls,
                          label=f"{'≥ 1 tagged' if sel == 'pass' else '0 tagged'}, {GLABEL[gg]}")
        ax.set_yscale("log")
        ax.set_xlabel(r"$w_{SF}$")
        ax.set_ylabel("fraction of MC events (unweighted)")
        ax.set_xlim(0, 3)
        ax.legend(fontsize=14, title=f"{r}, ee + μμ", title_fontsize=14)
        hep.cms.label("Preliminary", data=False, ax=ax, rlabel="2022 C-D (13.6 TeV)", fontsize=16)
        fig.savefig(f"{OD}/dist_{r}.png", dpi=80, bbox_inches="tight")
        plt.close(fig)

        fig, axs = plt.subplots(1, 2, figsize=(18, 7))
        for ax, st in zip(axs, ("tagged", "untagged")):
            for f, col in (("b", "#d62728"), ("c", "#2ca02c"), ("l", "#1f77b4")):
                y = fac[r][st][f][1:-1]
                if y.sum() <= 0:
                    continue
                ax.stairs(y / y.sum(), FE, color=col, label=FLAB[f])
            ax.set_yscale("log")
            ax.set_xlim(-0.2, 3)
            ax.set_xlabel("SF (tagged jets)" if st == "tagged" else r"$(1 - SF\,\varepsilon)/(1 - \varepsilon)$ (untagged jets)")
            ax.set_ylabel("fraction of jets")
            ax.legend(fontsize=14)
            ax.set_title(f"{r}, {st} jets, all MC", fontsize=16)
        fig.savefig(f"{OD}/jetfac_{r}.png", dpi=80, bbox_inches="tight")
        plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(18, 7))
    for ax, kind in zip(axs, ("btag", "ctag")):
        for r in [x for x in REGIONS if x.startswith(kind)]:
            wp = r[-1]
            col = {"L": "#2ca02c", "M": "#ff7f0e", "T": "#d62728"}[wp]
            for sel, mk, ls in (("pass", "o", "-"), ("fail", "s", "--")):
                y = J[g][r]["mean_vs_njet"][sel]
                ax.plot(NJ, [np.nan if v is None else v for v in y], marker=mk, ls=ls, color=col,
                        label=f"{wp}, {'≥ 1 tagged' if sel == 'pass' else '0 tagged'}")
        ax.axhline(1, color="grey", lw=1)
        ax.set_xlabel("N selected jets (6 = ≥ 6)")
        ax.set_ylabel(r"mean $w_{SF}$ (xsec-weighted)")
        ax.set_title(f"RobustParT {kind[0]}-tag, all MC, ee + μμ", fontsize=16)
        ax.legend(fontsize=12, ncol=2)
    fig.savefig(f"{OD}/mean_vs_njet.png", dpi=80, bbox_inches="tight")
    plt.close(fig)

open(f"{OD}/wsf_values.txt", "w").write("\n".join(L) + "\n")
json.dump(J, open(f"{OD}/wsf_values.json", "w"), indent=1)
print("\n".join(L))
print("wrote", OD)
