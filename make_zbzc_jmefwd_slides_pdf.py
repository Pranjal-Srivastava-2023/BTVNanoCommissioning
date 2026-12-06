"""Deck: the JetMET forward-jet recipe on Summer22, kinematic plots before / after (20 files per sample).

Three runs on the same files (2026-12-06), see plot_zbzc_jmefwd_compare.py:
  v2 baseline        Zb_Zc_ratio_full_v2
  JME rule 1         Zb_Zc_ratio_v2_jmejer   JER only for gen-matched jets in 2.5 <= |eta| < 3 (jets and type-1 MET)
  JME full recipe    Zb_Zc_ratio_v2_jmefull  rule 1 + jets with pT < 50 GeV in 2.5 <= |eta| < 5 removed (jets and MET)
Source of the recipe: A. Benecke, "Jet performance & calibration in Run 3 data", JetMET, 4 Dec 2025, slides 13-14
(src/BTVNanoCommissioning/20251204_JetMET_PerformanceRun3.pdf).

Inputs:  hists_zbzc_run3_20f_jmefwd/Summer22/{plots_<region>/<var>_<ch>.png, numbers_<region>.json},
         hists_zbzc_run3_20f_v2base/Summer22/lumi.json
Usage:   PYTHONPATH=$PWD python make_zbzc_jmefwd_slides_pdf.py [--date "6 December 2026"]
Output:  hists_zbzc_run3_20f_jmefwd/Summer22/slides_zbzc_jmefwd_Summer22.pdf
Findings: FINDINGS below, written by hand after looking at the plots.
"""
import argparse
import json
import os

RD = "hists_zbzc_run3_20f_jmefwd/Summer22"
os.environ["ZBZC_DECK_DIR"] = "hists_zbzc_run3_20f_v2base/Summer22"

import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, BODY, CHS, DARK, GOOD, INFO, OPEN, Deck, bullets, heading, image,  # noqa: E402
                                note, page, setup_slides, table, text)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="6 December 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, v2=True, no_singlemu=True,
                    lumi_here=True, jer="jmefwd")
OUT = f"{RD}/slides_zbzc_jmefwd_Summer22.pdf"
LUMI = common.lumi()
RUNS = ["base", "jer", "full"]
RNAME = {"base": "v2 baseline", "jer": "JME rule 1", "full": "JME full recipe"}
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
REGS = ["incl"] + [f"btagRobustParT_{wp}" for wp in "LMT"] + [f"ctagRobustParT_{wp}" for wp in "LMT"]
NUM = {reg: json.load(open(f"{RD}/numbers_{reg}.json")) for reg in REGS}


def rname(reg):
    return "no tag requirement" if reg == "incl" else f"{reg[0]}-tag {WPN[reg[-1]]} (RobustParT)"


Z = "Zoom, linear scale, data/MC panel 0.8–1.2."
TWOJ = "Only events with at least two jets."
# (plot, title, explanation)
VARS = [
    ("z_mass", "Mass of the lepton pair, m(ℓℓ)", "Linear scale; selection 71–111 GeV."),
    ("z_pt", "Transverse momentum of the lepton pair, pT(ℓℓ)", "DY MC with the v2 Z pT weights. Slope of data/MC fitted 0–400 GeV."),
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
     "without a jet. The selected jets are central, so the recipe changes them only through the MET cut."),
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
    ("met_pt", "MET (type-1 PUPPI, XY corrected), after the MET < 50 GeV cut", "The MET definition changes in the full recipe "
     "(soft forward jets removed), in data and MC."),
    ("met_pt_nm1", "MET without the MET cut (all other cuts), up to 200 GeV", "The distribution where the 2022 problem shows: "
     "MC above data at 50–100 GeV."),
    ("met_pt_nm1_zoom", "MET without the MET cut, 0–100 GeV", Z),
    ("npv", "Number of good primary vertices", ""),
    ("npv_zoom", "Number of good primary vertices, 10–50", Z),
    ("jet_RobustParTB", "Leading-jet RobustParT B score", ""),
    ("jet_RobustParTCvL", "Leading-jet RobustParT CvL score", ""),
    ("jet_RobustParTCvB", "Leading-jet RobustParT CvB score", ""),
    ("jany_abseta", "Leading jet at any η (pT > 15 GeV): |η|", "All cuts. Not a selected jet: the hardest jet anywhere in the "
     "detector, so forward jets show up here. This is where the recipe acts (2.5 < |η| < 3: rule 1; 2.5–5 below 50 GeV: "
     "full recipe)."),
    ("jany_pt", "Leading jet at any η (pT > 15 GeV): pT", "All cuts. In the full recipe, forward jets below 50 GeV are gone, "
     "so a softer central jet or none takes their place."),
]
TAG_VARS = ["met_pt_nm1", "met_pt_nm1_zoom", "met_pt", "n_jet", "jet_pt", "jet_eta", "pt_balance", "z_pt"]
TITLE = {v: (t, e) for v, t, e in VARS}

# written by hand after looking at the plots and numbers (2026-12-06)
FINDINGS = [
    ("The recipe closes the MET gap: MET 50–100 GeV data/MC 0.69 → 0.79 → 0.97 (ee) and 0.68 → 0.81 → 1.01 (μμ)",
     "baseline → rule 1 → full recipe, no tag, all cuts except MET. Rule 1 (JER only for gen-matched jets at 2.5 < |η| < 3) "
     "closes about a third of the gap, removing the soft forward jets the rest. χ²/ndf of the MET distribution: 138 → 96 → 87 "
     "(ee), 271 → 147 → 99 (μμ), 40 bins. Same in the tagged regions: 0.64–0.86 before, 0.87–1.24 after, within the "
     "statistical errors; b-tag Tight μμ stays at 0.86 ± 0.08 (tt̄ is a large part there).", GOOD),
    ("The price: overall data/MC after all cuts goes down by 3 %, 0.969 → 0.940 (ee) and 0.963 → 0.932 (μμ)",
     "The MC MET gets smaller, so more MC events pass MET < 50 GeV; without the soft forward jets the data MET gets slightly "
     "larger. The b/c ratio data/MC moves by at most 2.5 % (Loose 1.00 → 0.99 ee, 1.02 → 1.03 μμ; Tight 0.93 → 0.92 ee, "
     "0.91 → 0.94 μμ), inside the statistical error of 20 files.", OPEN),
    ("Not changed: the jet pT slope (−4 % per 100 GeV), the pT(ℓℓ) slope and the shape of the pT balance",
     "Data stay about 10 % below MC at pT(jet)/pT(ℓℓ) = 0.9–1.3 in all three runs. The selected jets are central, so this "
     "imbalance is not a forward-jet effect; the recipe does not touch it (its χ²/ndf grows only through the lower "
     "normalisation).", INFO),
    ("Forward jets above 50 GeV are still mismodelled, as JME says",
     "Leading jet at any η, all cuts: at 2.75 < |η| < 3 data/MC is 0.31 (ee) / 0.34 (μμ) in the baseline and 0.42 / 0.54 with "
     "the full recipe: MC still has about twice as many such jets as data (too low data response, fake jets from "
     "out-of-time pileup in MC). The pT > 50 GeV cut removes most of them, not all.", INFO),
    ("Proposal: use the JME recipe (both rules) as the nominal for 2022",
     "It is the JetMET recommendation for 2022–2024 and it fixes the MET. Next: the full Summer22 run with the recipe, to "
     "check the normalisation and the b/c ratio with full statistics. The jet pT slope / pT balance needs a separate study "
     "(JES/JER variations).", GOOD),
]


def fmt(x, e=None, p=3):
    return f"{x:.{p}f}" if e is None else f"{x:.{p}f} ± {e:.{p}f}"


def change_line(reg, var, ch):
    n = NUM[reg][var][ch]
    arrow = " → "
    parts = ["data/MC " + arrow.join("%.3f" % n[k]["r"] for k in RUNS),
             "χ²/ndf " + arrow.join("%.0f/%d" % (n[k]["chi2"], n[k]["ndf"]) for k in RUNS)]
    if "slope" in n["base"]:
        parts.append("slope " + arrow.join("%+.1f" % n[k]["slope"][0] for k in RUNS) + " %/100 GeV")
    if "metbins" in n["base"]:
        parts.append("MET 50–100 data/MC " + arrow.join("%.3f" % n[k]["metbins"]["50-100"][0] for k in RUNS))
    return "baseline → rule 1 → full recipe:  " + ";  ".join(parts)


deck = Deck(OUT, "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · JetMET forward-jet recipe · 20 files per sample")

# ------------------------------------------------------------------ cover
fig = page(DARK)
text(fig, 110, 230, "The JetMET forward-jet recipe for 2022, applied to our Z + jet selection", 60, "white", "bold",
     width=1700, ls=1.15)
text(fig, 110, 480, "Every kinematic data/MC distribution in three versions side by side: our v2 setup, JME rule 1 (JER "
     "only for gen-matched jets at 2.5 < |η| < 3), and the full JME recipe (also no jets below 50 GeV at 2.5 < |η| < 5).",
     30, "#C9D3E3", width=1650)
text(fig, 110, 720, f"Same 20 files per sample in all three runs. Z→ee {LUMI['Zee']:.0f} pb⁻¹, Z→μμ {LUMI['Zmm']:.0f} pb⁻¹.",
     27, "white", "bold", width=1650)
text(fig, 110, 880, args.date, 26, "#C9D3E3")
deck.save(fig)

# ------------------------------------------------------------------ question + JME recommendation
fig = page()
y = heading(fig, "Why this test",
            "Group meeting: the 2022 MET problem is known to other groups; does it go away in NanoAODv15 / 2024?") + 10
y = bullets(fig, 110, y, 1700, "What JetMET says (A. Benecke, JetMET, 4 Dec 2025, slides 11–14; PDF in the repo)", [
    "Jets at 2.5 < |η| < 3 (end of the endcap, 'HE spikes' or 'horns') have two problems: the data jet response is too low "
    "in 2022–2024, and out-of-time pileup creates fake jets there, in data and MC.",
    "Recommended for 2022, 2023 and 2024 alike: use only jets with pT > 50 GeV in 2.5 < |η| < 3, and apply the JER smearing "
    "only to gen-matched jets there. For 2022/2023 also pT > 50 GeV in the HF (3 < |η| < 5): low response from radiation "
    "damage, fixed in 2024.",
    "Only the 2025 data are 'much improved'. Nothing about NanoAODv15: the problem is in the detector and the calibration, "
    "not in the NanoAOD format.",
], size=22)
y = bullets(fig, 110, y + 16, 1700, "What we test here", [
    "Does the recipe fix what we see in 2022: MC above data at MET 50–100 GeV (all cuts except MET), and what does it do "
    "to every other distribution?",
    "Earlier: switching JER off completely closed the MET 50–100 gap (data/MC 0.70 → 0.96) but made the jet pT balance "
    "worse; JER only for gen-matched jets in the MET (run C, all |η|) closed about half (0.70 → 0.84).",
], size=22)
note(fig, y + 16, "Not in the JME slides: what to do with the MET",
     "The slides say which jets to use, not how to build the MET. We apply rule 1 to the jets in the type-1 MET as well, and "
     "in the full recipe we remove the soft forward jets from the MET completely (like the 2017 EE-noise MET recipe of "
     "Run 2). This is our choice.", OPEN, size=21)
deck.save(fig)

# ------------------------------------------------------------------ the three runs
fig = page()
y = heading(fig, "The three runs", "Same 20 files per sample, same code (7a7b6c5), same v2 setup; only the forward jets change.") + 10
rows = [
    ["v2 baseline", "all jets", "kept", "kept", "–"],
    ["JME rule 1", "2.5 ≤ |η| < 3: gen-matched only", "kept", "kept", "no (no JER)"],
    ["JME full recipe", "as rule 1", "pT < 50: removed", "pT < 50: removed", "yes"],
]
y = table(fig, 110, y, [("run", 260, "left"), ("JER smearing in MC", 440, "left"),
                        ("jets at 2.5 ≤ |η| < 5", 340, "left"), ("same jets in the MET", 340, "left"),
                        ("data changed?", 280, "left")], rows, 21) + 20
y = bullets(fig, 110, y, 1700, "Details", [
    "Gen-matched = the jet has a generator jet (NanoAOD genJetIdx). The CorrT1METJet (soft jets used only in the MET) never "
    "have one, so in rule 1 none of them is smeared at 2.5 ≤ |η| < 3.",
    "pT for the 50 GeV cut: after the jet energy corrections, and after JER in MC. 'Removed from the MET' = its raw "
    "(muon-subtracted) momentum is added back to the raw MET and it gets no type-1 term, as if the jet were not there.",
    "Our selected jets are central (|η| < 2.5), so the recipe changes the selected events only through the MET < 50 GeV cut "
    "and the jet veto map (which uses smeared pT > 15 GeV).",
    "Data of rule 1 = data of the baseline (same files, no JER in data).",
], size=21)
deck.save(fig)

setup_slides(deck)

# ------------------------------------------------------------------ how to read
fig = page()
y = heading(fig, "How to read the plots") + 10
y = bullets(fig, 110, y, 1700, "Plots", [
    "One page per distribution and channel. Three columns: v2 baseline (left), JME rule 1 (middle), JME full recipe "
    "(right). Same y range in the three columns.",
    "Stack: DY split by the hadron flavour of the leading jet (DY + b, DY + c, DY + light), tt̄ (2ℓ2ν), dibosons (WW, WZ, "
    "ZZ). Black points: data. Hatched: MC statistical uncertainty. MC normalised to the luminosity, not to data.",
    "Lower panel: data/MC. In the middle and right columns the grey dashed line is the baseline data/MC (the black points of the left plot), drawn again so the change is visible. It is not a fit.",
    "Statistics box: data and MC yields, data/MC, mean, RMS, χ²/ndf of data vs MC; slope of data/MC for pT distributions.",
    "Line under the title: the same numbers for the three runs, baseline → rule 1 → full recipe.",
], size=22)
note(fig, y + 10, "Only 20 files per sample",
     "Statistical errors are a few % in the tails. Differences between the runs are partly correlated (same events), so "
     "small shifts can be real even if smaller than the error bars.", INFO, size=21)
deck.save(fig)

# ------------------------------------------------------------------ key numbers
for title, regs in (("Key numbers without a tag requirement", ["incl"]), ("Key numbers in the tagged regions", REGS[1:])):
    fig = page()
    y = heading(fig, title, "data/MC ± stat., all cuts (MET bins: all cuts except MET). Z→ee / Z→μμ.") + 6
    rows = []
    if regs == ["incl"]:
        for k in RUNS:
            def nn(var, ch, key="r"):
                return NUM["incl"][var][ch][k]
            mb = {ch: NUM["incl"]["met_pt_nm1"][ch][k]["metbins"] for ch in CHS}
            rows.append([RNAME[k],
                         " / ".join(f"{nn('jet_pt', ch)['r']:.3f}" for ch in CHS),
                         " / ".join(f"{mb[ch]['0-50'][0]:.3f}" for ch in CHS),
                         " / ".join(f"{mb[ch]['50-100'][0]:.2f}±{mb[ch]['50-100'][1]:.2f}" for ch in CHS),
                         " / ".join(f"{mb[ch]['100-200'][0]:.2f}±{mb[ch]['100-200'][1]:.2f}" for ch in CHS),
                         " / ".join(f"{nn('jet_pt', ch)['slope'][0]:+.1f}" for ch in CHS),
                         " / ".join(f"{nn('z_pt', ch)['slope'][0]:+.1f}" for ch in CHS)])
        y = table(fig, 110, y, [("run", 230, "left"), ("data/MC all cuts", 230, "right"), ("MET 0–50", 220, "right"),
                                ("MET 50–100", 300, "right"), ("MET 100–200", 300, "right"), ("slope jet pT", 200, "right"),
                                ("slope pT(ℓℓ)", 200, "right")], rows, 20) + 20
        rows = []
        for var in ("met_pt_nm1", "jet_pt", "pt_balance", "n_jet", "jany_abseta", "jany_pt", "z_pt"):
            rows.append([TITLE[var][0][:60]] + [" / ".join(f"{NUM['incl'][var][ch][k]['chi2']:.0f}" for ch in CHS)
                                                for k in RUNS] + [str(NUM["incl"][var]["Zee"]["base"]["ndf"])])
        text(fig, 110, y, "χ²/ndf of data vs MC (shape and normalisation, statistical errors), Z→ee / Z→μμ:", 21, ACCENT, "bold")
        y = table(fig, 110, y + 40, [("distribution", 760, "left")] + [(RNAME[k], 260, "right") for k in RUNS]
                  + [("bins", 120, "right")], rows, 19)
        text(fig, 110, y + 14, "Slopes of data/MC in % per 100 GeV (jet pT 30–300, pT(ℓℓ) 0–400 GeV).", 19, BODY, width=1700)
    else:
        for reg in regs:
            row = [rname(reg)]
            for k in RUNS:
                n = NUM[reg]["met_pt_nm1"]
                row.append(" / ".join(f"{n[ch][k]['metbins']['50-100'][0]:.2f}" for ch in CHS))
            for k in RUNS:
                row.append(" / ".join(f"{NUM[reg]['jet_pt'][ch][k]['r']:.3f}" for ch in CHS))
            rows.append(row)
        SH = {"base": "base", "jer": "rule 1", "full": "full"}
        text(fig, 110, y, "Columns: MET 50–100 GeV data/MC (all cuts except MET), then data/MC after all cuts; base = v2 "
             "baseline, full = JME full recipe.", 19, BODY, width=1700)
        y = table(fig, 110, y + 36, [("region", 340, "left")] + [(f"MET50–100 {SH[k]}", 220, "right") for k in RUNS]
                  + [(f"all cuts {SH[k]}", 220, "right") for k in RUNS], rows, 18) + 16
        rows = []
        for wp in "LMT":
            b, c = NUM[f"btagRobustParT_{wp}"]["jet_pt"], NUM[f"ctagRobustParT_{wp}"]["jet_pt"]
            rows.append([f"{WPN[wp]}"] + [" / ".join(f"{b[ch][k]['r'] / c[ch][k]['r']:.3f}" for ch in CHS) for k in RUNS])
        text(fig, 110, y, "b/c ratio, data/MC = (data/MC in b-tag) / (data/MC in c-tag), same WP, all cuts. Z→ee / Z→μμ:", 21,
             ACCENT, "bold")
        y = table(fig, 110, y + 40, [("working point", 340, "left")] + [(RNAME[k], 300, "right") for k in RUNS], rows, 19) + 14
        text(fig, 110, y, "Tagged regions have few events with 20 files (b-tag Tight: about 1/6 of no-tag × purity); errors "
             "on MET 50–100 are 5–15 %.", 19, BODY, width=1700)
    deck.save(fig)

# ------------------------------------------------------------------ findings
if FINDINGS:
    fig = page()
    y = heading(fig, "What the plots show") + 10
    for t, b, style in FINDINGS:
        y = note(fig, y, t, b, style, size=21) + 12
    deck.save(fig)


# ------------------------------------------------------------------ what else changes (shape_zbzc_jmefwd.py)
SC = json.load(open(f"{RD}/shape_check.json"))
SR = SC["results"]
fig = page()
y = heading(fig, "Does the full recipe change anything besides the MET?",
            "Shape check: MC scaled to the data total (the 3 % normalisation change taken out), bins with ≥ 10 MC events; "
            "30 distributions × 7 regions × 2 channels = 420 comparisons, baseline vs full recipe.") + 6
rows = []
for v, lab in (("z_pt", "pT(ℓℓ)"), ("lep0_pt", "leading-lepton pT"), ("lep1_pt", "second-lepton pT"),
               ("jet_pt", "leading-jet pT"), ("jet1_pt", "second-jet pT")):
    row = [lab]
    for ch in CHS:
        b, f = SR[f"{v}|incl|{ch}"]["base"], SR[f"{v}|incl|{ch}"]["full"]
        row.append(f"{b['slope'][0]:+.1f} ± {b['slope'][1]:.1f} → {f['slope'][0]:+.1f}")
        row.append(f"{b['chi2']:.0f} → {f['chi2']:.0f} / {b['ndf']}")
    rows.append(row)
text(fig, 110, y, "No tag: slope of data/MC (% per 100 GeV) and shape χ²/ndf, baseline → full recipe", 21, ACCENT, "bold")
y = table(fig, 110, y + 40, [("distribution", 360, "left"), ("slope Z→ee", 300, "right"), ("shape χ² Z→ee", 250, "right"),
                             ("slope Z→μμ", 300, "right"), ("shape χ² Z→μμ", 250, "right")], rows, 19) + 14
NB = {"npv": ["< 15", "15–25", "25–35", "35–45", "≥ 45"], "n_jet": ["0", "1", "2", "3", "≥ 4"]}
rows = []
for v, lab in (("npv", "vertices"), ("n_jet", "jets")):
    for ch in CHS:
        r = SR[f"{v}|incl|{ch}"]
        rows.append([f"{lab}, {CHS[ch]}", " ".join(f"{x:.2f}" for x in r["base"]["groups"]),
                     " ".join(f"{x:.2f}" for x in r["full"]["groups"])])
text(fig, 110, y, "Shape of data/MC versus pileup and number of jets (bins: vertices < 15, 15–25, 25–35, 35–45, ≥ 45; "
     "jets 0, 1, 2, 3, ≥ 4)", 21, ACCENT, "bold")
y = table(fig, 110, y + 40, [("", 300, "left"), ("v2 baseline", 520, "right"), ("JME full recipe", 520, "right")], rows, 19) + 16
nw = sum(1 for fl in SC["flags"] if fl[5] == "worse")
nb = len(SC["flags"]) - nw
y = note(fig, y, f"{len(SC['flags'])} of 420 shapes change by more than 2σ: {nb} better (all of them MET), {nw} worse",
         "Worse: vertices (Z→ee, χ² 72 → 93 / 41) and the number of jets (Z→μμ, 74 → 83 / 5), both small; the CvB score "
         "(Z→μμ, 149 → 169 / 49) without a pattern. pT(ℓℓ), the lepton and jet η/φ and m(ℓℓ) do not change.", INFO, size=20) + 10
note(fig, y, "New: a mild pileup dependence",
     "Z→μμ data/MC goes from 1.12 to 1.15 at < 15 vertices and from 0.99 to 0.94 at ≥ 45: removing the fake forward "
     "pileup jets lowers the MC MET most at high pileup, so more high-pileup MC events pass MET < 50 GeV. Z→ee already "
     "had a strong slope (1.31 → 0.70) before. To be checked with full statistics.", OPEN, size=20)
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
    image(fig, f"{RD}/plots_{reg}/{var}_{ch}.png", y + 8, hmax=1030 - y - 8)
    deck.save(fig)


for reg in REGS:
    vars_ = [v for v, _, _ in VARS if v in NUM[reg]] if reg == "incl" else TAG_VARS
    fig = page(DARK)
    yy = text(fig, 110, 160, rname(reg)[0].upper() + rname(reg)[1:], 64, "white", "bold", width=1700)
    text(fig, 110, yy + 30, f"{2 * len(vars_)} pages follow: each distribution for Z→ee, then Z→μμ."
         + ("" if reg == "incl" else " Only the distributions that the recipe can change, to keep the deck short."),
         28, "#C9D3E3", width=1650)
    deck.save(fig)
    for var in vars_:
        for ch in CHS:
            plot_page(reg, var, ch)

deck.close()
print(OUT)
