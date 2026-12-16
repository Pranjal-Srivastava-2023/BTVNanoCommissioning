"""Slides (2026-12-15): BTV method 1a event weight w_SF in the Z+jet selection, and the comparison with the BTV
recommendation (BTV wiki "Recommendations for fixedWP SFs", src/BTVNanoCommissioning/Recommendations for fixedWP SFs -
BTV Internal Wiki.pdf) and with two other analyses that use it (Update_ZbJets_27Jan2026.pdf p. 9,
Z_cjets_SMP_v_Meena_21_04_26.pdf p. 13).
Three checks asked by the user: (1) our formula and inputs vs the wiki, (2) the w_SF values (mean, spread, closure,
per-jet factors), (3) our numbers vs the other analyses (efficiencies) and vs the leading-jet SF.
Inputs: make_zbzc_wsf_values.py outputs (<run>/wsf_values/), full maps (hists_zbzc_run3_full_tageff/Summer22/tageff/).
Usage:  PYTHONPATH=$PWD python make_zbzc_wsf_btv_slides_pdf.py [run dir]
Output: <run dir>/slides_zbzc_wsf_btv_Summer22.pdf
"""
import json
import os
import sys

RD = sys.argv[1] if len(sys.argv) > 1 else "hists_zbzc_run3_full_wsf/Summer22"
VD = f"{RD}/wsf_values"
os.environ["ZBZC_DECK_DIR"] = RD
from zbzc_slides_common import ACCENT, DARK, GOOD, INFO, OPEN, Deck, heading, image, note, page, table, text  # noqa: E402,E501

J = json.load(open(f"{VD}/wsf_values.json"))
OUT = f"{RD}/slides_zbzc_wsf_btv_Summer22.pdf"
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
REG = [f"{k}tagAllRobustParT_{w}" for k in "bc" for w in "LMT"]


def rl(r):
    """btagAllRobustParT_T -> b-tag Tight"""
    return f"{r[0]}-tag {WPN[r[-1]]}"


# filled by hand after looking at the full-run numbers (wsf_values.txt) and plots
FINDINGS = json.load(open(f"{VD}/findings.json")) if os.path.exists(f"{VD}/findings.json") else {}


def F(key, default="(to be filled from the full run)"):
    return FINDINGS.get(key, default)


deck = Deck(OUT, "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · BTV method 1a weight w_SF vs the BTV recommendation")

# ------------------------------------------------------------------ 1. question and answer
fig = page()
y = heading(fig, "The b/c-tag event weight w_SF (BTV method 1a): values and comparison with BTV",
            "Asked: compute the method 1a weight w_SF for our Z + jet events with all selected jets and compare it with "
            "the BTV recommendation: is it implemented as BTV says, do the values look as expected, do our numbers "
            "agree with others?")
y = text(fig, 110, y + 4, "The weight (BTV wiki, method 1a)", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "w_SF = Π over tagged jets of SF  ×  Π over untagged jets of (1 − SF·ε) / (1 − ε).  SF = BTV data/MC "
         "scale factor of the jet's working point; ε = MC tagging efficiency of the jet (from our own maps, per pT, |η|, "
         "hadron flavour and process). Every selected jet enters, tagged or not, so the weight also corrects the events "
         "without a tagged jet.", 21, DARK, width=1700, ls=1.3) + 14
y = text(fig, 110, y, "Three checks", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "(1) Our code vs the BTV wiki: formula, jets, SF keys, efficiency maps (pages 3–4).   (2) The w_SF "
         "values: mean, spread, tails, per-jet factors, closure (pages 5–12).   (3) Our numbers vs others: efficiency maps "
         "vs the Z+b and Z+c analyses, w_SF vs the leading-jet SF we used so far (pages 13–15). Page 16: what w_SF "
         "changes in the analysis (data/MC, b/c ratio).", 21, DARK, width=1700,
         ls=1.3) + 14
note(fig, y, "Answer in short", F("answer"), GOOD, size=20)
deck.save(fig)

# ------------------------------------------------------------------ 2. what was run
fig = page()
y = heading(fig, "What we ran",
            "Workflow Zb_Zc_ratio_v2_jmefull_wsf = our nominal Summer22 setup (v2 + JetMET forward-jet recipe, Z pT "
            "weights, all lepton / trigger / pileup SFs) + the method 1a weight on all selected jets.")
rows = [["Data", "Muon + EGamma 2022 C–D (7.99 / 7.98 fb⁻¹, Zee / Zμμ)"],
        ["MC", "DY → ℓℓ amc@NLO (5 LHE pT(ll) slices), tt̄ dileptonic, tW, WW / WZ / ZZ, all files"],
        ["Jets", "AK4 PUPPI, pT > 30 GeV, |η| < 2.5, Tight-lepton-veto ID, ΔR > 0.4 from the leptons"],
        ["Tagger", "RobustParT (btagRobustParTAK4B / CvL / CvB), BTV Summer22 working points L / M / T"],
        ["b-tag region", "≥ 1 selected jet with B > WP. SF: robustParticleTransformer_comb (b and c jets), _light (udsg)"],
        ["c-tag region", "≥ 1 selected jet with CvL > WP and CvB > WP. SF: _wc (c jets), _tnp (b jets), _light (udsg)"],
        ["ε maps", "full MC statistics (run zbzc_run3_full_tageff), all selected jets, no tag requirement, per process "
                   "group DY / tt̄+tW / VV, pT 30–1000 GeV (8 bins) × |η| (5 bins)"],
        ["Outside SF range", "jets beyond the SF validity (c-tag: c jets pT > 200, b jets pT > 300 GeV, |η| > 2.4) "
                             "get the SF at the edge"]]
y = table(fig, 110, y + 6, [("", 300, "left"), ("", 1400, "left")], rows, 18) + 12
note(fig, y, "New in this run", "Besides the regions themselves, the run stores every event's w_SF (events with ≥ 1 tagged "
     "jet and with 0 tagged jets) and every jet's factor (SF if tagged, (1 − SF·ε)/(1 − ε) if not), so the values can be "
     "checked directly. b-tag and c-tag are separate regions with separate weights (the wiki forbids combining their SFs).",
     INFO, size=19)
deck.save(fig)

# ------------------------------------------------------------------ 3-4. check 1: implementation vs wiki
CHECK1 = [
    ("Formula", "Π tagged SF·ε/ε × Π untagged (1 − SF·ε)/(1 − ε)", "same; tagged factor = SF (ε cancels)", "✓"),
    ("Which jets", "every jet whose tag status is used", "all selected jets (pT > 30, |η| < 2.5, ID, ΔR)", "✓"),
    ("Tagged or not", "reco level: jet passes the WP or not", "B > WP (b-tag); CvL and CvB > WP (c-tag)", "✓"),
    ("Charm, b-tag WP", "c jets get the b-jet SF (common SFs)", "_comb for hadronFlavour 4 and 5", "✓"),
    ("b-tag and c-tag", "must not be combined (not multiplicative)", "separate regions, separate weights", "✓"),
    ("Several WPs", "combined weight with 'L but not T' factors", "one WP per region: single-WP formula", "✓"),
    ("ε definition", "N(tagged) / N(all) per true flavour, pT, |η|", "per hadronFlavour b / c / light", "✓"),
    ("ε phase space", "after the selection, no b-tag requirement", "full Z + jet selection, no tag cut", "✓"),
    ("ε pT bins", "20, 30, 50, 70, 100, 140, 200, 300, 600, 1000", "same edges from our 30 GeV threshold", "✓"),
    ("ε |η| bins", "as the MC statistics allow", "5 bins of 0.5 up to 2.5", "✓"),
    ("ε per process", "separate groups where ε differs", "DY / tt̄ + tW / VV maps", "✓"),
    ("ε weighting", "not specified", "sample-weighted counts (maps deck)", "choice"),
    ("Negative factor", "multi-WP only: set factor to 1", "single WP: 1 − SF·ε < 0 set to 0", F("neg_status", "?")),
    ("SF out of range", "not specified on this page", "SF at the edge of its pT / |η| range", "choice"),
]
for part, sl in ((1, slice(0, 7)), (2, slice(7, None))):
    fig = page()
    y = heading(fig, f"Check 1: our implementation vs the BTV wiki ({part}/2)",
                "Wiki: 'Recommendations for Fixed Working Point SFs' (version uploaded 15 Dec 2026). ✓ = as recommended.")
    rows = [list(r) for r in CHECK1[sl]]
    y = table(fig, 110, y + 6, [("item", 270, "left"), ("BTV wiki", 690, "left"), ("our code", 640, "left"),
                                ("", 100, "left")], rows, 20) + 14
    if part == 1:
        note(fig, y, "Same recipe as the Z+b analysis update (27 Jan 2026, p. 9)",
             "Method 1a with robustParticleTransformer_comb for b and c jets and _light for light jets, efficiency maps "
             "per MC sample. They use jets from pT > 20 GeV; we start at our 30 GeV jet threshold.", GOOD, size=19)
    else:
        note(fig, y, "Two choices the wiki does not fix",
             "(a) How the jets are counted in the ε maps (we explained the sample-weighted counts in the maps deck). "
             "(b) What to do with jets outside the SF range. The negative-factor rule only exists for several WPs; for "
             "one WP we set the factor to 0. " + F("neg_note", ""), OPEN, size=19)
        y = 0
    deck.save(fig)

# ------------------------------------------------------------------ 5. check 2: summary table
fig = page()
y = heading(fig, "Check 2: the w_SF values, all MC",
            "Per region: events with ≥ 1 tagged jet and with 0 tagged jets, mean w_SF (cross-section weighted), the range "
            "of 98 % of the events (1 %–99 % quantiles, unweighted) and the closure. The comparison with the leading-jet SF is "
            "on page 15.")
rows = []
A = J["all"]
for r in REG:
    p, f = A[r]["pass"], A[r]["fail"]
    rows.append([rl(r), f"{p['n']:,}", f"{p['mean']:.3f}", f"{p['q01']:.2f}–{p['q99']:.2f}", f"{f['n']:,}",
                 f"{f['mean']:.3f}", f"{f['q01']:.2f}–{f['q99']:.2f}", f"{A[r]['closure']:.4f}"])
y = table(fig, 110, y + 6, [("region", 220, "left"), ("≥1 tag: events", 220, "right"), ("<w_SF>", 130, "right"),
                            ("98 %", 170, "right"), ("0 tag: events", 220, "right"), ("<w_SF>", 130, "right"),
                            ("98 %", 170, "right"), ("closure", 150, "right")],
          rows, 17) + 10
y = text(fig, 110, y, "closure = [Σ w·w_SF (≥ 1 tag) + Σ w·w_SF (0 tag)] / Σ w (all events). It must be 1 if the ε maps "
         "describe the MC: then w_SF only moves events between tagged and untagged, it does not change the total.", 17, DARK,
         width=1700, ls=1.3) + 10
note(fig, y, F("table_title"), F("table_body"), GOOD, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 6-8. distributions
for r in ("btagAllRobustParT_T", "ctagAllRobustParT_T", "ctagAllRobustParT_L"):
    fig = page()
    y = heading(fig, f"w_SF distribution, RobustParT {rl(r)}",
                "Fraction of MC events per w_SF value (bin width 0.01), events with ≥ 1 tagged jet (red) and with 0 tagged "
                "jets (blue), per process group; log scale.")
    y = image(fig, f"{VD}/dist_{r}.png", y, x=360, w=1200, hmax=600) + 8
    note(fig, y, F(f"dist_{r}_title"), F(f"dist_{r}_body"), INFO, size=18)
    deck.save(fig)

# ------------------------------------------------------------------ 9-11. per-jet factors
for r in ("btagAllRobustParT_T", "ctagAllRobustParT_T", "ctagAllRobustParT_L"):
    fig = page()
    y = heading(fig, f"Per-jet factors, RobustParT {rl(r)}",
                "Left: SF of the tagged jets. Right: (1 − SF·ε)/(1 − ε) of the untagged jets, before any clipping. Per "
                "hadron flavour, all MC, unweighted jets.")
    y = image(fig, f"{VD}/jetfac_{r}.png", y, x=60, w=1800, hmax=560) + 8
    note(fig, y, F(f"fac_{r}_title"), F(f"fac_{r}_body"), INFO, size=18)
    deck.save(fig)

# ------------------------------------------------------------------ 12. mean vs njet
fig = page()
y = heading(fig, "Mean w_SF vs the number of selected jets",
            "More jets = more factors in the product. Events with ≥ 1 tagged jet (solid) and 0 tagged jets (dashed), "
            "L / M / T, all MC, cross-section weighted.")
y = image(fig, f"{VD}/mean_vs_njet.png", y, x=60, w=1800, hmax=600) + 8
note(fig, y, F("njet_title"), F("njet_body"), INFO, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 13. check 3a: eps vs Z+b
fig = page()
y = heading(fig, "Check 3a: our efficiency maps vs the Z+b analysis (RobustParT b-tag Tight)",
            "Z+b update, 27 Jan 2026, p. 9: 2022 E–G (post-EE) MC, Z → μμ, jets pT > 20 GeV. Ours: Summer22 (2022 C–D) "
            "DY+jets, all selected jets, sample-weighted counts. Values in %, read off their map.")
ZB = [["b jets", "|η| < 0.5", "80–81", "77", "57", "80.8", "78.1", "74.1"],
      ["", "0.5–1.0", "78–79", "79", "50", "79.2", "77.0", "69.0"],
      ["", "1.0–1.5", "73–76", "66", "—", "73.5", "71.2", "57.2"],
      ["", "1.5–2.0", "71", "67", "—", "70.9", "69.9", "50.0"],
      ["", "2.0–2.5", "63–64", "60", "—", "66.0", "59.8", "49.9"],
      ["c jets", "all |η|", "2–3", "2–3", "5–8", "2.6–4.0", "2.2–3.7", "2–11"]]
y = table(fig, 110, y + 6, [("", 150, "left"), ("|η|", 170, "left"), ("Z+b: 200–300 GeV", 250, "right"),
                            ("300–600", 180, "right"), ("600–1000", 180, "right"), ("ours: 200–300 GeV", 270, "right"),
                            ("300–600", 180, "right"), ("600–1000", 180, "right")], ZB, 20) + 14
note(fig, y, F("zb_title", "Same size and shape: b-jet efficiency 77–81 % in the barrel, falling to 60–66 % at |η| > 2, "
                     "c-jet mistag 2–3 %"),
     F("zb_body", "Their bins above 300 GeV are wider (300–600 and 600–1000 GeV in |η| < 1 only), and their sample is "
       "2022 post-EE, ours pre-EE, so only agreement in size is expected. Above 600 GeV both maps have large statistical "
       "errors (their 50–57 %, ours 69–74 % in |η| < 1)."), GOOD, size=17)
deck.save(fig)

# ------------------------------------------------------------------ 14. check 3b: eps vs Z+c
fig = page()
y = heading(fig, "Check 3b: our efficiency maps vs the Z+c analysis (ParticleNet c-tag Tight)",
            "Z+c (SMP-V meeting, 21 Apr 2026, p. 13): 2022 post-EE MC (26.67 fb⁻¹ = 2022 E–G), ParticleNet c-tag Tight. Ours: Summer22 DY+jets, "
            "PNet c-tag Tight (our appendix tagger), all selected jets. In %, read off their plots.")
ZC = [["c-tag efficiency (c jets)", "≈ 40 → 52 % (100 GeV) → 47 % (200–300) → 40 % (500)", "42 → 51 % (100–200) → 48 % (200–300) → 44 % (300–600)"],
      ["  vs |η|", "≈ 48 % central → 30 % at |η| = 2.5", "49 % (|η| < 1) → 35 % (2.0–2.5)"],
      ["b mistag", "≈ 22 % at 30 GeV → 15–20 %", "21 % (30–50) → 17 % (70–300) → 19 % (300–600)"],
      ["light mistag", "≈ 2–3 %", "2.9–3.3 % (falls to 2.5 % above 300 GeV)"]]
y = table(fig, 110, y + 6, [("", 380, "left"), ("Z+c analysis", 640, "left"), ("ours (DY, sample-weighted)", 680, "left")],
          ZC, 20) + 14
note(fig, y, F("zc_title", "Same values and the same pT and |η| shapes within the precision of reading their plots"),
     F("zc_body", "Both: the c-tag efficiency rises to a maximum near 100–200 GeV and falls in the endcap; the b mistag "
       "falls with pT; the light mistag is 2–3 %. Our main tagger is RobustParT; PNet is shown here only because the Z+c "
       "analysis uses it."), GOOD, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 15. check 3c: w_SF vs leading-jet SF
fig = page()
y = heading(fig, "Check 3c: w_SF (all jets) vs the SF of the leading jet (our method so far)",
            "Mean weight of the MC events in the tagged region: method 1a over all selected jets (≥ 1 tagged) vs the SF of "
            "the leading jet in the leading-jet region. Per process group, ee + μμ; plain means over the MC events (no "
            "cross-section or event weight), the same for both columns.")
rows = []
for r in REG:
    row = [rl(r)]
    for g in ("all", "DY", "top", "VV"):
        if g in J and r in J[g]:
            row += [f"{J[g][r]['pass']['mean_raw']:.3f}", f"{J[g][r].get('lead_mean_sf', float('nan')):.3f}"]
        else:
            row += ["—", "—"]
    rows.append(row)
cols = [("region", 220, "left")]
for g in ("all MC", "DY+jets", "tt̄ + tW", "VV"):
    cols += [(f"{g}: w_SF", 200, "right"), ("lead SF", 160, "right")]
y = table(fig, 110, y + 6, cols, rows, 19) + 14
note(fig, y, F("lead_title"), F("lead_body"), INFO, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 16. what w_SF changes in the analysis
CMP = json.load(open(f"{RD}/wsf_vs_lead/compare.json"))
fig = page()
y = heading(fig, "What w_SF changes in the analysis: data/MC and the b/c-tag ratio",
            "Leading-jet regions (leading jet tagged, MC × SF of the leading jet, our method so far) vs all-jet regions "
            "(≥ 1 selected jet tagged, MC × w_SF). Data/MC with statistical error; b/c = b-tag yield / c-tag yield, "
            "double ratio data/MC with the MC SF uncertainty on it (all-jet: w_SF up/down).")
rows = []
for ch in ("Zee", "Zmm"):
    C = CMP[ch]
    for w in "LMT":
        a, b = C[f"btagRobustParT_{w}"], C[f"btagAllRobustParT_{w}"]
        c, d = C[f"ctagRobustParT_{w}"], C[f"ctagAllRobustParT_{w}"]
        bl, ba = C[f"bc_lead_{w}"], C[f"bc_all_{w}"]
        rows.append([ch if w == "L" else "", WPN[w],
                     f"{a['r']:.3f} → {b['r']:.3f}", f"{c['r']:.3f} → {d['r']:.3f}",
                     f"{bl['dr']:.3f} ± {bl['dr_e']:.3f}", f"{ba['dr']:.3f} ± {ba['dr_e']:.3f}",
                     f"+{100 * ba['sf_unc'][0]:.1f} / {100 * ba['sf_unc'][1]:.1f} %"])
y = table(fig, 110, y + 6, [("", 90, "left"), ("WP", 130, "left"), ("b-tag data/MC: lead → all", 330, "right"),
                            ("c-tag data/MC: lead → all", 330, "right"), ("b/c data/MC: lead", 240, "right"),
                            ("all", 220, "right"), ("SF unc. (all)", 230, "right")], rows, 18) + 12
note(fig, y, F("ana_title"), F("ana_body"), INFO, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 17. conclusions
fig = page()
y = heading(fig, "Conclusions and open points", "")
y = note(fig, y + 4, "Done", F("concl_done"), GOOD, size=19) + 10
y = note(fig, y, "Not done / open", F("concl_open"), OPEN, size=19) + 10
note(fig, y, "Next (proposed)", F("concl_next"), INFO, size=19)
deck.save(fig)
deck.close()
print("wrote", OUT, deck.n, "pages")
