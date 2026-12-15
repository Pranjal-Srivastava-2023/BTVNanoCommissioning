"""Slides (2026-12-15): BTV fixed-WP method 1a with our own MC tag-efficiency maps, full Summer22 run.

Run zbzc_run3_full_wsf (workflow Zb_Zc_ratio_v2_jmefull_wsf: JME recipe, Z pT weights, RobustParT L/M/T, efficiency maps
data/ZbZc/tageff_maps_Summer22.json from run zbzc_run3_full_tageff). One run, two kinds of tag regions:
  leading jet: the leading jet is tagged, MC x SF of that jet (as in every earlier deck);
  all jets:    >= 1 selected jet is tagged, MC x w_SF = prod(tagged) SF x prod(untagged) (1 - SF eps)/(1 - eps).
Numbers from compare_zbzc_wsf.py (<RD>/wsf_vs_lead/compare.json), plots from plot_zbzc_run3.py / compare_zbzc_wsf.py.
The conclusions page uses FINDINGS below, written by hand after looking at the numbers (page skipped while empty).

Usage:  PYTHONPATH=$PWD python make_zbzc_full_wsf_slides_pdf.py [--date "..."]
Output: hists_zbzc_run3_full_wsf/Summer22/slides_zbzc_full_wsf_Summer22.pdf
"""
import argparse
import json
import os

RD = "hists_zbzc_run3_full_wsf/Summer22"
os.environ["ZBZC_DECK_DIR"] = RD
import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, DARK, GOOD, INFO, OPEN, Deck, heading, image, note, page,  # noqa: E402
                                setup_slides, table, text)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="15 December 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, full=True, v2=True, jer="jmefwd_nominal",
                    wsf=True)
OUT = f"{RD}/slides_zbzc_full_wsf_Summer22.pdf"
CD = f"{RD}/wsf_vs_lead"
J = json.load(open(f"{CD}/compare.json"))
MAPDECK = "hists_zbzc_run3_full_tageff/Summer22/slides_zbzc_tageff_Summer22.pdf"
CH = {"Zee": "Z→ee", "Zmm": "Z→μμ"}
WPS = "LMT"
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}


def lead(k, wp):
    return f"{k}tagRobustParT_{wp}"


def alls(k, wp):
    return f"{k}tagAllRobustParT_{wp}"


# hand-written after looking at compare.txt (list of (title, body, colour)); empty = no conclusions page yet
FINDINGS = []

deck = Deck(OUT, f"Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · BTV method 1a, all selected jets · {args.date}")

# ------------------------------------------------------------------ 1. question + method
fig = page()
y = heading(fig, "Tagging all selected jets with BTV method 1a",
            "Request from the meeting: compute the b/c-tag efficiency of our own MC (2D maps) and use it in the w_SF "
            "formula of the BTV fixed-WP recommendations, as in the Z+b update (27 Jan 2026).")
y = text(fig, 110, y + 4, "What changes with respect to the earlier decks", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, (
    "Until now a region was defined by the LEADING jet only: the leading jet is b-tagged (or c-tagged), and the MC is "
    "weighted by the BTV scale factor of that jet. With one tagged jet, method 1a gives exactly this weight (the "
    "efficiency cancels), so these regions were already correct. The new regions look at ALL selected jets: the event "
    "is kept if at least one jet is tagged, and each MC event is weighted by"), 19, DARK, width=1700, ls=1.3) + 6
y = text(fig, 330, y, "w_SF = Π (tagged jets) SF  ×  Π (untagged jets) (1 − SF·ε) / (1 − ε)", 24, DARK, "bold") + 10
y = text(fig, 110, y, (
    "ε = MC tagging efficiency of a jet with this pT, |η| and true flavour (hadronFlavour b, c, light), from our own "
    "samples. The untagged jets now enter through ε, so ε must describe our selection. The maps were measured in a "
    "separate full-statistics MC run with exactly this selection (all selected jets of fully selected events, no tag "
    "requirement), separately for DY, tt̄ + tW and dibosons; see " + MAPDECK + "."), 19, DARK, width=1700, ls=1.3) + 12
y = note(fig, y, "One run, both region types",
         "The leading-jet regions (as before) and the all-jet regions come from the same run, the same events and the "
         "same weights. Everything else (cuts, corrections, other SFs, Z pT weights) is the JME-recipe setup of the "
         "previous full run; tW is now included as a background.", INFO, size=18) + 8
note(fig, y, "What to look at",
     "(1) closure: does w_SF keep the MC normalisation? (2) data/MC and MC purity in the all-jet regions compared with "
     "the leading-jet ones; (3) the b-tag / c-tag yield ratio data/MC for both region types, with the SF uncertainty.",
     GOOD, size=18)
deck.save(fig)

setup_slides(deck)

# ------------------------------------------------------------------ 2. closure
fig = page()
y = heading(fig, "Closure: does w_SF keep the MC normalisation?",
            "If ε describes our MC, [Σ w·w_SF (≥ 1 tag) + Σ w·w_SF (0 tag)] / Σ w (all events) = 1 for every true "
            "flavour (the SFs only move events between tagged and untagged). Event flavour: any b jet > any c jet > light.")
rows = []
for k in "bc":
    for wp in WPS:
        r = [f"{k}-tag {WPN[wp]}"]
        for ch in CH:
            c = J[ch]["closure"]
            r += ["%.3f" % c[f"{alls(k, wp)}|event|{f}"][0] if f"{alls(k, wp)}|event|{f}" in c else "–" for f in "bcl"]
        rows.append(r)
y = table(fig, 110, y + 6, [("region", 260, "left")] + [(f"{CH[ch]} {f}", 200, "right") for ch in CH for f in "bcl"],
          rows, 18) + 10
rows = []
for k in "bc":
    for wp in WPS:
        r = [f"{k}-tag {WPN[wp]}"]
        for ch in CH:
            c = J[ch]["closure"]
            r += ["%.3f" % c[f"{alls(k, wp)}|event|{f}"][1] if f"{alls(k, wp)}|event|{f}" in c else "–" for f in "bcl"]
        rows.append(r)
y = text(fig, 110, y, "Mean w_SF of the tagged events (how much the SFs move the tagged MC)", 20, ACCENT, "bold") + 4
y = table(fig, 110, y, [("region", 260, "left")] + [(f"{CH[ch]} {f}", 200, "right") for ch in CH for f in "bcl"],
          rows, 18) + 10
note(fig, y, "How the closure is computed",
     "MC only, each sample scaled to σ × L / Σ genWeight, all event weights included. ε from the full map run, per "
     "process group; map cells with fewer than 10 jets use the all-MC map. An untagged factor (1 − SF·ε)/(1 − ε) below 0 "
     "(SF·ε > 1, can happen for Loose WPs with SF > 1) is set to 0, as the BTV page recommends.", INFO, size=17)
deck.save(fig)

# ------------------------------------------------------------------ 3. yields table
for ch in CH:
    fig = page()
    y = heading(fig, f"{CH[ch]}: leading jet tagged vs at least one jet tagged",
                "All cuts. MC fractions by the true flavour of the LEADING jet (DY+b, DY+c, DY+light) and tt̄ + tW + VV. "
                "kept = data in the region / data without tag. Slopes of data/MC in %/100 GeV.")
    rows = []
    for reg, lab in [("incl", "no tag")] + [(r, f"{k}-tag {wp} {typ}") for k in "bc" for wp in WPS
                                             for r, typ in ((lead(k, wp), "lead"), (alls(k, wp), "all"))]:
        x = J[ch][reg]
        fr = x["frac"]
        rows.append([lab, f"{x['data']:.0f}", f"{x['mc']:.0f}", f"{x['r']:.3f} ± {x['re']:.3f}",
                     f"{100 * fr['b']:.1f}", f"{100 * fr['c']:.1f}", f"{100 * fr['l']:.1f}", f"{100 * fr['bkg']:.1f}",
                     f"{100 * x['kept']:.1f}", "%+.1f ± %.1f" % tuple(x["slope_zpt"]),
                     "%+.1f ± %.1f" % tuple(x["slope_jetpt"])])
    table(fig, 60, y + 4, [("region", 200, "left"), ("data", 150, "right"), ("MC", 150, "right"),
                           ("data/MC", 210, "right"), ("DY+b %", 120, "right"), ("DY+c %", 120, "right"),
                           ("DY+l %", 120, "right"), ("tt̄+VV %", 130, "right"), ("kept %", 120, "right"),
                           ("slope pT(ℓℓ)", 190, "right"), ("slope jet pT", 190, "right")], rows, 16)
    deck.save(fig)

# ------------------------------------------------------------------ 4. event-flavour purity in the all-jet regions
fig = page()
y = heading(fig, "Purity of the all-jet regions by EVENT flavour",
            "In the all-jet regions the tagged jet need not be the leading one, so the leading-jet flavour is not the "
            "right label. Here: MC fractions after w_SF by event flavour (any b jet > any c jet > light).")
rows = []
for k in "bc":
    for wp in WPS:
        r = [f"{k}-tag {WPN[wp]}"]
        for ch in CH:
            fr = J[ch]["event_frac"][alls(k, wp)]
            r += [f"{100 * fr[x]:.1f}" for x in ("DY+b", "DY+c", "DY+l", "tt+VV")]
        rows.append(r)
y = table(fig, 110, y + 6, [("region", 240, "left")] + [(f"{CH[ch][2:]} {x}", 190, "right") for ch in CH
                                                         for x in ("DY+b %", "DY+c %", "DY+l %", "tt̄+VV %")], rows, 18)
deck.save(fig)

# ------------------------------------------------------------------ 5. data/MC per region
fig = page()
y = heading(fig, "data/MC in every tag region: leading jet (blue) vs all jets (red)",
            "Bars: statistical uncertainty (data and MC). Dashed: data/MC without a tag requirement. SF uncertainties "
            "(next page) are not in the bars.")
image(fig, f"{CD}/datamc_regions.png", y + 6, w=1700, x=110, hmax=700)
deck.save(fig)

# ------------------------------------------------------------------ 6. b/c ratio
fig = page()
y = heading(fig, "b-tag / c-tag yield ratio, data/MC, for both region types",
            "Bars: statistical; boxes: MC SF uncertainty on the ratio (all SF up/down variations, added in quadrature).")
y = image(fig, f"{CD}/bc_ratio.png", y + 4, w=1500, x=210, hmax=520) + 6
rows = []
for wp in WPS:
    for typ in ("lead", "all"):
        r = [f"{WPN[wp]} {'leading jet' if typ == 'lead' else 'all jets'}"]
        for ch in CH:
            b = J[ch][f"bc_{typ}_{wp}"]
            su = b["sf_unc"]
            r += [f"{b['dr']:.3f} ± {b['dr_e']:.3f}", "%+.1f / %+.1f %%" % (100 * su[0], 100 * su[1])]
        rows.append(r)
table(fig, 110, y, [("WP, region", 320, "left")] + [(f"{CH[ch]} {x}", 330, "right") for ch in CH
                                                    for x in ("data/MC", "SF unc.")], rows, 16)
deck.save(fig)

# ------------------------------------------------------------------ 7. example distributions
for k in "bc":
    fig = page()
    y = heading(fig, f"Example: leading-jet pT, Tight {k}-tag regions",
                "Full stack, log scale; colours by the flavour of the leading jet. Each half: Z→ee left, Z→μμ right.")
    for x, reg, lab in ((60, lead(k, "T"), "Leading jet tagged, MC × SF (as before)"),
                        (980, alls(k, "T"), "≥ 1 selected jet tagged, MC × w_SF (new)")):
        yy = text(fig, x + 20, y + 6, lab, 21, ACCENT, "bold") + 4
        image(fig, f"{RD}/plots_{reg}/jet_pt.png", yy, w=880, x=x, hmax=700)
    deck.save(fig)

# ------------------------------------------------------------------ 8. conclusions
if FINDINGS:
    fig = page()
    y = heading(fig, "What we found", "Full Summer22 data set, Z→ee / Z→μμ.")
    for title, body, col in FINDINGS:
        y = note(fig, y + 4, title, body, {"good": GOOD, "info": INFO, "open": OPEN}[col], size=18) + 8
    deck.save(fig)
deck.close()
print("wrote", OUT)
