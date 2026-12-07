"""Results deck of the full Summer22 run with the JetMET forward-jet recipe (zbzc_run3_full_v2jme), compared with run v2.

Run zbzc_run3_full_v2jme (workflow Zb_Zc_ratio_v2_jmefull, 2026-12-06): run v2 (Zb_Zc_ratio_full_v2, all files) + the
JetMET forward-jet recipe for 2022 (A. Benecke, JetMET, 4 Dec 2025, slides 13-14): JER smearing only for gen-matched jets
in 2.5 <= |eta| < 3, and jets with pT < 50 GeV in 2.5 <= |eta| < 5 removed from the jets and from the type-1 MET.
The 20-file test of the recipe: slides_zbzc_jmefwd_Summer22.pdf (hists_zbzc_run3_20f_jmefwd/Summer22/).

Inputs (postprocess_zbzc_full_v2jme.sh): hists_zbzc_run3_full_v2jme/Summer22/{compare_v1/compare_v1.json (v1 = run v2,
  v2 = this run), syst/syst.json, lumi.json, event_check.txt, jmefwd_vs_v2/{plots_<region>/, numbers_<region>.json,
  shape_check.json}}, hists_zbzc_run3_full_v2/Summer22/syst/syst.json
Usage:  PYTHONPATH=$PWD python make_zbzc_full_v2jme_slides_pdf.py [--date "7 December 2026"]
Output: hists_zbzc_run3_full_v2jme/Summer22/slides_zbzc_full_v2jme_Summer22.pdf
FINDINGS: written by hand after looking at the plots.
"""
import argparse
import json
import os

RD = os.environ.get("ZBZC_JMEDECK_RD", "hists_zbzc_run3_full_v2jme/Summer22")
V2 = "hists_zbzc_run3_full_v2/Summer22"
CD = os.environ.get("ZBZC_JMEDECK_CD", f"{RD}/jmefwd_vs_v2")
os.environ["ZBZC_DECK_DIR"] = RD

import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, BODY, CHS, DARK, GOOD, INFO, OPEN, Deck, bullets, heading, image,  # noqa: E402
                                note, page, setup_slides, table, text)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="7 December 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, full=True, v2=True, jer="jmefwd_nominal")
OUT = os.environ.get("ZBZC_JMEDECK_OUT", f"{RD}/slides_zbzc_full_v2jme_Summer22.pdf")
LUMI = common.lumi()
RUNS = ["base", "full"]
RNAME = {"base": "run v2", "full": "v2 + JME recipe"}
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
REGS = ["incl"] + [f"btagRobustParT_{wp}" for wp in "LMT"] + [f"ctagRobustParT_{wp}" for wp in "LMT"]
NUM = {reg: json.load(open(f"{CD}/numbers_{reg}.json")) for reg in REGS}
CMP = json.load(open(f"{RD}/compare_v1/compare_v1.json"))  # v1 = run v2, v2 = this run
CK = {"base": "v1", "full": "v2"}
SY = {"base": json.load(open(f"{V2}/syst/syst.json")), "full": json.load(open(f"{RD}/syst/syst.json"))}
SC = json.load(open(f"{CD}/shape_check.json"))


def rname(reg):
    return "no tag requirement" if reg == "incl" else f"{reg[0]}-tag {WPN[reg[-1]]} (RobustParT)"


Z = "Zoom, linear scale, data/MC panel 0.8–1.2."
TWOJ = "Only events with at least two jets."
VARS = [
    ("z_mass", "Mass of the lepton pair, m(ℓℓ)", "Linear scale; selection 71–111 GeV."),
    ("z_pt", "Transverse momentum of the lepton pair, pT(ℓℓ)", "DY MC with the v2 Z pT weights (derived in run v2, not "
     "re-derived here). Slope of data/MC fitted 0–400 GeV."),
    ("z_pt_zoom", "pT(ℓℓ), 0–200 GeV", Z),
    ("z_eta", "η of the lepton pair", ""),
    ("lep0_pt", "Leading-lepton pT", ""),
    ("lep0_pt_zoom", "Leading-lepton pT, 30–200 GeV", Z),
    ("lep0_eta", "Leading-lepton η", ""),
    ("lep0_phi", "Leading-lepton φ", ""),
    ("lep1_pt", "Second-lepton pT", ""),
    ("lep1_pt_zoom", "Second-lepton pT, 20–150 GeV", Z),
    ("lep1_eta", "Second-lepton η", ""),
    ("lep1_phi", "Second-lepton φ", ""),
    ("dR_ll", "ΔR between the two leptons", ""),
    ("dphi_ll", "Δφ between the two leptons", ""),
    ("n_jet", "Number of selected jets (pT > 30 GeV, |η| < 2.5)", "All cuts except the jet requirement; the 0 bin = events "
     "without a jet."),
    ("jet_pt", "Leading-jet pT", "Slope of data/MC fitted 30–300 GeV."),
    ("jet_pt_zoom", "Leading-jet pT, 30–200 GeV", Z),
    ("jet_eta", "Leading-jet η", "|η| < 2.5 by selection."),
    ("jet_phi", "Leading-jet φ", ""),
    ("jet1_pt", "Second-jet pT", TWOJ),
    ("jet1_pt_zoom", "Second-jet pT, 30–150 GeV", Z + " " + TWOJ),
    ("jet1_eta", "Second-jet η", TWOJ),
    ("dR_jj", "ΔR between the two leading jets", TWOJ),
    ("dphi_jj", "Δφ between the two leading jets", TWOJ),
    ("m_jj", "Mass of the two leading jets", TWOJ),
    ("m_jj_zoom", "Mass of the two leading jets, 0–400 GeV", Z + " " + TWOJ),
    ("dphi_zj", "Δφ between the Z and the leading jet", ""),
    ("dR_zj", "ΔR between the Z and the leading jet", ""),
    ("dR_lj_min", "Smallest ΔR between a lepton and the leading jet", ""),
    ("pt_balance", "pT balance: leading-jet pT / pT(ℓℓ)", "Sensitive to the jet energy scale and resolution and to extra jets."),
    ("pt_balance_zoom", "pT balance, 0–2", Z),
    ("met_pt", "MET (type-1 PUPPI, XY corrected), after the MET < 50 GeV cut", "The MET definition changes with the recipe "
     "(soft forward jets removed), in data and MC."),
    ("met_pt_nm1", "MET without the MET cut (all other cuts), up to 200 GeV", "Where the 2022 problem showed in run v2: MC "
     "above data at 50–100 GeV."),
    ("met_pt_nm1_zoom", "MET without the MET cut, 0–100 GeV", Z),
    ("npv", "Number of good primary vertices", "After the pileup weights."),
    ("npv_zoom", "Number of good primary vertices, 10–50", Z),
    ("jet_RobustParTB", "Leading-jet RobustParT B score", ""),
    ("jet_RobustParTCvL", "Leading-jet RobustParT CvL score", ""),
    ("jet_RobustParTCvB", "Leading-jet RobustParT CvB score", ""),
    ("jany_abseta", "Leading jet at any η (pT > 15 GeV): |η|", "All cuts. The hardest jet anywhere in the detector, so forward "
     "jets show up here; this is where the recipe acts."),
    ("jany_pt", "Leading jet at any η (pT > 15 GeV): pT", "All cuts. With the recipe, forward jets below 50 GeV are gone."),
]
TAG_VARS = ["met_pt_nm1", "met_pt_nm1_zoom", "met_pt", "n_jet", "jet_pt", "jet_eta", "pt_balance", "z_pt", "npv"]
TITLE = {v: (t, e) for v, t, e in VARS}

# written by hand after looking at the plots and numbers
# written by hand after looking at the plots and numbers of the full run (2026-12-06 evening)
FINDINGS = [
    ("The MET gap is closed with full statistics: MET 50–100 GeV data/MC 0.69 → 1.01 (ee), 0.67 → 1.00 (μμ)",
     "No tag, all cuts except MET. MET 100–200 GeV: 0.81 → 1.07 (ee), 0.75 → 1.04 (μμ). χ²/ndf of the MET N−1 distribution "
     "2188 → 202 (ee), 4132 → 215 (μμ), 39 bins: much better, but still about 5 per bin. Tagged regions: 0.74–0.90 before, "
     "0.98–1.11 after; in the c-tag regions MC now falls slightly below data above 100 GeV (1.06–1.16).", GOOD),
    ("The price: overall data/MC after all cuts goes down by 3.3 % in every region",
     "No tag: 0.969 → 0.938 (ee), 0.959 → 0.928 (μμ). The selected jet has |η| < 2.5, so the recipe acts only through the "
     "MET cut (events before it unchanged): data lose 1.2 % (data MET without the soft forward jets is slightly larger) and "
     "MC gains 2 % (smaller MC MET). Tagged regions now 0.93–0.99. Same size as in the 20-file test.", OPEN),
    ("The b/c ratio does not move: its data/MC changes by at most 0.4 %",
     "Loose 1.011 → 1.009 (ee), 1.003 → 1.003 (μμ); Medium 0.966 → 0.964, 0.981 → 0.983; Tight 0.946 → 0.943, 0.956 → 0.958. "
     "SF uncertainty on the ratio: Loose +1.5/−2.0 %, Medium +6/−5 %, Tight +10/−6 %; all within it, as before.", GOOD),
    ("New side effect: data/MC now depends on the number of vertices (npv)",
     "Data/MC (MC scaled to data) for npv < 15 / ≥ 45: 1.00 / 0.93 → 1.03 / 0.86 (ee), 0.99 / 0.95 → 1.02 / 0.87 (μμ); "
     "shape χ²/ndf 94 → 215 /54 (ee), 77 → 253 /57 (μμ), same in the tagged regions. Possible cause, NOT checked: in v2 the "
     "MET < 50 GeV cut removed more high-pileup MC events (smeared soft forward pileup jets give fake MET), which hid a "
     "pileup trend. npv before the MET cut is not stored; checking needs one histogram added and a small run.", OPEN),
    ("Not changed: jet pT slope, pT(ℓℓ), pT balance, number of jets, leptons, m(ℓℓ)",
     "Jet pT slope −3.5 → −3.7 (ee), −3.8 → −4.0 (μμ) %/100 GeV (±0.5); pT(ℓℓ) slope +1.0 → +0.8, +0.2 → 0.0; pT balance "
     "χ² 717 → 711, 1114 → 1135 /38; ≥ 4 jets still 1.50 → 1.48 data/MC. Slightly worse: ΔR(j,j) in μμ (251 → 280 /26). "
     "The jet-balance mismodelling is not a forward-jet effect.", INFO),
    ("Forward jets: better, but MC still has more of them than data",
     "Leading jet at any η, all cuts: data/MC at 2.5 < |η| < 2.75 goes 0.64 → 0.85 (ee), 0.63 → 0.79 (μμ); at 2.75–3.0 "
     "0.41 → 0.67, 0.39 → 0.66; at 4–5 0.69 → 0.84, 0.69 → 0.97. This matches what JetMET reports for 2022.", INFO),
    ("Proposal: keep the JME recipe as the nominal for 2022; open: npv trend, overall normalisation, jet pT slope",
     "The recipe is the JetMET recommendation and fixes the MET without moving the b/c ratio. Next checks: npv before the "
     "MET cut (is the trend caused by the cut?), then JES/JER variations for the jet pT slope.", GOOD),
]


def change_line(reg, var, ch):
    n = NUM[reg][var][ch]
    arrow = " → "
    parts = ["data/MC " + arrow.join("%.3f" % n[k]["r"] for k in RUNS),
             "χ²/ndf " + arrow.join("%.0f/%d" % (n[k]["chi2"], n[k]["ndf"]) for k in RUNS)]
    if "slope" in n["base"]:
        parts.append("slope " + arrow.join("%+.1f ± %.1f" % tuple(n[k]["slope"][:2]) for k in RUNS) + " %/100 GeV")
    if "metbins" in n["base"]:
        parts.append("MET 50–100 data/MC " + arrow.join("%.3f" % n[k]["metbins"]["50-100"][0] for k in RUNS))
    return "run v2 → v2 + JME recipe:  " + ";  ".join(parts)


deck = Deck(OUT, "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · full statistics · run v2 + JetMET forward-jet recipe")

# ------------------------------------------------------------------ cover
fig = page(DARK)
text(fig, 110, 230, "Full 2022 C–D data set with the JetMET forward-jet recipe: what changes with respect to run v2",
     58, "white", "bold", width=1700, ls=1.15)
text(fig, 110, 500, "Same files and setup as run v2; only the forward jets change (JER only for gen-matched jets at "
     "2.5 < |η| < 3, no jets below 50 GeV at 2.5 < |η| < 5, in the jets and in the MET). Every distribution side by side.",
     30, "#C9D3E3", width=1650)
text(fig, 110, 740, f"Z→ee {LUMI['Zee'] / 1000:.2f} fb⁻¹, Z→μμ {LUMI['Zmm'] / 1000:.2f} fb⁻¹. 20-file test: "
     "slides_zbzc_jmefwd_Summer22.pdf.", 27, "white", "bold", width=1650)
text(fig, 110, 880, args.date, 26, "#C9D3E3")
deck.save(fig)

# ------------------------------------------------------------------ why
fig = page()
y = heading(fig, "Why this run", "The 20-file test showed that the JetMET recipe fixes the MET; the open points need full "
            "statistics.") + 10
y = bullets(fig, 110, y, 1700, "The recipe (A. Benecke, JetMET, 4 Dec 2025, slides 13–14)", [
    "For 2022–2024: use only jets with pT > 50 GeV in 2.5 < |η| < 3 and apply the JER smearing there only to gen-matched "
    "jets (too low data response and fake jets from out-of-time pileup in this region). For 2022/2023 also pT > 50 GeV in "
    "3 < |η| < 5 (HF).",
    "Our implementation: both rules for the jets; in the type-1 MET the same JER rule, and the soft forward jets removed "
    "from the MET completely (our choice: the slides do not say how to treat the MET).",
], size=22)
y = bullets(fig, 110, y + 16, 1700, "20-file test (same 20 files per sample in both runs)", [
    "MET 50–100 GeV data/MC 0.69 → 0.97 (ee) and 0.68 → 1.01 (μμ); χ²/ndf of the MET distribution 138 → 87 and 271 → 99.",
    "pT(ℓℓ), lepton and jet slopes unchanged; 21 of 420 distribution shapes change by more than 2σ, 16 of them better (MET).",
    "Open: overall data/MC −3 %; a mild new pileup trend (Z→μμ data/MC at ≥ 45 vertices 0.99 → 0.94); the b/c ratio "
    "moved by ≤ 2.5 %, inside the 20-file statistics.",
], size=22)
note(fig, y + 16, "Questions for the full run",
     "Is the normalisation change real and how large? Is the pileup trend real? Does the b/c ratio data/MC move, compared with "
     "its SF uncertainty? Does any other distribution get worse?", INFO, size=22)
deck.save(fig)

setup_slides(deck)

# ------------------------------------------------------------------ how to read
fig = page()
y = heading(fig, "How to read the plots") + 10
y = bullets(fig, 110, y, 1700, "Plots", [
    "One page per distribution and channel. Left: run v2. Right: v2 + JME recipe. Same files, same y range.",
    "Stack: DY split by the hadron flavour of the leading jet (DY + b, DY + c, DY + light), tt̄ (2ℓ2ν), dibosons (WW, WZ, "
    "ZZ). Black points: data. Hatched: MC statistical uncertainty. MC normalised to the luminosity, not to data.",
    "Lower panel: data/MC. In the right plot the grey dashed line is the data/MC of the left plot (run v2), drawn again so "
    "the change is visible. It is not a fit.",
    "Statistics box: data and MC yields, data/MC, mean, RMS, χ²/ndf of data vs MC; slope of data/MC for pT distributions.",
    "Line under the title: the same numbers for both runs, run v2 → v2 + JME recipe.",
], size=22)
deck.save(fig)

# ------------------------------------------------------------------ key numbers: normalisation and MET
fig = page()
y = heading(fig, "Key numbers: normalisation and MET",
            "data/MC ± stat. after all cuts, SF unc. = SF uncertainty of the MC yield; MET bins: all cuts except MET. "
            "Z→ee / Z→μμ.") + 4
rows = []
for reg in REGS:
    row = [rname(reg)]
    for k in RUNS:
        row.append(" / ".join(f"{CMP[CK[k]][ch][reg]['r']:.3f}" for ch in CHS))
    se = SY["full"]["Zee"][reg]["total"]["total MC"]
    row.append(f"+{100 * max(se):.1f}/{100 * min(se):.1f}%")
    for k in RUNS:
        row.append(" / ".join(f"{NUM[reg]['met_pt_nm1'][ch][k]['metbins']['50-100'][0]:.2f}" for ch in CHS))
    rows.append(row)
y = table(fig, 110, y, [("region", 330, "left"), ("data/MC v2", 220, "right"), ("data/MC +JME", 220, "right"),
                        ("SF unc. (ee)", 190, "right"), ("MET 50–100 v2", 250, "right"), ("MET 50–100 +JME", 250, "right")],
          rows, 19) + 14
rows = []
for k in RUNS:
    mb = {ch: NUM["incl"]["met_pt_nm1"][ch][k]["metbins"] for ch in CHS}
    rows.append([RNAME[k]] + [" / ".join(f"{mb[ch][b][0]:.3f}" for ch in CHS) for b in ("0-50", "50-100", "100-200")]
                + [" / ".join(f"{CMP[CK[k]][ch]['incl']['slope_zpt'][0]:+.1f}" for ch in CHS),
                   " / ".join(f"{CMP[CK[k]][ch]['incl']['slope_jetpt'][0]:+.1f}" for ch in CHS)])
text(fig, 110, y, "No tag: data/MC in MET bins (all cuts except MET) and slopes of data/MC (% per 100 GeV)", 21, ACCENT, "bold")
y = table(fig, 110, y + 40, [("run", 300, "left"), ("MET 0–50", 230, "right"), ("MET 50–100", 230, "right"),
                             ("MET 100–200", 230, "right"), ("slope pT(ℓℓ)", 240, "right"), ("slope jet pT", 240, "right")],
          rows, 19) + 10
text(fig, 110, y, "Slopes: pT(ℓℓ) 0–400 GeV, jet pT 30–300 GeV; statistical errors about 0.4 (no tag).", 19, BODY, width=1700)
deck.save(fig)

# ------------------------------------------------------------------ b/c ratio and purities
fig = page()
y = heading(fig, "b/c ratio and flavour content",
            "b/c ratio = events in b-tag / events in c-tag, same WP, all cuts. data/MC of the ratio ± stat.; SF unc. = SF "
            "uncertainty of the MC ratio.") + 4
rows = []
for wp in "LMT":
    row = [WPN[wp]]
    for k in RUNS:
        cells = []
        for ch in CHS:
            b = CMP[CK[k]][ch][f"bc_{wp}"]
            cells.append(f"{b['data'] / b['mc']:.3f} ± {b['data_e'] / b['mc']:.3f}")
        row.append(" / ".join(cells))
    key = "ratio_b_over_c" if wp == "L" else f"ratio_b_over_c_{wp}"
    t = SY["full"]["Zee"][key]["total"]
    row.append(f"+{100 * max(t):.1f}/{100 * min(t):.1f}%")
    rows.append(row)
y = table(fig, 110, y, [("working point", 260, "left"), ("b/c data/MC: run v2", 470, "right"),
                        ("b/c data/MC: v2 + JME", 470, "right"), ("SF unc. (ee)", 250, "right")], rows, 20) + 18
rows = []
for reg in REGS[1:]:
    row = [rname(reg)]
    for k in RUNS:
        f = CMP[CK[k]]["Zee"][reg]["frac"]
        row.append(f"{100 * f['b']:.0f} / {100 * f['c']:.0f} / {100 * f['l']:.0f} %")
    for k in RUNS:
        row.append(f"{100 * CMP[CK[k]]['Zee'][reg]['kept']:.2f} %")
    rows.append(row)
text(fig, 110, y, "Z→ee: MC fractions DY + b / DY + c / DY + light, and kept = data in the region / data without tag",
     21, ACCENT, "bold")
table(fig, 110, y + 40, [("region", 380, "left"), ("fractions v2", 300, "right"), ("fractions +JME", 300, "right"),
                         ("kept v2", 220, "right"), ("kept +JME", 220, "right")], rows, 19)
deck.save(fig)

# ------------------------------------------------------------------ shape check
SR = SC["results"]
fig = page()
y = heading(fig, "Does the recipe change anything besides the MET? (full statistics)",
            "Shape check: MC scaled to the data total (the normalisation change taken out), bins with ≥ 10 MC events; 30 "
            "distributions × 7 regions × 2 channels = 420 comparisons.") + 6
rows = []
for v, lab in (("z_pt", "pT(ℓℓ)"), ("lep0_pt", "leading-lepton pT"), ("lep1_pt", "second-lepton pT"),
               ("jet_pt", "leading-jet pT"), ("jet1_pt", "second-jet pT")):
    row = [lab]
    for ch in CHS:
        b, f = SR[f"{v}|incl|{ch}"]["base"], SR[f"{v}|incl|{ch}"]["full"]
        row.append(f"{b['slope'][0]:+.1f} ± {b['slope'][1]:.1f} → {f['slope'][0]:+.1f}")
        row.append(f"{b['chi2']:.0f} → {f['chi2']:.0f} / {b['ndf']}")
    rows.append(row)
text(fig, 110, y, "No tag: slope of data/MC (% per 100 GeV) and shape χ²/ndf, run v2 → v2 + JME recipe", 21, ACCENT, "bold")
y = table(fig, 110, y + 40, [("distribution", 360, "left"), ("slope Z→ee", 300, "right"), ("shape χ² Z→ee", 250, "right"),
                             ("slope Z→μμ", 300, "right"), ("shape χ² Z→μμ", 250, "right")], rows, 19) + 14
rows = []
for v, lab in (("npv", "vertices"), ("n_jet", "jets")):
    for ch in CHS:
        r = SR[f"{v}|incl|{ch}"]
        rows.append([f"{lab}, {CHS[ch]}", " ".join(f"{x:.3f}" for x in r["base"]["groups"]),
                     " ".join(f"{x:.3f}" for x in r["full"]["groups"])])
text(fig, 110, y, "Shape of data/MC versus pileup and number of jets (vertices < 15, 15–25, 25–35, 35–45, ≥ 45; jets 0, 1, "
     "2, 3, ≥ 4)", 21, ACCENT, "bold")
y = table(fig, 110, y + 40, [("", 300, "left"), (RNAME["base"], 560, "right"), (RNAME["full"], 560, "right")], rows, 19) + 16
worse = [fl for fl in SC["flags"] if fl[5] == "worse"]
better = [fl for fl in SC["flags"] if fl[5] == "better"]
nmet = sum(1 for fl in better if fl[0].startswith("met"))
byvar = {}
for fl in worse:
    byvar.setdefault(fl[0].split("|")[0], []).append(fl)
listw = "; ".join(
    f"{v}: {len(fls)}× (" + ", ".join(f"{fl[0].split('|')[1].replace('RobustParT_', ' ').replace('incl', 'no tag')} "
                                       f"{CHS[fl[0].split('|')[2]]} {fl[1]:.0f} → {fl[3]:.0f}/{fl[2]}" for fl in fls[:2])
    + (", …" if len(fls) > 2 else "") + ")" for v, fls in sorted(byvar.items(), key=lambda x: -len(x[1])))
note(fig, y, f"{len(SC['flags'])} of 420 shapes change by more than 2σ: {len(better)} better ({nmet} of them MET), "
     f"{len(worse)} worse", ("Worse, by distribution: " + listw) if worse else "None worse.",
     INFO, size=19)
deck.save(fig)

# ------------------------------------------------------------------ findings
if FINDINGS:
    fig = page()
    y = heading(fig, "What the full run shows") + 10
    for t, b, style in FINDINGS:
        y = note(fig, y, t, b, style, size=19) + 8
    deck.save(fig)


# ------------------------------------------------------------------ plot pages
def plot_page(reg, var, ch):
    t, e = TITLE[var]
    fig = page()
    text(fig, 110, 30, f"{rname(reg)} · {CHS[ch]}", 24, ACCENT, "bold")
    y = text(fig, 110, 64, t, 38, DARK, "bold", width=1700, ls=1.1)
    if e:
        y = text(fig, 110, y + 4, e, 21, BODY, width=1700)
    y = text(fig, 110, y + 4, change_line(reg, var, ch), 20, ACCENT, width=1700)
    image(fig, f"{CD}/plots_{reg}/{var}_{ch}.png", y + 8, hmax=1030 - y - 8)
    deck.save(fig)


for reg in REGS:
    vars_ = [v for v, _, _ in VARS if v in NUM[reg]] if reg == "incl" else TAG_VARS
    fig = page(DARK)
    yy = text(fig, 110, 160, rname(reg)[0].upper() + rname(reg)[1:], 64, "white", "bold", width=1700)
    text(fig, 110, yy + 30, f"{2 * len(vars_)} pages follow: each distribution for Z→ee, then Z→μμ."
         + ("" if reg == "incl" else " Only the distributions the recipe can change; all of them are in the kinematics "
            "deck of this run."), 28, "#C9D3E3", width=1650)
    deck.save(fig)
    for var in vars_:
        for ch in CHS:
            plot_page(reg, var, ch)

deck.close()
print(OUT)
