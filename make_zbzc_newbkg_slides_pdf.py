"""Slides (2026-12-10): do the extra backgrounds the group asked for matter? 20-file test of tt semileptonic, tt fully
hadronic, single top t-/s-channel and tW (+ tt dileptonic ext1 as a cross-check), on top of the full Summer22 run with
the JetMET forward-jet recipe (zbzc_run3_full_v2jme). ZH not run (no cross-section yet).

Numbers from compare_zbzc_newbkg.py (hists_zbzc_run3_20f_newbkg/Summer22/newbkg_yields.json).
Usage:  PYTHONPATH=$PWD python make_zbzc_newbkg_slides_pdf.py
Output: hists_zbzc_run3_20f_newbkg/Summer22/slides_zbzc_newbkg_Summer22.pdf
"""
import json
import os

# ZBZC_NEWBKG_FULL=1 (2026-12-10): the same slides with ALL files of the new samples (run zbzc_run3_full_newbkg;
# tt hadronic not run there) -> slides_zbzc_newbkg_full_Summer22.pdf, also copied next to the combined run
FULL = os.environ.get("ZBZC_NEWBKG_FULL") == "1"
RD = "hists_zbzc_run3_full_newbkg/Summer22" if FULL else "hists_zbzc_run3_20f_newbkg/Summer22"
TESTW = "full statistics" if FULL else "20-file test"
os.environ["ZBZC_DECK_DIR"] = RD
from zbzc_slides_common import ACCENT, BODY, DARK, GOOD, INFO, OPEN, Deck, heading, image, note, page, table, text  # noqa: E402,E501

OUT = f"{RD}/slides_zbzc_newbkg{'_full' if FULL else ''}_Summer22.pdf"
J = json.load(open(f"{RD}/newbkg_yields.json"))
NEV = json.load(open(f"metadata/Zb_Zc_ratio_run3_Summer22_newbkg_{'full' if FULL else '20files'}_nevents.json"))
XS = json.load(open("metadata/Zb_Zc_ratio_xsections_run3.json"))
REG = [("incl", "no tag"), ("btagRobustParT_L", "b-tag L"), ("btagRobustParT_M", "b-tag M"),
       ("btagRobustParT_T", "b-tag T"), ("ctagRobustParT_L", "c-tag L"), ("ctagRobustParT_M", "c-tag M"),
       ("ctagRobustParT_T", "c-tag T")]
GROUPS = ["tW", "tt semilep"] + ([] if FULL else ["tt had"]) + ["t-channel", "s-channel"]

deck = Deck(OUT, f"Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · extra backgrounds ({TESTW})")

# ------------------------------------------------------------------ 1. question + what was run
fig = page()
y = heading(fig, "Do the extra backgrounds the group asked for matter?",
            "Question from the group: add tt̄ semileptonic and fully hadronic, single top (t-, s-channel, tW), "
            "diboson and ZH. WW, WZ, ZZ and tt̄ dileptonic are already in our full Summer22 run.")
y = text(fig, 110, y + 4, "What we did", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, ("After a 20-file test of every missing sample, we ran ALL files of single top (tW, t-, s-channel), "
         "tt̄ semileptonic and tt̄ dileptonic ext1 (tt̄ fully hadronic dropped: 1 raw event of 5.6M in the test), with exactly "
         if FULL else "We ran every sample that was missing on 20 files (spread evenly over the DAS dataset), with exactly ")
         + "the selection of the full Summer22 run with the JetMET forward-jet recipe (workflow Zb_Zc_ratio_v2_jmefull: "
         "same cuts, corrections, scale factors and weights). Each sample is scaled to the full data set with "
         "cross-section × lumi / Σ(genWeight of the processed files), L = 7.99 fb⁻¹ (ee), 7.98 fb⁻¹ (μμ). The new samples are ADDED "
         "on top of the existing MC (DY + tt̄ dilep + VV); nothing is replaced. All processed event counts equal DAS.",
         19, DARK, width=1700, ls=1.3)
DS = [("TTtoLNu2Q (tt̄ semilep.), v5-v2 + ext1", "TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8", "126.7M", "NNLO, PDG 2025 BR"),
      ("TTto4Q (tt̄ hadronic), v5-v2 + ext1", "TTto4Q_TuneCP5_13p6TeV_powheg-pythia8", "105.4M", "xsection.py (auto)"),
      ("TTto2L2Nu ext1 (cross-check only)", "TTto2L2Nu_TuneCP5_13p6TeV_powheg-pythia8", "24.0M", "NNLO, PDG 2025 BR"),
      ("t-channel top (TBbarQ, 4FS)", "TBbarQ_t-channel_4FS_TuneCP5_13p6TeV_powheg-madspin-pythia8", "3.0M", "TOP-22-012"),
      ("t-channel antitop (TbarBQ, 4FS)", "TbarBQ_t-channel_4FS_TuneCP5_13p6TeV_powheg-madspin-pythia8", "1.4M", "TOP-22-012"),
      ("s-channel top (ℓ+ν b̄)", "TBbartoLplusNuBbar-s-channel-4FS_TuneCP5_13p6TeV_amcatnlo-pythia8", "1.3M",
       "NNLO ref. × BR(W→ℓν)"),
      ("s-channel antitop (ℓ−ν b)", "TbarBtoLminusNuB-s-channel-4FS_TuneCP5_13p6TeV_amcatnlo-pythia8", "0.8M",
       "NNLO ref. × BR(W→ℓν)"),
      ("tW⁻, DR, ≥ 1 lepton", "TWminus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8", "1.5M", "TOP-22-012"),
      ("t̄W⁺, DR, ≥ 1 lepton", "TbarWplus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8", "1.4M", "TOP-22-012")]
rows = [[lab, f"{XS[k]:g}", n, f"{NEV[k] / 1e6:.2f}M", src] for lab, k, n, src in DS if k in NEV]
y = table(fig, 110, y + 10, [("Sample (Run3Summer22NanoAODv12)", 640, "left"), ("σ [pb]", 150, "right"),
                             ("events in DAS", 220, "right"), ("processed", 190, "right"), ("σ source", 450, "left")],
          rows, 18) + 10
note(fig, y, "Not run: ZH (H→bb, Z→ℓℓ)",
     "No cross-section in the framework yet. Expected to be tiny (σ × BR ≈ 0.05 pb, a few tens of events per channel), "
     "but it is a real Z + bb̄ process in the b-tag region; we add it once the cross-section is fixed.", INFO, size=18)
deck.save(fig)

# ------------------------------------------------------------------ 1b. cuts / corrections / SFs
fig = page()
y = heading(fig, "Cuts, corrections and scale factors (same as the full Summer22 run with the JME recipe)",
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
    "recipe deck (slides_zbzc_jme_recipe_Summer22.pdf).",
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

# ------------------------------------------------------------------ 2. table
fig = page()
y = heading(fig, "How big are they? Share of the total MC after all cuts",
            "Yield of each new sample in % of the total MC of the full Summer22 run (DY + tt̄ dilep + VV). "
            "Z→ee / Z→μμ. Last column: data/MC without → with all new samples added.")


def pct(reg, ch, g):
    return 100 * J[reg][ch][g]["yield"] / J[reg][ch]["MC_full"]


rows = []
for reg, lab in REG:
    r = [lab, "%.1f / %.1f" % (100 * J[reg]["Zee"]["tt_full"] / J[reg]["Zee"]["MC_full"],
                               100 * J[reg]["Zmm"]["tt_full"] / J[reg]["Zmm"]["MC_full"])]
    for g in GROUPS:
        if g in ("tW", "tt semilep"):
            r.append("%.3f / %.3f" % (pct(reg, "Zee", g), pct(reg, "Zmm", g)))
        else:
            r.append("%.4f / %.4f" % (pct(reg, "Zee", g), pct(reg, "Zmm", g)))
    d = [J[reg][ch]["data"] / J[reg][ch]["MC_full"] for ch in ("Zee", "Zmm")]
    d1 = [J[reg][ch]["data"] / (J[reg][ch]["MC_full"] + J[reg][ch]["new_total"]["yield"]) for ch in ("Zee", "Zmm")]
    r.append("%.3f→%.3f / %.3f→%.3f" % (d[0], d1[0], d[1], d1[1]))
    rows.append(r)
HDR = {"tW": ("tW", 210), "tt semilep": ("tt̄ semilep", 210), "tt had": ("tt̄ had", 200), "t-channel": ("t-channel", 200),
       "s-channel": ("s-channel", 200)}
y = table(fig, 60, y + 4, [("region", 140, "left"), ("tt̄ dilep (in)", 200, "right")]
          + [(HDR[g][0], HDR[g][1], "right") for g in GROUPS] + [("data/MC before → after", 440, "right")], rows, 17) + 12
bc = J["bc"]
y = table(fig, 60, y, [("b/c-tag ratio data/MC (b-tag region / c-tag region)", 700, "left"),
                       ("Loose", 330, "right"), ("Medium", 330, "right"), ("Tight", 330, "right")],
          [[ch_lab] + ["%.3f → %.3f (%+.1f %%)" % (bc[wp][ch][0], bc[wp][ch][1], 100 * (bc[wp][ch][1] / bc[wp][ch][0] - 1))
                       for wp in "LMT"] for ch, ch_lab in (("Zee", "Z→ee"), ("Zmm", "Z→μμ"))], 17) + 12
tw = J["btagRobustParT_T"]


def ext_ratios(regs):
    return [J[r][ch]["tt dilep ext1"]["yield"] / J[r][ch]["tt_full"] for r in regs for ch in ("Zee", "Zmm")]


if FULL:
    rb = ext_ratios(["incl", "btagRobustParT_L", "btagRobustParT_M", "btagRobustParT_T"])
    rc = ext_ratios(["ctagRobustParT_L", "ctagRobustParT_M", "ctagRobustParT_T"])
    note(fig, y, "Cross-check: tt̄ dilep ext1 (all files) / tt̄ dilep of the full run (same process, must be 1)",
         "No tag and b-tag regions: %.3f to %.3f (± 0.004–0.006), as expected. c-tag regions: %.3f to %.3f (± 0.006–0.012), "
         "about 1.5 %% low in both channels (2–2.5σ in Loose). Either a fluctuation or a small difference between the two "
         "productions; tt̄ is < 1 %% of the c-tag MC, so it moves the c-tag MC by < 0.02 %%. Both parts are summed in the "
         "combined run (2× tt̄ dilep statistics)." % (min(rb), max(rb), min(rc), max(rc)), INFO, size=17)
else:
    note(fig, y, "Cross-check: tt̄ dilep ext1 (20 files) / tt̄ dilep in the full run (same process)",
         "no tag %.3f ± %.3f / %.3f ± %.3f; b-tag T %.3f ± %.3f / %.3f ± %.3f: equal within the statistics, so the "
         "normalisation of the 20-file test is right." % tuple(
             v for reg in ("incl", "btagRobustParT_T") for ch in ("Zee", "Zmm")
             for v in (J[reg][ch]["tt dilep ext1"]["yield"] / J[reg][ch]["tt_full"],
                       J[reg][ch]["tt dilep ext1"]["stat"] / J[reg][ch]["tt_full"])), INFO, size=17)
deck.save(fig)

# ------------------------------------------------------------------ 3. plots
fig = page()
y = heading(fig, "Same numbers as a picture, and where they sit in m(ℓℓ)",
            "Top: share of total MC per region (log scale; hatched = tt̄ dilep, already in). Bottom: m(ℓℓ) in the "
            "Tight b-tag region; tW is flat like tt̄ (no Z peak), about 10 % of tt̄.")
y = image(fig, f"{RD}/newbkg_fraction.png", y + 2, w=1500, x=210, hmax=400) + 4
image(fig, f"{RD}/newbkg_shape_z_mass_btagRobustParT_T.png", y, w=1200, x=360, hmax=390)
deck.save(fig)

# ------------------------------------------------------------------ 4. conclusion (full statistics)
if FULL:
    fig = page()
    y = heading(fig, "What we found and what we propose",
                "All files of the new samples (event counts = DAS), added to the full Summer22 run with the JetMET "
                "forward-jet recipe. Z→ee / Z→μμ.")
    tws = [100 * J[r][ch]["tW"]["yield"] / J[r][ch]["tt_full"] for r, _ in REG for ch in ("Zee", "Zmm")]
    y = note(fig, y + 4, "tW is the only new background that matters, and it is small",
             "tW is %.0f–%.0f %% of tt̄ dilep in every region (a real second lepton and a real b jet, like tt̄). That is "
             "%.2f / %.2f %% of the MC without a tag and %.2f / %.2f %% in the Tight b-tag region." % (
                 min(tws), max(tws), pct("incl", "Zee", "tW"), pct("incl", "Zmm", "tW"),
                 pct("btagRobustParT_T", "Zee", "tW"), pct("btagRobustParT_T", "Zmm", "tW")), GOOD, size=19) + 10
    rat = [J[r][ch]["tW"]["yield"] / J[r][ch]["tt semilep"]["yield"] for r, _ in REG for ch in ("Zee", "Zmm")]
    tch = max(pct(r, ch, g) for r, _ in REG for ch in ("Zee", "Zmm") for g in ("t-channel", "s-channel"))
    y = note(fig, y, "tt̄ semileptonic: %.0f to %.0f times smaller than tW (closest in μμ); t- and s-channel: negligible"
             % (min(rat), max(rat)),
             "tt̄ semilep needs a second, non-prompt lepton: ≤ %.2f %% of MC in any region (larger in μμ: muons from b "
             "decays). t- and s-channel single top: ≤ %.3f %% (at most one prompt lepton). tt̄ fully hadronic was not run "
             "with all files: 1 raw event of 5.6M in the 20-file test." % (
                 max(pct(r, ch, "tt semilep") for r, _ in REG for ch in ("Zee", "Zmm")), tch), INFO, size=19) + 10
    dd = [100 * (J[r][ch]["MC_full"] / (J[r][ch]["MC_full"] + J[r][ch]["new_total"]["yield"]) - 1)
          for r, _ in REG for ch in ("Zee", "Zmm")]
    bcc = [100 * (bc[wp][ch][1] / bc[wp][ch][0] - 1) for wp in "LMT" for ch in ("Zee", "Zmm")]
    y = note(fig, y, "Effect on our results",
             "Adding all of them lowers data/MC by %.2f %% (no tag) to %.1f %% (Tight b-tag) and changes the b/c ratio "
             "data/MC by %.1f %% (Loose) to %.1f %% (Tight). This is well inside the b/c SF uncertainty (Loose +1.5/−2 %%, "
             "Medium +6/−5 %%, Tight +10/−6 %%). The shapes and slopes do not change (jet pT slope without tag −3.4 / −3.7 → −3.4 / −3.8 "
             "%%/100 GeV). They do NOT explain the overall −6 to −7 %% data/MC or the jet pT slope." % (
                 min(abs(v) for v in dd), max(abs(v) for v in dd), max(bcc), min(bcc)), OPEN, size=19) + 10
    note(fig, y, "Done and proposed",
         "Combined run zbzc_run3_full_v2jme_allbkg = DY + tt̄ dilep (nominal + ext1, 2× statistics) + tt̄ semilep + "
         "single top (tW, t-, s-channel) + WW/WZ/ZZ, with the JetMET recipe; full kinematics deck "
         "slides_zbzc_full_v2jme_allbkg_kinematics_Summer22.pdf. We propose it as the Summer22 nominal MC. Still missing: "
         "ZH (no cross-section yet). Not run: tt̄ fully hadronic (negligible).", GOOD, size=19)
    deck.save(fig)
    deck.close()
    print("wrote", OUT)
    raise SystemExit(0)

# ------------------------------------------------------------------ 4. conclusion
fig = page()
y = heading(fig, "What we found and what we propose",
            "All numbers from the 20-file test scaled to the full Summer22 data set; the full run itself is unchanged.")
tws = [100 * J[r][ch]["tW"]["yield"] / J[r][ch]["tt_full"] for r, _ in REG for ch in ("Zee", "Zmm")]
y = note(fig, y + 4, "tW is the only new background that matters, and it is small",
         "tW is %.0f–%.0f %% of tt̄ dilep in every region (a real second lepton and a real b jet, like tt̄). That is "
         "0.04 %% of the MC without a tag and %.2f / %.2f %% in the Tight b-tag region (Z→ee / Z→μμ)." % (
             min(tws), max(tws), pct("btagRobustParT_T", "Zee", "tW"), pct("btagRobustParT_T", "Zmm", "tW")),
         GOOD, size=19) + 10
y = note(fig, y, "tt̄ semileptonic: 1.5 to 16 times smaller than tW (closest in μμ); fully hadronic and t-/s-channel: negligible",
         "tt̄ semilep needs a second, non-prompt lepton: ≤ %.2f %% of MC in any region (larger in μμ: muons from b "
         "decays). tt̄ hadronic: 1 raw event in μμ out of 5.6M, 0 in ee. t- and s-channel single top: ≤ 0.02 %% (at "
         "most one prompt lepton)." % max(pct(r, ch, "tt semilep") for r, _ in REG for ch in ("Zee", "Zmm")),
         INFO, size=19) + 10
y = note(fig, y, "Effect on our results",
         "Adding all of them lowers data/MC by at most 0.8 %% (Tight b-tag, μμ) and changes the b/c ratio data/MC by "
         "%.1f to %.1f %% (Loose to Tight). This is well inside the b/c SF uncertainty (Loose +1.5/−2 %%, Medium +6/−5 %%, "
         "Tight +10/−6 %%). They do NOT explain the overall −6 %% data/MC, the jet pT slope or the pileup trend." % (
             100 * (bc["L"]["Zmm"][1] / bc["L"]["Zmm"][0] - 1), 100 * (bc["T"]["Zmm"][1] / bc["T"]["Zmm"][0] - 1)),
         OPEN, size=19) + 10
note(fig, y, "Proposal for the next full Summer22 run",
     "Add tW (6 GB) and tt̄ semileptonic (295 GB, or a subset: its yield is tiny) as standard backgrounds, merge tt̄ dilep "
     "ext1 into tt̄ dilep (2× statistics, 56 GB), add ZH once it has a cross-section. t- and s-channel can be added "
     "for completeness (11 GB). tt̄ fully hadronic (245 GB) is not worth the processing time.", GOOD, size=19)
deck.save(fig)
deck.close()
print("wrote", OUT)
