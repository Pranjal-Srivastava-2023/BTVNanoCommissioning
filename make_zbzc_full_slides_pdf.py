"""Deck of the first full-statistics Summer22 run (all files), with the SF up/down uncertainties.

Run zbzc_run3_full (workflow Zb_Zc_ratio_full, 2026-11-29): official recommendations with muon pT > 26 GeV, DY Z pT
weights on, JER in jets and MET (= run A), MET XY correction, RobustParT Loose b-tag and c-tag regions, SF up/down
histograms (sys_*). Inputs: hists_zbzc_run3_full/Summer22/{yields*.txt, plots*/, syst/, event_check.txt, lumi.json,
compare_20files.*, rerouted_files.txt}, metadata/Zb_Zc_ratio_run3_Summer22_full.json.

Usage:  PYTHONPATH=$PWD python make_zbzc_full_slides_pdf.py [--date "29 November 2026"]
        (+ ZBZC_PPTX=1 PYTHONPATH=$PWD:/uscms_data/d3/psrivast/pylibs_pptx for the editable .pptx)
Output: hists_zbzc_run3_full/Summer22/slides_zbzc_full_Summer22.pdf
"""
import argparse
import json
import os

RD = "hists_zbzc_run3_full/Summer22"
os.environ["ZBZC_DECK_DIR"] = RD

import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, BODY, CHS, DARK, GOOD, INFO, OPEN, Deck, bullets, heading, image,  # noqa: E402
                                note, page, setup_slides, table, text)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="29 November 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, full=True)
OUT = f"{RD}/slides_zbzc_full_Summer22.pdf"
FOOT = "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · full statistics · RobustParT Loose"
LUMI = json.load(open(f"{RD}/lumi.json"))
SY = json.load(open(f"{RD}/syst/syst.json"))
CMP = json.load(open(f"{RD}/compare_20files.json"))
FS = json.load(open("metadata/Zb_Zc_ratio_run3_Summer22_full.json"))
EV = {}
for line in open(f"{RD}/event_check.txt").read().splitlines()[1:]:
    p = line.split()
    EV[p[0]] = (int(p[1]), int(p[2]))
REG = ["incl", "btagRobustParT_L", "ctagRobustParT_L"]
RLAB = {"incl": "no tag requirement", "btagRobustParT_L": "b-tag Loose", "ctagRobustParT_L": "c-tag Loose"}
SRC = ["pu", "muID", "muIso", "eleID", "eleReco", "trig", "zpt", "tagB", "tagC", "tagL"]
SLAB = {"pu": "pileup", "muID": "muon ID", "muIso": "muon isolation", "eleID": "electron ID",
        "eleReco": "electron reconstruction", "trig": "trigger", "zpt": "DY Z pT weight",
        "tagB": "tag SF, b jets", "tagC": "tag SF, c jets", "tagL": "tag SF, light jets"}


def short(ds):
    return (ds.split("_TuneCP5")[0].replace("DYto2L-2Jets_MLL-50_PTLL-", "DY pT(ℓℓ) ").replace("DYto2L-2Jets_MLL-50",
                                                                                                 "DY inclusive")
            .replace("TTto2L2Nu", "tt̄ → 2ℓ2ν").replace("_Run2022", " 2022"))


def ud(x):
    """'+a / −b' in % from [up, down] relative shifts."""
    return f"{100 * x[0]:+.1f} / {100 * x[1]:+.1f}"


def syst_tot(ch, reg, col="total MC"):
    return SY[ch][reg]["total"][col]


def r_full(ch, reg):
    return CMP["full"][ch][reg]


class CountDeck:
    def __init__(self):
        self.n = 0

    def save(self, fig, foot=True):
        import matplotlib.pyplot as plt
        from zbzc_slides_common import dropped
        self.n += 0 if dropped(fig) else 1
        plt.close(fig)


def build(deck, CONTENTS):
    SECTIONS = []

    def plot_page(path, title, expl, tag=None, finding=None):
        fig = page()
        if tag:
            text(fig, 110, 34, tag, 24, ACCENT, "bold")
        y = text(fig, 110, 70, title, 40, DARK, "bold", width=1700, ls=1.15)
        if expl:
            y = text(fig, 110, y + 6, expl, 22, BODY, width=1700)
        hmax = 1025 - y - 12
        if finding:
            hmax -= common.note_height(finding[0], finding[1], size=19) + 8
        image(fig, path, y + 12, hmax=hmax)
        if finding:
            note(fig, 1025 - common.note_height(finding[0], finding[1], size=19), finding[0], finding[1],
                 finding[2], size=19)
        deck.save(fig)

    def pair_page(paths, title, expl, tag=None, finding=None):
        """Two single-channel plots side by side."""
        fig = page()
        if tag:
            text(fig, 110, 34, tag, 24, ACCENT, "bold")
        y = text(fig, 110, 70, title, 40, DARK, "bold", width=1700, ls=1.15)
        if expl:
            y = text(fig, 110, y + 6, expl, 22, BODY, width=1700)
        hmax = 1025 - y - 12
        if finding:
            hmax -= common.note_height(finding[0], finding[1], size=19) + 8
        for i, p in enumerate(paths):
            image(fig, p, y + 12, x=110 + i * 860, w=840, hmax=hmax)
        if finding:
            note(fig, 1025 - common.note_height(finding[0], finding[1], size=19), finding[0], finding[1],
                 finding[2], size=19)
        deck.save(fig)

    zee_b, zmm_b = r_full("Zee", REG[1]), r_full("Zmm", REG[1])
    zee_c, zmm_c = r_full("Zee", REG[2]), r_full("Zmm", REG[2])
    zee_i, zmm_i = r_full("Zee", REG[0]), r_full("Zmm", REG[0])
    bc = {ch: CMP["full"][ch]["bc"] for ch in CHS}
    bcs = {ch: SY[ch]["ratio_b_over_c"]["total"] for ch in CHS}

    # ------------------------------------------------------------------ cover
    fig = page(DARK)
    text(fig, 110, 220, "Z + b and Z + c in 2022 C–D: the full data set, with scale-factor uncertainties",
         58, "white", "bold", width=1700, ls=1.15)
    text(fig, 110, 470, "First run over all files of every sample (instead of 20 files), with the nominal setup agreed "
         "on: official recommendations, muon pT > 26 GeV, DY Z pT weights, JER in jets and MET, RobustParT Loose b- and "
         "c-tagging. Every scale factor is now also varied up and down.", 30, "#C9D3E3", width=1650)
    text(fig, 110, 760, f"Summer22 (2022 C–D), Z→ee {LUMI['Zee'] / 1000:.2f} fb⁻¹ and Z→μμ {LUMI['Zmm'] / 1000:.2f} fb⁻¹.",
         27, "white", "bold", width=1650)
    text(fig, 110, 880, args.date, 26, "#C9D3E3")
    deck.save(fig, foot=False)

    # ------------------------------------------------------------------ summary
    fig = page()
    y = heading(fig, "Summary") + 6
    y = note(fig, y, "The full Summer22 data set and all simulation were processed, with nothing lost",
             "2711 files, about 861 million events. For every sample the number of events read equals the number in DAS "
             f"exactly. Data: {LUMI['Zee'] / 1000:.2f} fb⁻¹ (ee), {LUMI['Zmm'] / 1000:.2f} fb⁻¹ (μμ), "
             "about 20 and 10 times more than the 20-file test runs.", GOOD, size=20) + 10
    y = note(fig, y, "Data and simulation agree within 1–4% in every region",
             f"data/MC after all cuts: no tag {zee_i['r']:.3f} (ee) / {zmm_i['r']:.3f} (μμ), b-tag Loose "
             f"{zee_b['r']:.3f} / {zmm_b['r']:.3f}, c-tag Loose {zee_c['r']:.3f} / {zmm_c['r']:.3f}. The statistical errors "
             f"are now 0.2–0.6%; the scale-factor uncertainty of the MC is ±2–5%, so all of these are within it. "
             "The numbers agree with the 20-file run within its statistical errors.", GOOD, size=20) + 10
    y = note(fig, y, "The b-tag / c-tag yield ratio: data and MC agree within 1%",
             f"b-tag Loose / c-tag Loose yields: data {bc['Zee']['data']:.4f} vs MC {bc['Zee']['mc']:.4f} (ee), "
             f"{bc['Zmm']['data']:.4f} vs {bc['Zmm']['mc']:.4f} (μμ). The SF uncertainty of the MC ratio is "
             f"{ud(bcs['Zee'])}%, mostly from the light-jet mistag SF.", GOOD, size=20) + 10
    note(fig, y, "Open points (details at the end)",
         "(1) The RobustParT Loose c-tag keeps 88% of all events and DY + c is only 9% of it: it hardly enriches charm. "
         "(2) The MC still has too many events with MET 50–100 GeV (known JER effect). "
         "(3) data/MC still has a slope: about +2% per 100 GeV in jet pT and +7% per 100 GeV in pT(ℓℓ). "
         "(4) The first part of 2022C (0.55 fb⁻¹) is in the old SingleMuon dataset and is not yet included for μμ. "
         "(5) Jet energy scale / resolution variations are not yet included.", OPEN, size=20)
    deck.save(fig)

    # ------------------------------------------------------------------ what was run
    SECTIONS.append(("1. What was run", deck.n + 1))
    fig = page()
    y = heading(fig, "What was run: the nominal setup, now on all files",
                "Workflow Zb_Zc_ratio_full (BTVNanoCommissioning, branch coffea_machine). The choices below were agreed on "
                "after the MET and cut studies of November.") + 4
    rows = [["Corrections and scale factors", "official CMS (POG) recommendations, Summer22 versions (setup pages)"],
            ["Muon pT threshold", "pT > 26 GeV (instead of 25), matching the IsoMu24 trigger SF range"],
            ["DY Z pT weights", "on, as in run A (reweighted in reconstructed pT(ℓℓ), DY yield unchanged)"],
            ["Jet energy resolution", "on: MC jets smeared, smearing propagated into the type-1 MET (JME recipe)"],
            ["MET", "type-1 PUPPI MET with the MET XY correction, MET < 50 GeV"],
            ["b and c tagging", "RobustParT, Loose working point, leading jet, BTV SFs per flavour"],
            ["Uncertainties", "statistical + up/down of every SF (10 sources), one at a time"],
            ["Statistics", "all files of every sample and data set (20 files per sample before)"]]
    y = table(fig, 110, y, [("item", 560, "left"), ("choice in this run", 1140, "left")], rows, 21) + 14
    note(fig, y, "Same setup as run A of the MET study, so the results can be compared directly",
         "The only differences to run A (16 November) are the number of files, the tagger choice (only RobustParT Loose "
         "is filled, to keep the output small) and the new SF variation histograms.", INFO, size=20)
    deck.save(fig)

    fig = page()
    y = heading(fig, "All files, and a check that every event was read",
                "Events read by the workflow compared with the event count in DAS of exactly the same files.") + 2
    rows = []
    order = [d for d in FS if d.startswith("DY")] + [d for d in FS if d.startswith(("TT", "WW", "WZ", "ZZ"))] + \
            [d for d in FS if d.startswith(("Muon", "EGamma"))]
    for ds in order:
        nr, nd = EV[ds]
        rows.append([short(ds), f"{len(FS[ds])}", f"{nr:,}", f"{nd:,}", "yes" if nr == nd else "NO"])
    tf = sum(len(v) for v in FS.values())
    te = sum(v[0] for v in EV.values())
    rows.append(["total", f"{tf}", f"{te:,}", f"{sum(v[1] for v in EV.values()):,}", ""])
    y = table(fig, 110, y, [("sample", 620, "left"), ("files", 160, "right"), ("events read", 330, "right"),
                            ("events in DAS", 330, "right"), ("equal", 160, "right")], rows, 17,
              bold_rows=(len(rows) - 1,)) + 8
    text(fig, 110, y, f"Luminosity (brilcalc, normtag_PHYSICS, golden lumisections read): EGamma C+D "
         f"{LUMI['datasets']['EGamma_Run2022C']['brilcalc_pb'] / 1000:.2f} + "
         f"{LUMI['datasets']['EGamma_Run2022D']['brilcalc_pb'] / 1000:.2f} fb⁻¹, Muon C+D "
         f"{LUMI['datasets']['Muon_Run2022C']['brilcalc_pb'] / 1000:.2f} + "
         f"{LUMI['datasets']['Muon_Run2022D']['brilcalc_pb'] / 1000:.2f} fb⁻¹.", 18, BODY, width=1700)
    deck.save(fig)

    fig = page()
    y = heading(fig, "How the run was done: condor in small independent pieces",
                "So that one bad file or one stuck job cannot spoil the whole run.") + 6
    y = bullets(fig, 110, y, 1700, "Method", [
        "The 2711 files were split into 98 pieces of at most 30 files. Each piece is an independent job on the LPC condor "
        "pool (12 workers each, 3 pieces at a time), inside the analysis container.",
        "A piece that fails is tried again up to 3 times; if it still fails it is listed, and all other pieces are kept. "
        "Pieces that finished are never redone.",
        "No file is ever skipped silently: if one file cannot be read, its whole piece fails. At the end the pieces of each "
        "sample are added up and the events read are compared with DAS (previous page).",
        "Tested before the run: the condor output of the ZZ sample is identical, histogram by histogram, to a local run.",
    ], size=21)
    y = bullets(fig, 110, y + 10, 1700, "What happened", [
        "86 of 98 pieces worked (85 at the first try, 1 at the second after a dask start-up failure), about 3–15 minutes "
        "each; the whole run took 3 h 47 min (11:57–15:44).",
        "12 pieces failed 3 times. Each time it was one particular file that could not be read from the FNAL disk "
        "(time-outs); 14 such files in total (DY inclusive, DY pT(ℓℓ) 200–400, EGamma 2022C).",
        "The same files read without problems through the CMS redirector (cmsxrootd.fnal.gov), which takes another copy "
        "of the same file. These files were switched to the redirector and the 12 pieces were rerun: all OK.",
    ], size=21)
    note(fig, y + 10, "Result: 98 of 98 pieces done, every event of every sample read once",
         "The list of the switched files is in rerouted_files.txt next to the outputs. The events are identical (same "
         "file, other copy), which the DAS check confirms.", GOOD, size=20)
    deck.save(fig)

    setup_slides(deck)

    fig = page()
    y = heading(fig, "The scale-factor uncertainties that are now included",
                "Each source is moved up and down by its official uncertainty, one at a time, with everything else at the "
                "nominal value; the event is filled again with the changed weight (MC only).") + 4
    rows = [["pileup", "LUM puWeights.json.gz, Collisions2022_355100_357900_eraBCD_GoldenJson: up / down"],
            ["muon ID, muon isolation", "MUO: NUM_TightID_DEN_TrackerMuons, NUM_TightPFIso_DEN_TightID: systup / systdown, "
                                        "both muons together"],
            ["electron ID, electron reco", "EGM electron.json: Tight ID; Reco (RecoBelow20 / 20to75 / Above75): sfup / sfdown,"
                                           " both electrons together"],
            ["trigger (ee)", "EGM HLT_SF_Ele30_TightID: data efficiency up / down in the two-electron formula"],
            ["trigger (μμ)", "MUO NUM_IsoMu24_DEN_CutBasedIdTight_and_PFIsoTight: systup / systdown of the leading muon SF, "
                             "as a relative change"],
            ["DY Z pT weight (not a POG SF)", "up = weight applied twice, down = no weight: the full size of the correction"],
            ["tag SF, b / c / light (b-tag)", "BTV btagging.json.gz robustParticleTransformer_comb (b and c jets), _light: "
                                              "up / down"],
            ["tag SF, b / c / light (c-tag)", "BTV ctagging.json.gz robustParticleTransformer_tnp (b), _wc (c: up_stat and "
                                              "up_syst in quadrature), _light"]]
    y = table(fig, 110, y, [("source", 470, "left"), ("what is varied (correctionlib file / key)", 1230, "left")], rows,
              18) + 8
    text(fig, 110, y, "Tag SFs: only the jets of one hadron flavour are moved at a time (three separate sources). "
         "Lepton SFs: both leptons are moved together.", 19, BODY, width=1700)
    y += 40
    note(fig, y, "Not yet included",
         "Jet energy scale and resolution (these change the jets and the MET, not only the weight, so they need separate "
         "runs), luminosity (1.4%), cross sections and the DY generator modelling. Up/down of each source are "
         "added in quadrature for the total.", OPEN, size=20)
    deck.save(fig)

    # ------------------------------------------------------------------ results
    SECTIONS.append(("2. Results: yields and data/MC", deck.n + 1))
    fig = page()
    y = heading(fig, "Results at a glance: yields after all cuts",
                "MC with all weights and SFs. data/MC: ± statistical error, then the SF uncertainty of the MC (up / down). "
                "Fractions are of the MC yield.") + 4
    rows = []
    for ch, lab in CHS.items():
        for reg in REG:
            c = CMP["full"][ch][reg]
            s = syst_tot(ch, reg)
            rows.append([f"{lab}, {RLAB[reg]}", f"{c['data']:,.0f}", f"{c['mc']:,.0f}",
                         f"{c['r']:.3f} ± {c['re']:.3f}", f"−{100 * s[0]:.1f} / +{-100 * s[1]:.1f}%",
                         f"{100 * c['frac']['b']:.1f}%", f"{100 * c['frac']['c']:.1f}%", f"{100 * c['frac']['l']:.1f}%",
                         f"{100 * c['frac']['bkg']:.1f}%"])
    y = table(fig, 110, y, [("", 430, "left"), ("data", 170, "right"), ("MC", 170, "right"),
                            ("data/MC ± stat", 250, "right"), ("SF unc. of data/MC", 240, "right"), ("DY+b", 110, "right"),
                            ("DY+c", 110, "right"), ("DY+l", 110, "right"), ("tt̄+VV", 110, "right")], rows, 18) + 12
    y = note(fig, y, "data/MC is 0.96–1.00 everywhere, within the SF uncertainty of 2–5%",
             "Statistical errors are now 0.2–0.6%, so the remaining differences are systematic: the electron SFs "
             "(±2–3% per pair), the Z pT weights (±2%) and, in the tagged regions, the tag SFs. The 2–4% deficit without "
             "a tag requirement was also there in the 20-file runs.", GOOD, size=19) + 10
    note(fig, y, "The c-tag Loose region is almost the whole sample",
         f"It keeps {100 * zee_c['data'] / zee_i['data']:.0f}% of all selected events, and DY + c rises only from "
         f"{100 * zee_i['frac']['c']:.1f}% to {100 * zee_c['frac']['c']:.1f}%. For a Z + c measurement a tighter c-tag "
         "(Medium or Tight) or a fit of the CvL / CvB shapes will be needed.", OPEN, size=19)
    deck.save(fig)

    plot_page(f"{RD}/compare_20files.png", "Full run compared with the 20-file run A (same setup)",
              "data/MC after all cuts per region, statistical errors only. Filled: full run; open: 20 files.",
              "Check", ("Consistent: every difference is within the statistical error of the 20-file run",
                        "The largest change is the μμ b-tag region (1.000 ± 0.024 → 0.979 ± 0.005), 0.9 standard "
                        "deviations. The MC flavour fractions also agree within the statistics of the small run.", GOOD))

    pair = ("Left: Z→ee, right: Z→μμ. Stack ordered by size, DY split by the hadron flavour of the leading jet; hatched: MC "
            "stat. Lower panel data/MC.")
    plot_page(f"{RD}/plots/jet_pt.png", "Leading-jet pT, no tag requirement", pair, "All files",
              ("Good agreement up to 300 GeV, with a small slope",
               "data/MC rises by +2.4 ± 0.5% (ee) and +1.9 ± 0.4% (μμ) per 100 GeV between 30 and 300 GeV (statistical "
               "errors). This is inside the Z pT weight uncertainty (next pages) but should be watched.",
               INFO))
    plot_page(f"{RD}/plots_btagRobustParT_L/jet_pt.png", "Leading-jet pT, b-tagged jet (RobustParT Loose)", pair,
              "All files", ("b-tag region: data/MC 0.998 (ee) and 0.979 (μμ), flat in pT within the statistics",
                            "In this region DY + b, DY + c and DY + light are 21%, 22% and 55% of the MC: the Loose "
                            "b-tag keeps many c and light jets.", GOOD))
    plot_page(f"{RD}/plots_btagRobustParT_L/jet_RobustParTB.png", "RobustParT b score of the leading jet, b-tag region",
              pair, "All files", ("The b score is well described, including the peak at 1",
                                  "Local deviations of up to 5–10% in single bins (χ²/ndf 53/46 for ee, 104/46 for μμ), "
                                  "within the SF uncertainty shown on the next pages.", GOOD))
    plot_page(f"{RD}/plots_ctagRobustParT_L/jet_pt.png", "Leading-jet pT, c-tagged jet (RobustParT Loose)", pair,
              "All files", ("c-tag region: data/MC 0.987 (ee) and 0.974 (μμ)",
                            "Dominated by DY + light (89%); the shape is the same as without the tag.", INFO))
    plot_page(f"{RD}/plots_ctagRobustParT_L/jet_RobustParTCvL.png", "RobustParT CvL of the leading jet, c-tag region",
              pair, "All files", ("MC above data in the first bins and in the last bin (CvL ≈ 1)",
                                  "data/MC is about 0.85–0.9 in the two bins just above the Loose cut and in the last bin, "
                                  "where DY + c peaks; in between it is within about 5% (ee) and 5–8% low (μμ, 0.4–0.75). "
                                  "To be compared with the c-jet and light-jet SF uncertainties (±3–4%).", OPEN))
    plot_page(f"{RD}/plots/z_pt.png", "pT(ℓℓ), no tag requirement", pair, "All files",
              ("The Z pT weights were derived on the 20-file μμ sample before the MET and jet cuts",
               "After all cuts data/MC still rises by +7.6 ± 0.4% (ee) and +6.6 ± 0.4% (μμ) per 100 GeV (fit 0–400 GeV): "
               "from ~0.95 at low pT(ℓℓ) to ~1.05–1.1 at 150–300 GeV. With the full statistics the weights could be "
               "re-derived after the jet cut.", OPEN))
    plot_page(f"{RD}/plots/met_pt_nm1.png", "MET with all cuts except the MET cut", pair, "All files",
              ("Known: too many MC events with MET 50–100 GeV (data/MC ~0.65)",
               "This is the JER effect of the MET study (soft forward jets). It changes the MET < 50 GeV acceptance by "
               "about 5% between data and MC but, as shown on 23 November, the b/c ratio by less than 1%.", OPEN))

    # ------------------------------------------------------------------ systematics
    SECTIONS.append(("3. Scale-factor uncertainties", deck.n + 1))
    for ch, lab in CHS.items():
        fig = page()
        y = heading(fig, f"SF uncertainties, {lab}: change of the MC yield in % (up / down)",
                    "All cuts. Total = each source added in quadrature. The b/c columns: DY + b in the b-tag region and DY + c "
                    "in the c-tag region, the signal of each region.") + 4
        rows = []
        for s in SRC:
            sr = lambda reg, col="total MC": SY[ch][reg]["sources"][s][col]  # noqa: E731
            rows.append([SLAB[s], ud(sr("incl")), ud(sr(REG[1])), ud(sr(REG[1], "DY_b")), ud(sr(REG[2])),
                         ud(sr(REG[2], "DY_c")), ud(SY[ch]["ratio_b_over_c"][s])])
        rows.append(["total", ud(syst_tot(ch, "incl")), ud(syst_tot(ch, REG[1])), ud(syst_tot(ch, REG[1], "DY_b")),
                     ud(syst_tot(ch, REG[2])), ud(syst_tot(ch, REG[2], "DY_c")), ud(SY[ch]["ratio_b_over_c"]["total"])])
        y = table(fig, 110, y, [("source", 370, "left"), ("no tag: MC", 210, "right"), ("b-tag: MC", 210, "right"),
                                ("b-tag: DY+b", 225, "right"), ("c-tag: MC", 210, "right"), ("c-tag: DY+c", 225, "right"),
                                ("b-tag / c-tag", 250, "right")], rows, 18, bold_rows=(len(rows) - 1,)) + 10
        if ch == "Zee":
            note(fig, y, "Largest: electron SFs and the Z pT weight; for the tagged regions, the tag SFs",
                 "Electron reconstruction (±2.6%) and ID (±2%) move every region together, so they cancel in the b/c ratio. "
                 "The b-tag SF for b jets moves DY + b in the b-tag region by only ±1.6%; the c-jet SF moves DY + c in "
                 "the c-tag region by +2.5 / −3.1%. The light-jet mistag SF is the largest source for the ratio.", INFO,
                 size=19)
        else:
            note(fig, y, "Muon SFs are small (< 0.3%); otherwise the same pattern as for electrons",
                 "The total of the MC yield is ±2% without a tag and ±3–4% with a tag. In the c-tag region the b-jet SF "
                 "moves DY + b by ±27%, but DY + b is only 1.4% of that region, so the total moves by 0.4%.", INFO, size=19)
        deck.save(fig)

    pair_page([f"{RD}/syst/plots/jet_pt_Zee_btagRobustParT_L.png", f"{RD}/syst/plots/jet_pt_Zmm_btagRobustParT_L.png"],
              "Leading-jet pT in the b-tag region, with the SF uncertainty band",
              "Hatched / orange: SF uncertainty (all sources in quadrature), grey: plus MC stat. Last bin includes the "
              "overflow.", "SF uncertainties",
              ("Data are inside the SF band at all pT", "The band grows from ±4% at 30 GeV to ±10–20% above 300 GeV, "
                                                        "mainly from the Z pT weight and the c-jet SF.", GOOD))
    pair_page([f"{RD}/syst/plots/jet_pt_Zee_ctagRobustParT_L.png", f"{RD}/syst/plots/jet_pt_Zmm_ctagRobustParT_L.png"],
              "Leading-jet pT in the c-tag region, with the SF uncertainty band",
              "Hatched / orange: SF uncertainty (all sources in quadrature), grey: plus MC stat. Last bin includes the "
              "overflow.", "SF uncertainties",
              ("Data are inside the SF band at all pT", "Same picture as for the b-tag region.", GOOD))
    pair_page([f"{RD}/syst/plots/shifts_jet_pt_Zee_btagRobustParT_L.png",
               f"{RD}/syst/plots/shifts_jet_pt_Zee_ctagRobustParT_L.png"],
              "Which source moves the MC where: shift per source vs leading-jet pT (Z→ee)",
              "Left: b-tag region, right: c-tag region. Solid: up, dashed: down, in % of the total MC.", "SF uncertainties",
              ("The Z pT weight dominates at high pT; the c-jet tag SF jumps at 300 GeV",
               "In the BTV b-tag SF (_comb) the uncertainty for c jets grows from about 5% to about 38% above 300 GeV "
               "(checked in btagging.json.gz), hence the step in the b-tag region. Below 100 GeV, where most events are, the "
               "electron SFs are the largest.", INFO))

    SECTIONS.append(("4. The b-tag / c-tag yield ratio", deck.n + 1))
    fig = page()
    y = heading(fig, "The b-tag / c-tag yield ratio in data and MC",
                "Yield with a b-tagged leading jet divided by the yield with a c-tagged leading jet (RobustParT Loose, all "
                "cuts). The two regions overlap (a jet can pass both), so this is a first look, not yet the Z+b/Z+c "
                "measurement.") + 4
    rows = []
    for ch, lab in CHS.items():
        for name in ("full", "20 files (run A)"):
            b = CMP[name][ch]["bc"]
            rows.append([f"{lab}, {name}", f"{b['data']:.4f} ± {b['data_e']:.4f}", f"{b['mc']:.4f}",
                         f"{b['data'] / b['mc']:.3f}", ud(SY[ch]["ratio_b_over_c"]["total"]) + "%" if name == "full" else "—"])
    y = table(fig, 110, y, [("", 520, "left"), ("data", 330, "right"), ("MC", 230, "right"), ("data/MC", 230, "right"),
                            ("SF unc. of MC ratio", 390, "right")], rows, 21, shade_rows=(0, 2)) + 12
    y = bullets(fig, 110, y, 1700, "What moves the MC ratio (in %, up / down)", [
        f"light-jet mistag SF {ud(SY['Zee']['ratio_b_over_c']['tagL'])} (ee), c-jet SF "
        f"{ud(SY['Zee']['ratio_b_over_c']['tagC'])}, pileup {ud(SY['Zee']['ratio_b_over_c']['pu'])}; the b-jet SF "
        "below 0.1% (it moves both regions almost equally).",
        "Lepton, trigger and Z pT weight SFs cancel in the ratio (< 0.1%).",
    ], size=21)
    note(fig, y + 10, "Data and MC agree within 1.1% (ee) and 0.5% (μμ), inside the SF uncertainty of about ±2%",
         "The statistical error of the data ratio is 0.4% (counted as if the regions were independent). The error is now "
         "dominated by the tag SFs, the light-jet mistag SF first.", GOOD, size=20)
    deck.save(fig)

    # ------------------------------------------------------------------ open points
    SECTIONS.append(("Open points, conclusions, next steps", deck.n + 1))
    fig = page()
    y = heading(fig, "Open points") + 6
    y = note(fig, y, "1. The RobustParT Loose c-tag hardly selects charm",
             f"88% of the events pass it; DY + c is {100 * zee_c['frac']['c']:.1f}% of the c-tag region against "
             f"{100 * zee_i['frac']['c']:.1f}% without a tag. The b-tag Loose region is 21% DY + b and 22% DY + c. "
             "For the Z + b / Z + c ratio we need tighter working points or a template fit; Medium and Tight can be added "
             "back to the same workflow.", OPEN, size=19) + 8
    y = note(fig, y, "2. MET 50–100 GeV still too high in MC (JER); data/MC slopes in jet pT (+2%) and pT(ℓℓ) (+7% per 100 GeV)",
             "Both were seen before; with the full statistics they are now significant. They change the b/c ratio by less "
             "than 1% (MET study of 23 November) — to be repeated with the full statistics.", OPEN, size=19) + 8
    y = note(fig, y, "3. Missing Z→μμ data: the start of 2022C",
             "The Muon dataset of 2022C starts at run 356426. The earlier runs 355862–356386 (about 0.55 fb⁻¹, ~7% of the "
             "μμ data) were recorded in the old SingleMuon dataset, which is not in our file list. The MC is normalised to the "
             "luminosity actually read, so nothing is biased, but 7% of the μμ statistics are missing. Easy to add.", OPEN,
             size=19) + 8
    note(fig, y, "4. Not yet included in the uncertainties",
         "Jet energy scale and resolution (need separate runs with shifted jets and MET), luminosity, cross sections, DY "
         "modelling. The Z pT weights were derived from 20 files of μμ data and could now be re-derived.", OPEN, size=19)
    deck.save(fig)

    fig = page()
    y = heading(fig, "Conclusions and next steps") + 6
    y = note(fig, y, "The full Summer22 run works and is complete",
             "All 2711 files read, events equal to DAS for every sample, 7.99 / 7.44 fb⁻¹. The chunked condor setup survived "
             "unreadable files without losing anything.", GOOD, size=20) + 10
    y = note(fig, y, "Data and MC agree within the SF uncertainties",
             "data/MC 0.96–1.00 with ±2–5% SF uncertainty in every region; the b-tag / c-tag yield ratio agrees within "
             "1%, with an SF uncertainty of about ±2% dominated by the light-jet mistag SF.", GOOD, size=20) + 10
    note(fig, y, "Proposed next steps (none started)",
         "(a) Add SingleMuon 2022C. (b) Add the Medium and Tight working points (or a CvL/CvB template fit) to get "
         "c-enriched regions. (c) Jet energy scale / resolution variations. (d) Re-derive the Z pT weights with the full "
         "statistics. (e) Then the other three campaigns (Summer22EE, Summer23, Summer23BPix) with the same setup.", INFO,
         size=20)
    deck.save(fig)
    return SECTIONS


CONTENTS = build(CountDeck(), [("(counting)", 1)])
deck = Deck(OUT, FOOT)
assert build(deck, CONTENTS) == CONTENTS
deck.close()
for sname, p0 in CONTENTS:
    print(f"{p0:4d}  {sname}")
print(OUT)
