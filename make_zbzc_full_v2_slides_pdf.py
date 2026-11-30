"""Deck of the full Summer22 run v2 (all files), compared with the first full run.

Run zbzc_run3_full_v2 (workflow Zb_Zc_ratio_full_v2, 2026-11-29 16:22-20:01): the nominal setup of the first full run
(official recommendations, muon pT > 26 GeV, JER in jets and MET, MET XY correction, SF up/down), with
  1. new DY Z pT weights, derived from Z->mumu after all cuts in the first full run (zpt_weights_run3_zjet.json),
  2. RobustParT Medium and Tight working points in addition to Loose,
  3. SingleMuon 2022C (runs 355862-356386) added to the Z->mumu data.
Inputs: hists_zbzc_run3_full_v2/Summer22/{plots*/, syst/, compare_v1/, event_check.txt, lumi.json},
        hists_zbzc_run3_full/Summer22/zpt_weights_zjet.txt, metadata/Zb_Zc_ratio_run3_Summer22_full_v2.json.

Usage:  PYTHONPATH=$PWD python make_zbzc_full_v2_slides_pdf.py [--date "29 November 2026"]
        (+ ZBZC_PPTX=1 PYTHONPATH=$PWD:/uscms_data/d3/psrivast/pylibs_pptx for the editable .pptx)
Output: hists_zbzc_run3_full_v2/Summer22/slides_zbzc_full_v2_Summer22.pdf
"""
import argparse
import json
import os

RD = "hists_zbzc_run3_full_v2/Summer22"
os.environ["ZBZC_DECK_DIR"] = RD

import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, BODY, CHS, DARK, GOOD, INFO, OPEN, Deck, bullets, heading, image,  # noqa: E402
                                note, page, setup_slides, table, text)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="29 November 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, full=True, v2=True)
OUT = f"{RD}/slides_zbzc_full_v2_Summer22.pdf"
FOOT = "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · full statistics, run v2 · RobustParT L / M / T"
LUMI = json.load(open(f"{RD}/lumi.json"))
SY = json.load(open(f"{RD}/syst/syst.json"))
CMP = json.load(open(f"{RD}/compare_v1/compare_v1.json"))
FS = json.load(open("metadata/Zb_Zc_ratio_run3_Summer22_full_v2.json"))
EV = {}
for line in open(f"{RD}/event_check.txt").read().splitlines()[1:]:
    p = line.split()
    EV[p[0]] = (int(p[1]), int(p[2]))
WPS = "LMT"
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
REG = ["incl"] + [f"{k}tagRobustParT_{wp}" for wp in WPS for k in "bc"]
RLAB = {"incl": "no tag requirement"}
for wp in WPS:
    RLAB[f"btagRobustParT_{wp}"] = f"b-tag {WPN[wp]}"
    RLAB[f"ctagRobustParT_{wp}"] = f"c-tag {WPN[wp]}"
SRC = ["pu", "muID", "muIso", "eleID", "eleReco", "trig", "zpt", "tagB", "tagC", "tagL"]
SLAB = {"pu": "pileup", "muID": "muon ID", "muIso": "muon isolation", "eleID": "electron ID",
        "eleReco": "electron reconstruction", "trig": "trigger", "zpt": "DY Z pT weight",
        "tagB": "tag SF, b jets", "tagC": "tag SF, c jets", "tagL": "tag SF, light jets"}
# pT(j1)/pT(ll) balance, data/MC divided by the total data/MC (printed by the check of 2026-11-29 evening)
BAL = {"v1": {"Zee": (1.339, 1.158, 0.948), "Zmm": (1.336, 1.156, 0.943)},
       "v2": {"Zee": (1.264, 1.121, 0.941), "Zmm": (1.265, 1.120, 0.936)}}


def short(ds):
    return (ds.split("_TuneCP5")[0].replace("DYto2L-2Jets_MLL-50_PTLL-", "DY pT(ℓℓ) ").replace("DYto2L-2Jets_MLL-50",
                                                                                                 "DY inclusive")
            .replace("TTto2L2Nu", "tt̄ → 2ℓ2ν").replace("_Run2022", " 2022"))


def ud(x):
    """'+a / −b' in % from [up, down] relative shifts."""
    return f"{100 * x[0]:+.1f} / {100 * x[1]:+.1f}"


def c2(n, ch, reg):
    return CMP[n][ch][reg]


def sl(x):
    return f"{x[0]:+.1f} ± {x[1]:.1f}"


def rkey(wp):
    return "ratio_b_over_c" if wp == "L" else f"ratio_b_over_c_{wp}"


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

    v1 = {ch: c2("v1", ch, "incl") for ch in CHS}
    v2 = {ch: c2("v2", ch, "incl") for ch in CHS}
    bT = {ch: c2("v2", ch, "btagRobustParT_T") for ch in CHS}
    cT = {ch: c2("v2", ch, "ctagRobustParT_T") for ch in CHS}
    cM = {ch: c2("v2", ch, "ctagRobustParT_M") for ch in CHS}
    bM = {ch: c2("v2", ch, "btagRobustParT_M") for ch in CHS}
    cL = {ch: c2("v2", ch, "ctagRobustParT_L") for ch in CHS}
    bc = {ch: {wp: CMP["v2"][ch][f"bc_{wp}"] for wp in WPS} for ch in CHS}
    ntot = sum(v[0] for v in EV.values())
    nfiles = sum(len(v) for v in FS.values())

    # ------------------------------------------------------------------ cover
    fig = page(DARK)
    text(fig, 110, 200, "Z + b and Z + c in 2022 C–D, full data set, second run: new Z pT weights, tighter b/c tags "
         "and the missing μμ data", 54, "white", "bold", width=1700, ls=1.15)
    text(fig, 110, 500, "Same nominal setup as the first full run (29 November, afternoon), with three changes: DY Z pT "
         "weights derived after all cuts, RobustParT Medium and Tight working points, and the SingleMuon data of the "
         "start of 2022C.", 30, "#C9D3E3", width=1650)
    text(fig, 110, 770, f"Summer22 (2022 C–D), Z→ee {LUMI['Zee'] / 1000:.2f} fb⁻¹ and Z→μμ {LUMI['Zmm'] / 1000:.2f} fb⁻¹.",
         27, "white", "bold", width=1650)
    text(fig, 110, 880, args.date, 26, "#C9D3E3")
    deck.save(fig, foot=False)

    # ------------------------------------------------------------------ summary
    fig = page()
    y = heading(fig, "Summary") + 6
    y = note(fig, y, "The pT(ℓℓ) slope is gone, also in Z→ee, which was not used for the new weights",
             f"data/MC vs pT(ℓℓ) after all cuts: {sl(v1['Zee']['slope_zpt'])} → {sl(v2['Zee']['slope_zpt'])}% per 100 GeV "
             f"(ee), {sl(v1['Zmm']['slope_zpt'])} → {sl(v2['Zmm']['slope_zpt'])}% (μμ, used for the weights). "
             "The overall data/MC does not change (by construction).", GOOD, size=19) + 8
    y = note(fig, y, "But the leading-jet pT slope has turned negative: the Z and the jet are not balanced as in data",
             f"data/MC vs jet pT: {sl(v1['Zee']['slope_jetpt'])} → {sl(v2['Zee']['slope_jetpt'])}% per 100 GeV (ee), "
             f"{sl(v1['Zmm']['slope_jetpt'])} → {sl(v2['Zmm']['slope_jetpt'])}% (μμ). The data have more events with a jet "
             "much softer than the Z than the MC (already in the first run). One weight in pT(ℓℓ) cannot fix both.",
             OPEN, size=19) + 8
    y = note(fig, y, "Medium and Tight give real b- and c-enriched regions",
             f"b-tag Tight: DY + b is {100 * bT['Zee']['frac']['b']:.0f}% of the MC (21% at Loose). c-tag Tight: DY + c "
             f"is {100 * cT['Zee']['frac']['c']:.0f}% (9% at Loose), keeping {100 * cT['Zee']['kept']:.1f}% of the events. "
             "data/MC 0.96–1.02 in all tagged regions, inside the SF uncertainties.", GOOD, size=19) + 8
    y = note(fig, y, "b-tag / c-tag yield ratio: data/MC 1.01 / 1.00 (L), 0.97 / 0.98 (M), 0.95 / 0.96 (T) for ee / μμ",
             "Inside the SF uncertainty of the MC ratio: ±2% (L), +6/−5% (M), +10/−6% (T); at Medium and Tight the "
             "light-jet and c-jet tag SFs dominate. Statistical errors 0.3–1.1%.", INFO, size=19) + 8
    note(fig, y, "All data now included",
         f"SingleMuon 2022C adds {LUMI['datasets']['SingleMuon_Run2022C']['brilcalc_pb'] / 1000:.2f} fb⁻¹: Z→μμ "
         f"{LUMI['Zmm'] / 1000:.2f} fb⁻¹, the same as Z→ee. All {nfiles} files read, events equal to DAS for every sample.",
         GOOD, size=19)
    deck.save(fig)

    # ------------------------------------------------------------------ what was run
    SECTIONS.append(("1. What changed and how it was run", deck.n + 1))
    fig = page()
    y = heading(fig, "What changed with respect to the first full run",
                "Workflow Zb_Zc_ratio_full_v2 (BTVNanoCommissioning, branch coffea_machine). Everything not listed here is "
                "identical (setup pages).") + 4
    rows = [["DY Z pT weights",
             "first run: from Z→μμ before the MET and jet cuts, 20 files",
             "v2: from Z→μμ after all cuts, all files of the first run"],
            ["b and c tagging", "RobustParT Loose", "RobustParT Loose, Medium and Tight (6 tagged regions)"],
            ["Z→μμ data", f"Muon 2022 C + D: {7438.1 / 1000:.2f} fb⁻¹",
             f"+ SingleMuon 2022C (runs 355862–356386): {LUMI['Zmm'] / 1000:.2f} fb⁻¹"],
            ["File access", "14 files timed out on the FNAL disk and were rerouted by hand",
             "the same 14 files read through cmsxrootd.fnal.gov from the start"]]
    y = table(fig, 110, y, [("item", 330, "left"), ("first full run", 640, "left"), ("v2 (this deck)", 730, "left")], rows,
              20) + 14
    y = bullets(fig, 110, y, 1700, "Why", [
        "The first full run showed data/MC rising by about 7% per 100 GeV in pT(ℓℓ) after all cuts. The old weights were "
        "derived before the jet cut, where the pT(ℓℓ) spectrum is different; now they are derived where they are used.",
        "The Loose c-tag kept 88% of all events with only 9% DY + c: tighter working points are needed for Z + c.",
        "The first 0.55 fb⁻¹ of 2022C was recorded in the old SingleMuon dataset and was missing for Z→μμ.",
    ], size=21)
    note(fig, y + 10, "Z→ee is the independent check of the new weights",
         "The weights are derived from Z→μμ only and applied to both channels. The SF uncertainty for the weight is still "
         "'applied twice' (up) and 'not applied' (down).", INFO, size=20)
    deck.save(fig)

    fig = page()
    y = heading(fig, "All files, and a check that every event was read",
                "Events read by the workflow compared with the event count in DAS of exactly the same files.") + 2
    rows = []
    order = [d for d in FS if d.startswith("DY")] + [d for d in FS if d.startswith(("TT", "WW", "WZ", "ZZ"))] + \
            [d for d in FS if d.startswith(("Muon", "SingleMuon", "EGamma"))]
    for ds in order:
        nr, nd = EV[ds]
        rows.append([short(ds) + (" (new)" if ds.startswith("SingleMuon") else ""), f"{len(FS[ds])}", f"{nr:,}",
                     f"{nd:,}", "yes" if nr == nd else "NO"])
    rows.append(["total", f"{nfiles}", f"{ntot:,}", f"{sum(v[1] for v in EV.values()):,}", ""])
    y = table(fig, 110, y, [("sample", 620, "left"), ("files", 160, "right"), ("events read", 330, "right"),
                            ("events in DAS", 330, "right"), ("equal", 160, "right")], rows, 16,
              bold_rows=(len(rows) - 1,)) + 6
    ds = LUMI["datasets"]
    text(fig, 110, y, f"Luminosity (brilcalc, normtag_PHYSICS, golden lumisections read): EGamma C + D "
         f"{ds['EGamma_Run2022C']['brilcalc_pb'] / 1000:.2f} + {ds['EGamma_Run2022D']['brilcalc_pb'] / 1000:.2f} fb⁻¹; "
         f"SingleMuon C + Muon C + Muon D {ds['SingleMuon_Run2022C']['brilcalc_pb'] / 1000:.2f} + "
         f"{ds['Muon_Run2022C']['brilcalc_pb'] / 1000:.2f} + {ds['Muon_Run2022D']['brilcalc_pb'] / 1000:.2f} fb⁻¹.",
         18, BODY, width=1700)
    deck.save(fig)

    fig = page()
    y = heading(fig, "How the run was done: condor in small independent pieces, as before",
                "Same method as the first full run.") + 6
    y = bullets(fig, 110, y, 1700, "Method", [
        f"The {nfiles} files were split into 100 pieces of at most 30 files, each an independent job on the LPC condor "
        "pool (12 workers each, 3 pieces at a time), inside the analysis container. A failed piece is retried up to 3 "
        "times; finished pieces are never redone; no file is skipped silently.",
        "The 14 files that timed out on the FNAL disk in the first run were read through the CMS redirector "
        "(cmsxrootd.fnal.gov) from the start; SingleMuon 2022C is not on the FNAL disk and is read the same way.",
    ], size=21)
    y = bullets(fig, 110, y + 10, 1700, "What happened", [
        "100 of 100 pieces worked: 99 at the first try, 1 (EGamma 2022D) at the second after its first job stopped "
        "at start-up (21 s). The whole run took 3 h 39 min (16:22–20:01).",
        f"Merged per sample and checked against DAS (previous page): {ntot / 1e6:.0f} million events, all equal.",
    ], size=21)
    note(fig, y + 10, "Result: every event of every sample read once, no manual intervention needed",
         "The outputs are in hists_zbzc_run3_full_v2/Summer22/zbzc_run3/ (one file per sample).", GOOD, size=20)
    deck.save(fig)

    setup_slides(deck)

    # ------------------------------------------------------------------ Z pT weights
    SECTIONS.append(("2. The new Z pT weights", deck.n + 1))
    plot_page(f"{RD}/compare_v1/zpt_weights_old_new.png", "The new DY Z pT weights",
              "Per bin of reconstructed pT(ℓℓ): new weight = old weight × (data − non-DY MC) / DY MC in Z→μμ after all "
              "cuts of the first full run, divided by the same ratio over all bins (0.958), so the DY yield after all "
              "cuts does not change. Error bars: statistical.", "Z pT weights",
              ("Above 80 GeV the new weights are close to 1 (0.95–1.03); the old ones went down to 0.81",
               "Before the jet cut the MC pT(ℓℓ) spectrum was too hard; after requiring a jet it is about right above "
               "80 GeV. The old weights therefore removed too many MC events at high pT(ℓℓ) in the Z + jet selection. "
               "Below 30 GeV the shape of the weights stays.", INFO))

    plot_page(f"{RD}/compare_v1/ratio_vs_pt.png", "data/MC vs pT(ℓℓ) and vs leading-jet pT: first full run and v2",
              "All cuts, no tag requirement, statistical errors. Grey: first full run (old weights), blue: v2 (new "
              "weights). Slopes: straight-line fit 0–400 GeV (pT(ℓℓ)) and 30–300 GeV (jet pT).", "First run vs v2",
              ("pT(ℓℓ) is now flat in both channels; the jet pT now falls by about 3.5% per 100 GeV",
               f"Z→ee (not used for the weights): pT(ℓℓ) slope {sl(v1['Zee']['slope_zpt'])} → "
               f"{sl(v2['Zee']['slope_zpt'])}%/100 GeV. Jet pT: {sl(v1['Zee']['slope_jetpt'])} → "
               f"{sl(v2['Zee']['slope_jetpt'])} (ee), {sl(v1['Zmm']['slope_jetpt'])} → {sl(v2['Zmm']['slope_jetpt'])} "
               "(μμ). Making the MC Z harder at high pT(ℓℓ) also made the MC jets harder, but the data jets are softer.",
               OPEN))

    fig = page()
    y = heading(fig, "Slopes of data/MC in every region, first run and v2",
                "% per 100 GeV, ± statistical error of the fit. pT(ℓℓ): 0–400 GeV, leading-jet pT: 30–300 GeV. The first "
                "run had only the Loose working point.") + 4
    rows = []
    for ch, lab in CHS.items():
        for reg in REG:
            a, b = CMP["v1"][ch].get(reg), CMP["v2"][ch][reg]
            rows.append([f"{lab}, {RLAB[reg]}", sl(a["slope_zpt"]) if a else "—", sl(b["slope_zpt"]),
                         sl(a["slope_jetpt"]) if a else "—", sl(b["slope_jetpt"])])
    y = table(fig, 110, y, [("", 520, "left"), ("pT(ℓℓ): first run", 300, "right"), ("pT(ℓℓ): v2", 280, "right"),
                            ("jet pT: first run", 300, "right"), ("jet pT: v2", 280, "right")], rows, 17,
              shade_rows=tuple(range(len(REG)))) + 10
    note(fig, y, "pT(ℓℓ) is flat without a tag and with the Loose c-tag; every b-tag region and c-tag M/T keep a slope",
         "pT(ℓℓ) slopes left: b-tag Loose +3 to +4, Medium and Tight +2 to +8% per 100 GeV (± 0.7–2.4); the jet pT slope "
         "there is between −3 and +7. Already in the first run the b-tag Loose slope was 3–4 points above the no-tag one. "
         "The weights come from a light-jet dominated sample (87% DY + light), so a flavour dependence of the Z pT "
         "modelling or a pT dependence of the tag SFs would show up here.", OPEN, size=19)
    deck.save(fig)

    pair = ("Left: Z→ee, right: Z→μμ. Stack ordered by size, DY split by the hadron flavour of the leading jet; hatched: MC "
            "stat. Lower panel data/MC.")
    plot_page(f"{RD}/plots/pt_balance.png", "Balance between the leading jet and the Z: pT(jet) / pT(ℓℓ)", pair,
              "Why one weight cannot fix both",
              ("The data have more events with a jet much softer than the Z, and fewer balanced events",
               f"data/MC divided by the total: pT(j)/pT(ℓℓ) < 0.5: {BAL['v2']['Zee'][0]:.2f} (ee) / "
               f"{BAL['v2']['Zmm'][0]:.2f} (μμ), 0.5–0.75: {BAL['v2']['Zee'][1]:.2f} / {BAL['v2']['Zmm'][1]:.2f}, 0.9–1.1: "
               f"{BAL['v2']['Zee'][2]:.2f} / {BAL['v2']['Zmm'][2]:.2f}. The first run had the same pattern "
               f"({BAL['v1']['Zee'][0]:.2f} / {BAL['v1']['Zee'][1]:.2f} / {BAL['v1']['Zee'][2]:.2f} for ee), so it is not "
               "caused by the new weights. Candidates: the jet energy response or resolution in MC, or extra jets.", OPEN))
    plot_page(f"{RD}/plots/z_pt.png", "pT(ℓℓ) with the new weights, no tag requirement", pair, "v2",
              ("Flat within the statistics from 0 to 400 GeV",
               f"Remaining overall deficit: data/MC {v2['Zee']['r']:.3f} (ee) and {v2['Zmm']['r']:.3f} (μμ), unchanged "
               "from the first run.", GOOD))
    plot_page(f"{RD}/plots/jet_pt.png", "Leading-jet pT with the new weights, no tag requirement", pair, "v2",
              ("data/MC now falls from about 0.98 at 30 GeV to about 0.92 at 150–300 GeV",
               "This is the price of fixing pT(ℓℓ): see the pT(jet)/pT(ℓℓ) balance two pages back.", OPEN))

    # ------------------------------------------------------------------ results
    SECTIONS.append(("3. Results per region: yields, purity, data/MC", deck.n + 1))
    for ch, lab in CHS.items():
        fig = page()
        y = heading(fig, f"Yields after all cuts, {lab}",
                    "MC with all weights and SFs. data/MC: ± statistical error, then the SF uncertainty of the MC "
                    "(as a change of data/MC, MC up / MC down). Fractions are of the MC yield; kept = data in the region / "
                    "data without tag.") + 4
        rows = []
        for reg in REG:
            c = CMP["v2"][ch][reg]
            s = SY[ch][reg]["total"]["total MC"]
            rows.append([RLAB[reg], f"{c['data']:,.0f}", f"{c['mc']:,.0f}", f"{c['r']:.3f} ± {c['re']:.3f}",
                         f"−{100 * s[0]:.1f} / +{-100 * s[1]:.1f}%", f"{100 * c['kept']:.1f}%",
                         f"{100 * c['frac']['b']:.1f}%", f"{100 * c['frac']['c']:.1f}%", f"{100 * c['frac']['l']:.1f}%",
                         f"{100 * c['frac']['bkg']:.1f}%"])
        y = table(fig, 110, y, [("", 300, "left"), ("data", 160, "right"), ("MC", 160, "right"),
                                ("data/MC ± stat", 230, "right"), ("SF unc.", 200, "right"), ("kept", 120, "right"),
                                ("DY+b", 130, "right"), ("DY+c", 130, "right"), ("DY+l", 130, "right"),
                                ("tt̄+VV", 130, "right")], rows, 19) + 12
        if ch == "Zee":
            y = note(fig, y, "Every tagged region agrees with the MC within its SF uncertainty",
                     f"Largest differences: b-tag Tight {bT[ch]['r']:.3f} ± {bT[ch]['re']:.3f} (SF unc. ±4.5%) and c-tag "
                     f"Tight {cT[ch]['r']:.3f} ± {cT[ch]['re']:.3f} (SF unc. +11 / −9%). Without a tag data/MC is "
                     f"{v2[ch]['r']:.3f}, as in the first run.", GOOD, size=19) + 10
        else:
            y = note(fig, y, "Same picture as Z→ee; the overall μμ deficit (4%) is larger than its SF uncertainty (±2%)",
                     f"With SingleMuon added the μμ data/MC without a tag is {v2[ch]['r']:.3f} (first run "
                     f"{v1[ch]['r']:.3f}). Luminosity (1.4%) and the DY cross section are not yet in the uncertainties.",
                     OPEN, size=19) + 10
        note(fig, y, "Tighter working points work as expected",
             f"b-tag: DY + b grows from {100 * c2('v2', ch, 'btagRobustParT_L')['frac']['b']:.0f}% (L) to "
             f"{100 * bM[ch]['frac']['b']:.0f}% (M) and {100 * bT[ch]['frac']['b']:.0f}% (T). c-tag: DY + c from "
             f"{100 * cL[ch]['frac']['c']:.0f}% to {100 * cM[ch]['frac']['c']:.0f}% and {100 * cT[ch]['frac']['c']:.0f}%; at "
             f"c-tag Tight the rest is {100 * cT[ch]['frac']['l']:.0f}% DY + light and {100 * cT[ch]['frac']['b']:.0f}% "
             "DY + b.", GOOD, size=19)
        deck.save(fig)

    plot_page(f"{RD}/plots_btagRobustParT_T/jet_pt.png", "Leading-jet pT, b-tagged jet (RobustParT Tight)", pair,
              "Tight b-tag", (f"84% DY + b; data/MC {bT['Zee']['r']:.3f} (ee) and {bT['Zmm']['r']:.3f} (μμ)",
                              f"Slope vs jet pT {sl(bT['Zee']['slope_jetpt'])} (ee) and {sl(bT['Zmm']['slope_jetpt'])} (μμ) "
                              "% per 100 GeV, i.e. opposite to the region without a tag (−3.5). Below 50 GeV data/MC is "
                              "about 0.92.", INFO))
    plot_page(f"{RD}/plots_btagRobustParT_T/jet_RobustParTB.png", "RobustParT b score, b-tag Tight region", pair,
              "Tight b-tag", ("Most events sit in the last bin (score > 0.98), where data/MC is about 0.95",
                              "Just above the Tight cut data/MC is above 1 (up to 1.2 in ee, 1.1 in μμ), in the bins "
                              "before the last one below 1 (0.88–0.97): the data are slightly less peaked at 1 than the "
                              "MC. χ²/ndf 20/8 (ee) and 25/8 (μμ); b-jet SF uncertainty ±3–5%.", INFO))
    plot_page(f"{RD}/plots_ctagRobustParT_T/jet_pt.png", "Leading-jet pT, c-tagged jet (RobustParT Tight)", pair,
              "Tight c-tag", (f"53% DY + c; data/MC {cT['Zee']['r']:.3f} (ee) and {cT['Zmm']['r']:.3f} (μμ)",
                              "Flat up to about 150 GeV; above that the data tend to be higher (slope "
                              f"{sl(cT['Zee']['slope_jetpt'])} and {sl(cT['Zmm']['slope_jetpt'])} % per 100 GeV, "
                              "1.7–2.3 standard deviations).", INFO))
    plot_page(f"{RD}/plots_ctagRobustParT_T/jet_RobustParTCvL.png", "RobustParT CvL, c-tag Tight region", pair,
              "Tight c-tag", ("The CvL shape is described within about 5–10% per bin, but the last bin is low again",
                              "Bin-to-bin deviations of a few % (χ²/ndf 62/32 for ee, 53/32 for μμ). The last bin (CvL ≈ 1, "
                              "where DY + c peaks) has data/MC about 0.95 (ee) and 0.93 (μμ), as with the Loose c-tag in the "
                              "first run.", INFO))
    plot_page(f"{RD}/plots_ctagRobustParT_M/jet_RobustParTCvL.png", "RobustParT CvL, c-tag Medium region", pair,
              "Medium c-tag", (f"20% DY + c; data/MC {cM['Zee']['r']:.3f} (ee) and {cM['Zmm']['r']:.3f} (μμ)",
                               "Medium is in between: 27% of the events kept, three quarters still DY + light. data/MC is "
                               "about 1.03–1.05 just above the cut, 0.85–0.95 for CvL 0.3–0.7 (more so in μμ) and about "
                               "0.88 in the last bin; χ²/ndf 131/45 (ee), 175/45 (μμ).", OPEN))

    # ------------------------------------------------------------------ systematics
    SECTIONS.append(("4. Scale-factor uncertainties", deck.n + 1))
    for ch, lab in CHS.items():
        fig = page()
        y = heading(fig, f"SF uncertainties, {lab}: change of the total MC yield in % (up / down)",
                    "All cuts. Each source moved up and down by its official uncertainty, one at a time; total = sum in "
                    "quadrature. Same sources and correctionlib keys as in the first full run.") + 4
        rows = []
        cols = ["incl"] + [f"btagRobustParT_{wp}" for wp in WPS] + [f"ctagRobustParT_{wp}" for wp in WPS]
        for s in SRC:
            rows.append([SLAB[s]] + [ud(SY[ch][r]["sources"][s]["total MC"]) for r in cols])
        rows.append(["total"] + [ud(SY[ch][r]["total"]["total MC"]) for r in cols])
        y = table(fig, 110, y, [("source", 330, "left"), ("no tag", 195, "right"), ("b-tag L", 195, "right"),
                                ("b-tag M", 195, "right"), ("b-tag T", 195, "right"), ("c-tag L", 195, "right"),
                                ("c-tag M", 195, "right"), ("c-tag T", 195, "right")], rows, 18,
                  bold_rows=(len(rows) - 1,)) + 10
        sb, sc = SY[ch]["btagRobustParT_T"]["total"]["DY_b"], SY[ch]["ctagRobustParT_T"]["total"]["DY_c"]
        note(fig, y, "The Tight c-tag carries the largest uncertainty, from the c-jet and light-jet SFs",
             f"Signal of each Tight region: DY + b in b-tag Tight {ud(sb)}%, DY + c in c-tag Tight {ud(sc)}%. The c-jet "
             "SF of the c-tag (_wc) is asymmetric. Lepton SFs and the Z pT weight move all regions together.", INFO,
             size=19)
        deck.save(fig)

    pair_page([f"{RD}/syst/plots/jet_pt_Zee_btagRobustParT_T.png", f"{RD}/syst/plots/jet_pt_Zmm_btagRobustParT_T.png"],
              "Leading-jet pT in the b-tag Tight region, with the SF uncertainty band",
              "Hatched / orange: SF uncertainty (all sources in quadrature), grey: plus MC stat. Last bin includes the "
              "overflow.", "SF uncertainties", ("Above 50 GeV data are inside the SF band; the first two bins (30–50 GeV) are 6–8% low",
                                                "There the band is only about ±4%, so this low-pT deficit is not covered by "
                                                "the SFs (also seen without the band, b-tag Tight pages). The band grows to "
                                                "±20% above 300 GeV (c-jet SF of _comb).", OPEN))
    pair_page([f"{RD}/syst/plots/jet_pt_Zee_ctagRobustParT_T.png", f"{RD}/syst/plots/jet_pt_Zmm_ctagRobustParT_T.png"],
              "Leading-jet pT in the c-tag Tight region, with the SF uncertainty band",
              "Hatched / orange: SF uncertainty (all sources in quadrature), grey: plus MC stat. Last bin includes the "
              "overflow.", "SF uncertainties", ("Data inside the SF band at all pT, except single bins",
                                                "The band is about ±10% below 140 GeV and +15 / −20% above, where the c-tag "
                                                "SF uncertainties are larger.", GOOD))

    # ------------------------------------------------------------------ b/c ratio
    SECTIONS.append(("5. The b-tag / c-tag yield ratio per working point", deck.n + 1))
    fig = page()
    y = heading(fig, "The b-tag / c-tag yield ratio per working point",
                "Yield with a b-tagged leading jet divided by the yield with a c-tagged leading jet at the same working "
                "point, all cuts. The two regions can overlap, so this is a first look, not yet the Z+b / Z+c "
                "measurement.") + 4
    rows = []
    for ch, lab in CHS.items():
        for wp in WPS:
            b = bc[ch][wp]
            rows.append([f"{lab}, {WPN[wp]}", f"{b['data']:.4f} ± {b['data_e']:.4f}", f"{b['mc']:.4f}",
                         f"{b['data'] / b['mc']:.3f}", ud(SY[ch][rkey(wp)]["total"]) + "%"])
    y = table(fig, 110, y, [("", 450, "left"), ("data ± stat", 360, "right"), ("MC", 230, "right"),
                            ("data/MC", 230, "right"), ("SF unc. of MC ratio", 400, "right")], rows, 21,
              shade_rows=(0, 1, 2)) + 12
    y = bullets(fig, 110, y, 1700, "What moves the MC ratio (Z→ee, in %, up / down)", [
        f"Loose: light-jet SF {ud(SY['Zee'][rkey('L')]['tagL'])}, c-jet SF {ud(SY['Zee'][rkey('L')]['tagC'])}, "
        f"pileup {ud(SY['Zee'][rkey('L')]['pu'])}.",
        f"Medium: light-jet SF {ud(SY['Zee'][rkey('M')]['tagL'])}, b-jet SF {ud(SY['Zee'][rkey('M')]['tagB'])}.",
        f"Tight: c-jet SF {ud(SY['Zee'][rkey('T')]['tagC'])}, light-jet SF {ud(SY['Zee'][rkey('T')]['tagL'])}.",
        "Lepton, trigger and Z pT weight SFs cancel in the ratio (< 0.4%).",
    ], size=20)
    note(fig, y + 8, "data/MC drops from 1.0 (L) to about 0.95 (T), still inside the SF uncertainty",
         "At Tight the data ratio is 5.4% (ee) and 4.4% (μμ) below the MC, against an SF uncertainty of −6.4% on the "
         "low side. Same trend in both channels, so not a lepton effect; the c-jet and light-jet SFs of the Tight "
         "c-tag are the main suspects.", OPEN, size=19)
    deck.save(fig)

    # ------------------------------------------------------------------ open points
    SECTIONS.append(("Open points, conclusions, next steps", deck.n + 1))
    fig = page()
    y = heading(fig, "What is not fixed") + 6
    y = note(fig, y, "1. Leading-jet pT slope, now −3.5% per 100 GeV (was +2%)",
             "With pT(ℓℓ) right, the jets in MC are too hard compared to the Z (pT(j)/pT(ℓℓ) balance, already wrong in the "
             "first run). Reweighting in two variables would hide this; first check the jet side: jet energy scale and "
             "resolution variations (not yet run).", OPEN, size=19) + 8
    y = note(fig, y, "2. Positive pT(ℓℓ) slope left in the b-tag regions and c-tag M/T (+2 to +8% per 100 GeV)",
             "The weights come from a light-jet dominated sample. Needs the per-flavour comparison and the pT "
             "dependence of the tag SF uncertainty.", OPEN, size=19) + 8
    y = note(fig, y, "3. MET 50–100 GeV still too high in MC (JER), and overall data/MC 0.97 (ee) / 0.96 (μμ)",
             "The MET part is the known JER effect of the MET study (b/c ratio moves < 1%). The μμ deficit is larger than "
             "its SF uncertainty; luminosity and cross sections are not yet included.", OPEN, size=19) + 8
    note(fig, y, "4. b/c ratio at Tight: data/MC 0.95 / 0.96, at the edge of the SF uncertainty",
         "Not significant yet, but the same in both channels.", OPEN, size=19)
    deck.save(fig)

    fig = page()
    y = heading(fig, "Conclusions and next steps") + 6
    y = note(fig, y, "Three changes done, full data set complete",
             f"SingleMuon 2022C added ({LUMI['Zmm'] / 1000:.2f} fb⁻¹ for μμ), Medium and Tight tags, new Z pT weights; all "
             f"{nfiles} files read, events equal to DAS.", GOOD, size=20) + 10
    y = note(fig, y, "pT(ℓℓ) fixed, jet pT not: the remaining problem is the Z–jet balance",
             "The new weights make pT(ℓℓ) flat in both channels (checked in Z→ee); the jet pT slope changed sign. This points "
             "at the jets (energy response, resolution or extra jets) rather than the Z.", OPEN, size=20) + 10
    y = note(fig, y, "c- and b-enriched regions now exist",
             "c-tag Tight 53% DY + c, b-tag Tight 84% DY + b, both described by the MC within the SF uncertainties; the "
             "b/c yield ratio agrees within 1% (L), 2–3% (M) and 4–5% (T).", GOOD, size=20) + 10
    note(fig, y, "Proposed next steps (none started)",
         "(a) Jet energy scale and resolution variations (separate runs), to see if they cover the jet pT slope and the "
         "balance. (b) Decide which weights to keep as nominal (old, new, or none with an uncertainty). (c) Z pT "
         "modelling per flavour in the Tight regions. (d) The other three campaigns with the same setup.", INFO, size=20)
    deck.save(fig)
    return SECTIONS


CONTENTS = build(CountDeck(), [("(counting)", 1)])
deck = Deck(OUT, FOOT)
assert build(deck, CONTENTS) == CONTENTS
deck.close()
for sname, p0 in CONTENTS:
    print(f"{p0:4d}  {sname}")
print(OUT)
