"""Stand-alone slides (2026-12-06): what we changed to fix the MET (JetMET forward-jet recipe), where the recipe comes
from, which cuts / corrections / SFs are applied, how it differs from run v2, and whether it can be the nominal.

Numbers are read from the full Summer22 runs: v2 (hists_zbzc_run3_full_v2) and v2 + recipe (hists_zbzc_run3_full_v2jme).
Usage:  PYTHONPATH=$PWD python make_zbzc_jme_recipe_slides_pdf.py
        (+ ZBZC_PPTX=1 PYTHONPATH=$PWD:/uscms_data/d3/psrivast/pylibs_pptx for an editable .pptx)
Output: hists_zbzc_run3_full_v2jme/Summer22/slides_zbzc_jme_recipe_Summer22.pdf
"""
import json
import os

RD = "hists_zbzc_run3_full_v2jme/Summer22"
os.environ["ZBZC_DECK_DIR"] = RD
import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import ACCENT, BODY, DARK, GOOD, INFO, MUTED, OPEN, Deck, box, heading, note, page, table, text  # noqa: E402,E501

TALK = ("https://indico.cern.ch/event/1615783/contributions/6811120/attachments/3186812/5672346/"
        "20251204_JetMET_PerformanceRun3.pdf")
T1MET = "https://cms-jerc.web.cern.ch/Type1MET/"
OUT = f"{RD}/slides_zbzc_jme_recipe_Summer22.pdf"

NUM = json.load(open(f"{RD}/jmefwd_vs_v2/numbers_incl.json"))
CMP = json.load(open(f"{RD}/compare_v1/compare_v1.json"))
SC = json.load(open(f"{RD}/jmefwd_vs_v2/shape_check.json"))["results"]


def link(fig, url):
    fig.texts[-1].set_url(url)


def grid(fig, x, y, cols, rows, size=19, hsize=20):
    """Table with wrapped cells: cols = [(header, width)], rows = [[cell, ...]]; returns the y below it."""
    tw = sum(w for _, w in cols)
    pad = 10

    def row(cells, yy, bold, shade=None):
        hs = []
        for (_, w), c in zip(cols, cells):
            n = common.wrap(c, size if not bold else hsize, w - 2 * pad, bold).count("\n") + 1
            hs.append(n * (hsize if bold else size) * 1.28)
        h = max(hs) + 2 * pad
        if shade:
            box(fig, x, yy, tw, h, shade)
        cx = x
        for (_, w), c in zip(cols, cells):
            text(fig, cx + pad, yy + pad, c, hsize if bold else size, DARK if not bold else ACCENT,
                 "bold" if bold else "normal", width=w - 2 * pad, ls=1.28)
            cx += w
        box(fig, x, yy + h - 1, tw, 2 if bold else 1, DARK if bold else "#C9D3E3")
        return yy + h

    y = row([c for c, _ in cols], y, True)
    for i, r in enumerate(rows):
        y = row(r, y, False, "#F1F5FB" if i % 2 else None)
    return y


deck = Deck(OUT, "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · how the MET was fixed: the JetMET forward-jet recipe")

# ------------------------------------------------------------------ 1. what changed
fig = page()
y = heading(fig, "What we changed to fix the MET: the JetMET forward-jet recipe",
            "Run v2 (before) and v2 + recipe (now) use the same files, cuts, corrections and scale factors. Only the "
            "treatment of jets at |η| ≥ 2.5 in MC smearing, in the jet collection and in the MET is different.")
y = text(fig, 110, y + 6, "Where the recipe comes from", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "A. Benecke for JetMET, “Jet performance & calibration in Run 3 data”, 4 Dec 2025, slides 13–14 "
         "(table “Mitigation techniques”: for 2022 and 2023, HE 2.5 < |η| < 3: pT > 50 GeV + JER for gen-matched jets "
         "only; HF 3 < |η| < 5: pT > 50 GeV). Reason given: too low data response and fake jets from out-of-time pileup "
         "in MC.", 19, DARK, width=1700, ls=1.3)
y = text(fig, 130, y + 2, TALK, 16, ACCENT, width=1700)
link(fig, TALK)
y = text(fig, 130, y, "Copy in the repository: src/BTVNanoCommissioning/20251204_JetMET_PerformanceRun3.pdf. "
         "Propagation to the type-1 MET as in the JME page " + T1MET, 16, BODY, width=1700)
link(fig, T1MET)
y = grid(fig, 110, y + 14, [("", 330), ("Run v2 (before)", 640), ("Now: v2 + JetMET recipe", 730)], [
    ["JER smearing in MC, 2.5 ≤ |η| < 3",
     "All jets: gen-matched jets scaled with the JER SF, unmatched jets (mostly pileup) smeared at random. The JER SF "
     "here is 1.60–1.64 at pT = 30 GeV, so soft pileup jets get large random kicks.",
     "Only gen-matched jets are smeared; unmatched jets keep their JEC-corrected pT."],
    ["Jets with pT < 50 GeV at 2.5 ≤ |η| < 5 (data and MC)",
     "Kept in the jet collection and in the type-1 MET.",
     "Removed from the jet collection. pT is the fully corrected (and in MC smeared) pT."],
    ["Type-1 PUPPI MET (recomputed from RawPuppiMET)",
     "All jets (Jet + CorrT1METJet), with the smeared pT in MC; then the MET XY correction.",
     "Same JER rule. Removed jets are taken out of the MET completely: their raw momentum is taken out of the raw MET "
     "and they get no type-1 term. This MET treatment is our choice; the slides do not specify it."],
    ["Everything else",
     "Run v2 setup (next slide).",
     "Identical: same files, cuts, JEC, lepton corrections, scale factors, weights (incl. Z pT weights from run v2)."],
], size=18, hsize=20)
note(fig, y + 14, "In our selection the recipe acts only through the MET < 50 GeV cut",
     "The selected (and tagged) jet always has |η| < 2.5, which the recipe does not touch. Events before the MET cut: "
     "data 415 123 → 415 088 (Z→ee), MC unchanged within 0.05 %. What changes is which events pass MET < 50 GeV.",
     INFO, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 2. cuts / corrections / SFs
fig = page()
y = heading(fig, "Cuts, corrections and scale factors (identical before and now)",
            "All corrections from the CMS jsonPOG files (/cvmfs/cms-griddata.cern.ch/cat/metadata), Summer22 versions. "
            "Data: 2022 C–D (22Sep2023, NanoAODv12), 7.99 fb⁻¹ (ee), 7.98 fb⁻¹ (μμ). MC: Run3Summer22 NanoAODv12.")
L = [("Event selection, in this order", [
    "Trigger: HLT_Ele30_WPTight_Gsf (Z→ee), HLT_IsoMu24 (Z→μμ); golden JSON; MET filters.",
    "Electrons: pT > 25 GeV, |η| < 2.4, cut-based Tight, barrel–endcap gap removed, dxy/dz cuts.",
    "Muons: pT > 26 GeV, |η| < 2.4, Tight ID, PF isolation (ΔR = 0.4) < 0.15.",
    "Two leptons of the channel, leading pT > 35 GeV, opposite charge, 71 < m(ℓℓ) < 111 GeV.",
    "Type-1 PUPPI MET < 50 GeV (against tt̄).",
    "≥ 1 AK4 PUPPI jet: pT > 30 GeV, |η| < 2.5, Tight-lepton-veto ID, ΔR > 0.4 from the leptons. The leading one "
    "is studied and tagged."]),
     ("b and c tagging (leading jet)", [
         "RobustParT, BTV Summer22 Loose / Medium / Tight working points, each a separate region.",
         "b-tag: B score > cut. c-tag: CvL > cut and CvB > cut."])]
R = [("Jets and MET", [
    "JEC Summer22_22Sep2023_V4 (data per era, MC); JER Summer22_22Sep2023_JRV2 (MC), with the recipe of the previous "
    "slide.",
    "Jet veto map Summer22_23Sep2023_RunCD_V1; PUPPI MET XY correction (JME 2022)."]),
     ("Leptons", ["Electron scale (data) and smearing (MC), EGM; muon scale and smearing, MUO."]),
     ("Event weights and scale factors in MC", [
         "Pileup: LUM puWeights (69.2 mb).",
         "Electrons: reconstruction + Tight ID SF (EGM). Muons: Tight ID + Tight isolation SF (MUO).",
         "Trigger SF for two leptons: [1 − (1−ε₁data)(1−ε₂data)] / [1 − (1−ε₁MC)(1−ε₂MC)] (EGM / MUO efficiencies).",
         "BTV SFs on the tagged jet by its true flavour (b-tag: _comb for b, c, _light; c-tag: _wc for c, _tnp for b, "
         "_light).",
         "DY Z pT weights (not POG), derived in the first full run; DY yield after all cuts kept."])]
for col, x in ((L, 110), (R, 1010)):
    yy = y + 6
    for title, items in col:
        yy = text(fig, x, yy, title, 22, ACCENT, "bold", ls=1.2) + 4
        for it in items:
            yy = text(fig, x, yy, "• " + it, 18, DARK, width=850, indent="   ", ls=1.27) + 4
        yy += 12
deck.save(fig)

# ------------------------------------------------------------------ 3. effect + nominal?
fig = page()
y = heading(fig, "How different are the results, and can this be the nominal?",
            "Full Summer22 data set, same files in both runs. Z→ee / Z→μμ.")
n = NUM["met_pt_nm1"]
mb = lambda k, b: "%.2f / %.2f" % (n["Zee"][k]["metbins"][b][0], n["Zmm"][k]["metbins"][b][0])  # noqa: E731
rows = [["MET 50–100 GeV data/MC (all cuts but MET)", mb("base", "50-100"), mb("full", "50-100")],
        ["MET 100–200 GeV data/MC", mb("base", "100-200"), mb("full", "100-200")],
        ["Shape χ² of the MET distribution (39 bins)",
         "%.0f / %.0f" % (SC["met_pt_nm1|incl|Zee"]["base"]["chi2"], SC["met_pt_nm1|incl|Zmm"]["base"]["chi2"]),
         "%.0f / %.0f" % (SC["met_pt_nm1|incl|Zee"]["full"]["chi2"], SC["met_pt_nm1|incl|Zmm"]["full"]["chi2"])],
        ["Overall data/MC after all cuts (no tag)", "%.3f / %.3f" % (n["Zee"]["base"]["metbins"]["0-50"][0],
                                                                     n["Zmm"]["base"]["metbins"]["0-50"][0]),
         "%.3f / %.3f" % (n["Zee"]["full"]["metbins"]["0-50"][0], n["Zmm"]["full"]["metbins"]["0-50"][0])]]
for wp, wn in (("L", "Loose"), ("M", "Medium"), ("T", "Tight")):
    bc = lambda r, ch: CMP[r][ch]["bc_" + wp]["data"] / CMP[r][ch]["bc_" + wp]["mc"]  # noqa: E731
    rows.append([f"b/c ratio data/MC, {wn}"] + ["%.3f / %.3f" % (bc(r, "Zee"), bc(r, "Zmm")) for r in ("v1", "v2")])
g = {ch: SC[f"npv|incl|{ch}"] for ch in ("Zee", "Zmm")}
rows.append(["data/MC shape at ≥ 45 vertices (npv)", "%.2f / %.2f" % (g["Zee"]["base"]["groups"][-1], g["Zmm"]["base"]["groups"][-1]),
             "%.2f / %.2f" % (g["Zee"]["full"]["groups"][-1], g["Zmm"]["full"]["groups"][-1])])
y = table(fig, 110, y + 4, [("", 620, "left"), ("run v2 (before)", 330, "right"), ("v2 + recipe (now)", 330, "right")],
          rows, 19) + 10
text(fig, 1450, y - 330, "Unchanged (see results deck):\njet pT slope (−4 %/100 GeV),\npT(ℓℓ), pT balance,\nnumber "
     "of jets, leptons, m(ℓℓ).\n\nb/c ratio SF uncertainty:\nLoose +1.5/−2 %,\nMedium +6/−5 %,\nTight +10/−6 %.", 18, BODY,
     ls=1.3)
y = note(fig, y, "Yes, we propose it as the nominal for 2022 (Summer22, and Summer22EE when we run it)",
         "It is the JetMET recommendation for 2022–2024, it fixes the MET in every region, and it leaves the b/c ratio "
         "within 0.4 % and every non-MET distribution unchanged.", GOOD, size=18) + 10
note(fig, y, "Before we freeze it",
     "(1) Overall data/MC drops by 3.3 % (0.94 / 0.93): more MC events pass MET < 50 GeV. It cancels in the b/c ratio but "
     "needs understanding. (2) New pileup trend: data/MC at ≥ 45 vertices 0.93 → 0.86; it can only come through the MET "
     "cut; check with npv stored before the MET cut. (3) Re-derive the Z pT weights with the recipe (made without it). "
     "(4) The MET treatment of removed jets is our choice: confirm with JetMET. (5) 2024 needs only the HE rule plus the "
     "L2L3Residual clipping at 2.0 < |η| < 2.5 (not implemented); 2025 probably needs none.", OPEN, size=18)
deck.save(fig)
deck.close()
