"""Kinematics deck of the full Summer22 run v2: every data/MC distribution, for all 7 regions.

Run zbzc_run3_full_v2 (workflow Zb_Zc_ratio_full_v2, 2026-11-29): nominal setup of the full run + DY Z pT weights
derived after all cuts + RobustParT L/M/T + SingleMuon 2022C. Same plot style and page order as the earlier
kinematic decks (make_zbzc_btagL_slides_pdf.py): one section per region (no tag, b-tag L/M/T, c-tag L/M/T), each with
all kinematic plots (stack DY+b / DY+c / DY+light, tt, VV; left Z->ee, right Z->mumu), the RobustParT scores, the
lepton eta-phi map and the plots with the SF uncertainty band. The results discussion is in the main v2 deck
(slides_zbzc_full_v2_Summer22.pdf).

Inputs: hists_zbzc_run3_full_v2/Summer22/{plots*/, syst/plots/, compare_v1/compare_v1.json, syst/syst.json, lumi.json}
Usage:  PYTHONPATH=$PWD python make_zbzc_full_v2_kin_slides_pdf.py [--date "30 November 2026"]
Output: hists_zbzc_run3_full_v2/Summer22/slides_zbzc_full_v2_kinematics_Summer22.pdf
"""
import argparse
import json
import os

# ZBZC_KIN_JME=1 (2026-12-06): the same deck for the full run with the JetMET forward-jet recipe (zbzc_run3_full_v2jme)
# ZBZC_KIN_ALLBKG=1 (2026-12-10): JME-recipe run + all extra backgrounds (single top, tt semilep, tt dilep ext1;
# zbzc_run3_full_v2jme_allbkg); numbers before/after the new backgrounds from allbkg_vs_v2jme/
# ZBZC_KIN_WSF=1 (2026-12-15): run zbzc_run3_full_wsf (JME recipe + BTV method 1a): sections = no tag + the all-jet
# regions ">= 1 selected jet tagged, MC x w_SF"; numbers from wsf_vs_lead/compare.json (compare_zbzc_wsf.py)
WSF = os.environ.get("ZBZC_KIN_WSF") == "1"
ALLBKG = os.environ.get("ZBZC_KIN_ALLBKG") == "1"
JME = os.environ.get("ZBZC_KIN_JME") == "1" or ALLBKG or WSF
RD = ("hists_zbzc_run3_full_wsf/Summer22" if WSF else "hists_zbzc_run3_full_v2jme_allbkg/Summer22" if ALLBKG
      else "hists_zbzc_run3_full_v2jme/Summer22" if JME else "hists_zbzc_run3_full_v2/Summer22")
NBDIR = f"{RD}/allbkg_vs_v2jme" if ALLBKG else f"{RD}/jmefwd_vs_v2"
os.environ["ZBZC_DECK_DIR"] = RD

import zbzc_slides_common as common  # noqa: E402
from zbzc_slides_common import (ACCENT, BODY, CHS, DARK, GOOD, INFO, OPEN, Deck, bullets, heading, image,  # noqa: E402
                                note, page, setup_slides, table, text, working_points)

parser = argparse.ArgumentParser()
parser.add_argument("--date", default="30 November 2026")
args = parser.parse_args()
common.SETUP = dict(mu_pt=26, mu_eta=2.4, zpt=True, tau=False, met_xy=True, full=True, v2=True,
                    **({"jer": "jmefwd_nominal"} if JME else {}), **({"allbkg": True} if ALLBKG else {}), **({"wsf": True} if WSF else {}))
OUT = (f"{RD}/slides_zbzc_full_wsf_kinematics_Summer22.pdf" if WSF else
       f"{RD}/slides_zbzc_full_v2{'jme_allbkg' if ALLBKG else 'jme' if JME else ''}_kinematics_Summer22.pdf")
LUMI = json.load(open(f"{RD}/lumi.json"))
if WSF:
    CMP_ALL = None
    CMP = json.load(open(f"{RD}/wsf_vs_lead/compare.json"))
else:
    CMP_ALL = json.load(open(f"{RD}/compare_v1/compare_v1.json"))
    CMP = CMP_ALL["v2"]
SY = json.load(open(f"{RD}/syst/syst.json"))
WPV = working_points()
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}
REGS = ["incl"] + [f"btag{'All' if WSF else ''}RobustParT_{wp}" for wp in "LMT"] + [
    f"ctag{'All' if WSF else ''}RobustParT_{wp}" for wp in "LMT"]


def isall(reg):
    return reg[4:].startswith("All")


def rname(reg):
    if reg == "incl":
        return "no tag requirement"
    k, wp = reg[0], reg[-1]
    return f"≥ 1 {k}-tagged jet, {WPN[wp]} (w_SF)" if isall(reg) else f"{k}-tag {WPN[wp]}"


def rcut(reg):
    if reg == "incl":
        return "No requirement on the leading jet's tag."
    wp = reg[-1]
    b, cvl, cvb = WPV[("RobustParT", wp)]
    if isall(reg):
        cut = (f"RobustParT B > {b:.4g}" if reg[0] == "b" else f"RobustParT CvL > {cvl:.4g} and CvB > {cvb:.4g}")
        return (f"At least one selected jet (any, not only the leading one) with {cut} (BTV {WPN[wp]} "
                f"{reg[0]}-tag working point). MC weighted with the BTV method 1a weight w_SF over all selected jets "
                "(SF of the tagged jets, (1 − SF·ε)/(1 − ε) of the untagged ones; ε from our MC efficiency maps). The plots "
                "show the LEADING jet, which need not be the tagged one.")
    if reg[0] == "b":
        return f"Leading jet RobustParT B > {b:.4g} (BTV {WPN[wp]} working point); MC weighted with the BTV b-tag SF."
    return (f"Leading jet RobustParT CvL > {cvl:.4g} and CvB > {cvb:.4g} (BTV {WPN[wp]} c-tag working point); MC weighted "
            "with the BTV c-tag SF.")


def plotdir(reg):
    return f"{RD}/plots" if reg == "incl" else f"{RD}/plots_{reg}"


def pct(x):
    return f"{100 * x:.1f}%"


TWOJ = "Only events with at least two jets."
Z = lambda a, b: f"Zoom: {a}–{b}, linear scale, data/MC from 0.8 to 1.2."  # noqa: E731
# (file, title, explanation); {lead} is replaced per region
VARS = [
    ("z_mass", "Mass of the lepton pair, m(ℓℓ)", "The Z peak, linear scale. Selection: 71–111 GeV. Tests the lepton energy "
     "scale and resolution."),
    ("z_pt", "Transverse momentum of the lepton pair, pT(ℓℓ) = Z pT", "Log scale up to 1 TeV. The DY MC is reweighted in this "
     "variable with the NEW Z pT weights (derived from Z→μμ after all cuts in the first full run). Stats box: slope of "
     "data/MC, 0–400 GeV."),
    ("z_pt_zoom", "Z pT, zoom on 0–200 GeV", Z(0, 200)),
    ("z_eta", "Pseudorapidity of the lepton pair, η(ℓℓ)", ""),
    ("lep0_pt", "Leading-lepton pT", "The selection requires pT > 35 GeV for the leading lepton (on the trigger plateau)."),
    ("lep0_pt_zoom", "Leading-lepton pT, zoom on 30–200 GeV", Z(30, 200)),
    ("lep0_eta", "Leading-lepton η", "|η| < 2.4. For electrons the barrel–endcap gap (1.44 < |η| < 1.57) is removed, so "
     "that bin is low."),
    ("lep0_phi", "Leading-lepton φ", "Expected to be flat; dips would point to detector problems."),
    ("lep1_pt", "Second-lepton pT", "The selection requires pT > 25 GeV for electrons and > 26 GeV for muons."),
    ("lep1_pt_zoom", "Second-lepton pT, zoom on 20–150 GeV", Z(20, 150)),
    ("lep1_eta", "Second-lepton η", ""),
    ("lep1_phi", "Second-lepton φ", ""),
    ("dR_ll", "Angular distance between the two leptons, ΔR(ℓℓ)", "ΔR = √(Δη² + Δφ²). Small ΔR = boosted Z."),
    ("dphi_ll", "Azimuthal angle between the two leptons, Δφ(ℓℓ)", "Close to π (back to back) when the Z has low pT."),
    ("n_jet", "Number of selected jets", "AK4 jets with pT > 30 GeV, |η| < 2.5, away from the leptons, after all cuts "
     "except the jet requirement (MET < 50 GeV applied). {njet}"),
    ("jet_pt", "Leading-jet pT{tagged}", "pT > 30 GeV. Stats box: slope of data/MC, 30–300 GeV."),
    ("jet_pt_zoom", "Leading-jet pT, zoom on 30–200 GeV", Z(30, 200)),
    ("jet_eta", "Leading-jet η", "|η| < 2.5 (tracker coverage, needed for b- and c-tagging)."),
    ("jet_phi", "Leading-jet φ", "Expected to be flat."),
    ("jet1_pt", "Second-jet pT", TWOJ + " The second jet is not tagged."),
    ("jet1_pt_zoom", "Second-jet pT, zoom on 30–150 GeV", Z(30, 150) + " " + TWOJ),
    ("jet1_eta", "Second-jet η", TWOJ),
    ("dR_jj", "Angular distance between the two leading jets, ΔR(jj)", TWOJ),
    ("dphi_jj", "Azimuthal angle between the two leading jets, Δφ(jj)", TWOJ),
    ("m_jj", "Mass of the two leading jets, m(jj)", TWOJ),
    ("m_jj_zoom", "m(jj), zoom on 0–400 GeV", Z(0, 400) + " " + TWOJ),
    ("dphi_zj", "Azimuthal angle between the Z and the leading jet, Δφ(Z, j)", "Close to π when the jet recoils against the Z."),
    ("dR_zj", "Angular distance between the Z and the leading jet, ΔR(Z, j)", ""),
    ("dR_lj_min", "Smallest ΔR between a lepton and the leading jet", "Must be > 0.4 by selection (jets overlapping a lepton "
     "are removed)."),
    ("pt_balance", "pT balance: leading-jet pT / Z pT", "Close to 1 when the jet alone balances the Z. Sensitive to the jet "
     "energy scale and resolution and to extra jets."),
    ("pt_balance_zoom", "pT balance, zoom on 0–2", Z(0, 2)),
    ("met_pt", "Missing transverse momentum (type-1 PUPPI MET, XY corrected), after the MET cut", "The selection requires "
     "MET < 50 GeV, so the plot stops there."),
    ("met_pt_nm1", "MET without the MET cut, up to 200 GeV", "All other cuts applied, so the region removed by MET < 50 GeV is "
     "visible. tt̄ dominates at high MET." + (" With the JetMET forward-jet recipe; run v2 had MC above data at 50–100 GeV "
     "(data/MC about 0.69)." if JME else " MC is above data at 50–100 GeV: the known JER effect of the MET study.")),
    ("met_pt_nm1_zoom", "MET without the MET cut, zoom on 0–100 GeV", Z(0, 100)),
    ("npv", "Number of good primary vertices", "After the pileup weights (2022 C–D golden profile). All data files are used, so "
     "data and MC have the same run range."),
    ("npv_zoom", "Number of good primary vertices, zoom on 10–50", Z(10, 50)),
    ("lhe_vpt", "Generator-level Z pT (simulation only)", "Z pT from the event generator, before any detector effect; no data. "
     "Shows which pT(ℓℓ)-binned DY sample contributes where."),
    ("lhe_vpt_zoom", "Generator-level Z pT, zoom on 0–200 GeV", Z(0, 200)),
]
SCORES = [("B", "RobustParT B score (b vs everything)"), ("CvL", "RobustParT CvL score (c vs light)"),
          ("CvB", "RobustParT CvB score (c vs b)")]
MAP = ("lep_eta_phi_ratio", "Lepton η–φ map: data / MC", "Both Z leptons, MC normalised to data in each map, cells of 1.0 in "
       "η × π/4 in φ. Colour scale from 0.85 to 1.15; the number in each cell is data/MC.")
SYSV = [("jet_pt", "Leading-jet pT"), ("jet_eta", "Leading-jet η"), ("z_pt", "pT(ℓℓ)"), ("lep0_pt", "Leading-lepton pT"),
        ("met_pt", "MET (after the MET cut)")]


def score_expl(reg, s):
    if reg == "incl":
        return "No tag requirement: the full score range is shown."
    if isall(reg):
        return ("Leading-jet score. The region needs at least one selected jet above the working point, which need not "
                "be the leading jet, so the leading jet can be below the cut.")
    wp = reg[-1]
    b, cvl, cvb = WPV[("RobustParT", wp)]
    used = (reg[0] == "b" and s == "B") or (reg[0] == "c" and s in ("CvL", "CvB"))
    cut = {"B": b, "CvL": cvl, "CvB": cvb}[s]
    return (f"Used in this selection: only jets above {cut:.4g} enter the region." if used else
            "Not used in this selection; shown for comparison.")


for reg in REGS:
    for v in [x[0] for x in VARS] + [f"jet_RobustParT{s}" for s, _ in SCORES] + [MAP[0]]:
        assert os.path.exists(f"{plotdir(reg)}/{v}.png"), (reg, v)
    for v, _ in SYSV:
        for ch in CHS:
            assert os.path.exists(f"{RD}/syst/plots/{v}_{ch}_{reg}.png"), (reg, v, ch)

N_SEC = 1 + len(VARS) + len(SCORES) + 1 + len(SYSV)
N_INTRO = 6
START = {reg: N_INTRO + 1 + i * N_SEC for i, reg in enumerate(REGS)}
deck = Deck(OUT, "Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · full statistics, run v2" + (" + JME forward-jet recipe"
            if JME else "") + (" + single top, tt̄ semilep." if ALLBKG else "") + (" + BTV method 1a (all jets)" if WSF
            else "") + " · all kinematic distributions")

# ------------------------------------------------------------------ cover
fig = page(DARK)
text(fig, 110, 250, "Z + jet in 2022 C–D, full data set (run v2" + (" + JetMET forward-jet recipe" if JME else "")
     + (", all backgrounds" if ALLBKG else "") + (", BTV method 1a" if WSF else "")
     + "): all kinematic distributions", 60, "white", "bold", width=1700, ls=1.15)
text(fig, 110, 500, ("Every data/MC distribution with the JetMET forward-jet recipe, without a tag requirement and for "
                     "'at least one selected jet tagged' (RobustParT b-tag and c-tag, Loose, Medium, Tight), the MC weighted "
                     "with the BTV method 1a weight w_SF over all selected jets, using our MC tagging-efficiency maps. "
                     "Backgrounds: tt̄ dileptonic, tW, WW, WZ, ZZ." if WSF else "Every data/MC distribution of run v2 with the JetMET forward-jet recipe (JER only for gen-matched jets "
                     "at 2.5 < |η| < 3, no jets below 50 GeV at 2.5 < |η| < 5, in the jets and the MET), without a tag "
                     "requirement and for the RobustParT b-tag and c-tag at Loose, Medium and Tight." + (" Backgrounds now also "
                     "include single top (tW, t-, s-channel) and tt̄ semileptonic; tt̄ dileptonic ext1 merged in."
                     if ALLBKG else "") if JME else
                     "Every data/MC distribution of the second full run, without a tag requirement and for the RobustParT "
                     "b-tag and c-tag at Loose, Medium and Tight. New DY Z pT weights, SingleMuon 2022C included."),
     30, "#C9D3E3", width=1650)
text(fig, 110, 740, f"Z→ee {LUMI['Zee'] / 1000:.2f} fb⁻¹, Z→μμ {LUMI['Zmm'] / 1000:.2f} fb⁻¹. Companion of the results deck "
     + ("slides_zbzc_full_wsf_Summer22.pdf (comparison with the leading-jet tag regions)." if WSF else
        "slides_zbzc_newbkg_full_Summer22.pdf (effect of the new backgrounds)." if ALLBKG else
        "slides_zbzc_full_v2jme_Summer22.pdf (comparison with run v2)." if JME else "slides_zbzc_full_v2_Summer22.pdf."),
     27, "white", "bold", width=1650)
text(fig, 110, 880, args.date, 26, "#C9D3E3")
deck.save(fig, foot=False)

# ------------------------------------------------------------------ contents
fig = page()
y = heading(fig, "Contents") + 10
rows = [["Analysis setup: data, simulation, selection, corrections, scale factors", "3–4"],
        ["How to read the plots", "5"], ["The seven regions side by side", "6"]]
for reg in REGS:
    rows.append([f"{rname(reg)[0].upper() + rname(reg)[1:]}: {N_SEC - 1} pages of plots", f"{START[reg]}–{START[reg] + N_SEC - 1}"])
rows.append(["Summary", str(N_INTRO + len(REGS) * N_SEC + 1)])
table(fig, 110, y, [("section", 1460, "left"), ("pages", 240, "right")], rows, 24)
deck.save(fig)

setup_slides(deck)

# ------------------------------------------------------------------ how to read
fig = page()
y = heading(fig, "How to read the plots",
            "Same plot style and the same page order in every section, so the same page of two sections can be compared "
            "directly.") + 10
y = bullets(fig, 110, y, 1700, "Plots", [
    "Left panel Z→ee, right panel Z→μμ. Black points: data. Stack: MC, ordered by size, with DY split by the hadron flavour "
    "of the leading jet (DY + b, DY + c, DY + light), " + ("tt̄ (2ℓ2ν + ℓν2q), single top (tW, t-, s-channel)" if ALLBKG
    else "tt̄ (2ℓ2ν), single top (tW)" if WSF else "tt̄ (2ℓ2ν)") + " and dibosons (WW, WZ, ZZ).",
    "All cuts applied (full selection) unless the page says otherwise (MET without the MET cut, number of jets). MC with all "
    "corrections, weights and SFs, normalised to the luminosity: nothing is scaled to data.",
    "Lower panel: data/MC; hatched band = MC statistical uncertainty only.",
    "Statistics box: data and MC yields, data/MC, mean and RMS, χ²/ndf of data vs MC (statistical errors); for pT "
    "distributions also the slope of a straight-line fit to data/MC in % per 100 GeV.",
    "At the end of each section: five distributions with the SF uncertainty band (all SF up/down variations in quadrature, "
    "orange; grey = plus MC statistics). The last bin of these includes the overflow.",
], size=22)
note(fig, y + 10, "Not included in any band yet",
     "Jet energy scale and resolution, luminosity, cross sections, DY modelling.", OPEN, size=21)
deck.save(fig)

# ------------------------------------------------------------------ regions side by side
fig = page()
y = heading(fig, "The seven regions side by side",
            "All cuts. data/MC ± statistical error; SF unc. = SF uncertainty of the MC as a change of data/MC (MC up / MC "
            "down). Fractions of the MC yield; kept = data in the region / data without tag. Z→ee / Z→μμ.") + 4
rows = []
for reg in REGS:
    e, m = CMP["Zee"][reg], CMP["Zmm"][reg]
    se, sm = SY["Zee"][reg]["total"]["total MC"], SY["Zmm"][reg]["total"]["total MC"]
    rows.append([rname(reg), f"{e['r']:.3f} / {m['r']:.3f}", f"−{100 * se[0]:.1f}/+{-100 * se[1]:.1f}%",
                 f"{100 * e['kept']:.1f}%", f"{100 * e['frac']['b']:.0f} / {100 * m['frac']['b']:.0f}%",
                 f"{100 * e['frac']['c']:.0f} / {100 * m['frac']['c']:.0f}%",
                 f"{100 * e['frac']['l']:.0f} / {100 * m['frac']['l']:.0f}%",
                 f"{e['slope_zpt'][0]:+.1f} / {m['slope_zpt'][0]:+.1f}", f"{e['slope_jetpt'][0]:+.1f} / {m['slope_jetpt'][0]:+.1f}"])
y = table(fig, 110, y, [("region", 260, "left"), ("data/MC", 210, "right"), ("SF unc. (ee)", 200, "right"),
                        ("kept (ee)", 140, "right"), ("DY+b", 160, "right"), ("DY+c", 160, "right"), ("DY+light", 170, "right"),
                        ("slope pT(ℓℓ)", 200, "right"), ("slope jet pT", 200, "right")], rows, 20) + 10
text(fig, 110, y, "Slopes of data/MC in % per 100 GeV (pT(ℓℓ) 0–400 GeV, jet pT 30–300 GeV); statistical errors 0.3–2.9, "
     "see the results deck.", 19, BODY, width=1700)
deck.save(fig)


# ------------------------------------------------------------------ sections
def plot_page(reg, path, title, expl, w=None):
    fig = page()
    text(fig, 110, 34, f"RobustParT · {rname(reg)}", 24, ACCENT, "bold")
    y = text(fig, 110, 70, title, 42, DARK, "bold", width=1700, ls=1.15)
    if expl:
        y = text(fig, 110, y + 6, expl, 23, BODY, width=1700)
    if isinstance(path, (list, tuple)):
        for i, p in enumerate(path):
            image(fig, p, y + 12, x=110 + i * 860, w=840, hmax=1025 - y - 12)
    else:
        image(fig, path, y + 12, hmax=1025 - y - 12)
    deck.save(fig)


for reg in REGS:
    fig = page(DARK)
    yy = text(fig, 110, 120, rname(reg)[0].upper() + rname(reg)[1:], 64, "white", "bold", width=1700, ls=1.15)
    text(fig, 110, yy + 20, rcut(reg), 30, "#C9D3E3", width=1650)
    hdr = ["", "data", "MC", "data/MC", "DY+b", "DY+c", "DY+light", "tt̄+ST+VV" if ALLBKG else "tt̄+VV", "kept"]
    xs = [110, 330, 560, 790, 1060, 1210, 1360, 1540, 1700]
    for x, h in zip(xs, hdr):
        text(fig, x, 430, h, 26, "#C9D3E3", "bold")
    for k, (ch, lab) in enumerate(CHS.items()):
        v = CMP[ch][reg]
        for x, val in zip(xs, (lab, f"{v['data']:,.0f}", f"{v['mc']:,.0f}", f"{v['r']:.3f} ± {v['re']:.3f}", pct(v["frac"]["b"]),
                               pct(v["frac"]["c"]), pct(v["frac"]["l"]), pct(v["frac"]["bkg"]), pct(v["kept"]))):
            text(fig, x, 490 + k * 60, val, 27, "white")
    text(fig, 110, 680, "All cuts. Fractions are of the MC yield; kept = data in this region / data without tag requirement. "
         "Statistical errors only.", 23, "#C9D3E3", width=1700)
    text(fig, 110, 760, f"{N_SEC - 1} pages follow, in this order: Z and leptons, jets, Z–jet, MET and vertices, generator Z "
         "pT, the RobustParT scores, the lepton η–φ map, then five plots with the SF uncertainty band.", 23, "#C9D3E3",
         width=1700)
    deck.save(fig)
    njet = ("The 0 bin = events without a jet (not in any other plot)." if reg == "incl" else
            "At least one jet is tagged here, so every event has at least one jet." if isall(reg) else
            "The leading jet is tagged here, so every event has at least one jet.")
    tagged = ("" if reg == "incl" else " (not necessarily the tagged jet)" if isall(reg)
              else f" (this is the {reg[0]}-tagged jet)")
    for var, title, expl in VARS:
        plot_page(reg, f"{plotdir(reg)}/{var}.png", title.format(tagged=tagged), expl.format(njet=njet))
    for s, title in SCORES:
        plot_page(reg, f"{plotdir(reg)}/jet_RobustParT{s}.png", f"Leading-jet {title}", score_expl(reg, s))
    plot_page(reg, f"{plotdir(reg)}/{MAP[0]}.png", MAP[1],
              MAP[2] + (" Few events per cell in this region." if reg.endswith(("M", "T")) else ""))
    for v, lab in SYSV:
        plot_page(reg, [f"{RD}/syst/plots/{v}_{ch}_{reg}.png" for ch in CHS], f"{lab} with the SF uncertainty band",
                  "Left Z→ee, right Z→μμ. Orange: SF uncertainty (all sources in quadrature); grey: plus MC statistics. "
                  "Last bin includes the overflow.")

# ------------------------------------------------------------------ summary
if WSF:
    fig = page()
    y = heading(fig, "Summary of the numbers in this deck",
                "All cuts. Z→ee / Z→μμ. The comparison with the leading-jet tag regions is in the results deck "
                "slides_zbzc_full_wsf_Summer22.pdf.") + 6
    rows = []
    for reg in REGS:
        e, m = CMP["Zee"][reg], CMP["Zmm"][reg]
        rows.append([rname(reg), f"{e['r']:.3f} / {m['r']:.3f}",
                     f"{100 * e['frac']['b']:.0f} / {100 * e['frac']['c']:.0f} %",
                     f"{e['slope_zpt'][0]:+.1f} / {m['slope_zpt'][0]:+.1f}",
                     f"{e['slope_jetpt'][0]:+.1f} / {m['slope_jetpt'][0]:+.1f}"])
    table(fig, 110, y, [("region", 520, "left"), ("data/MC", 260, "right"), ("DY+b / DY+c (ee, lead. jet)", 380, "right"),
                        ("slope pT(ℓℓ)", 260, "right"), ("slope jet pT", 260, "right")], rows, 20)
    deck.save(fig)
elif JME:
    NB = {reg: json.load(open(f"{NBDIR}/numbers_{reg}.json")) for reg in REGS}
    fig = page()
    y = heading(fig, "Summary of the numbers in this deck",
                "All cuts unless stated. Z→ee / Z→μμ. " + ("data/MC before = JME-recipe run without the new backgrounds."
                if ALLBKG else "The comparison with run v2 is in slides_zbzc_full_v2jme_Summer22.pdf.")) + 6
    rows = []
    for reg in REGS:
        e, m = CMP["Zee"][reg], CMP["Zmm"][reg]
        b0 = CMP_ALL["v1"]
        rows.append([rname(reg)] + ([f"{b0['Zee'][reg]['r']:.3f} / {b0['Zmm'][reg]['r']:.3f}"] if ALLBKG else []) + [
                     f"{e['r']:.3f} / {m['r']:.3f}",
                     " / ".join(f"{NB[reg]['met_pt_nm1'][ch]['full']['metbins']['50-100'][0]:.2f}" for ch in CHS),
                     f"{100 * e['frac']['b']:.0f} / {100 * e['frac']['c']:.0f} %",
                     f"{e['slope_zpt'][0]:+.1f} / {m['slope_zpt'][0]:+.1f}",
                     f"{e['slope_jetpt'][0]:+.1f} / {m['slope_jetpt'][0]:+.1f}"])
    W = (260, 220, 220, 300, 240, 230, 230) if ALLBKG else (330, 0, 230, 330, 260, 250, 250)
    table(fig, 110, y, [("region", W[0], "left")] + ([("data/MC before", W[1], "right")] if ALLBKG else []) + [
                        ("data/MC", W[2], "right"), ("MET 50–100 (no MET cut)", W[3], "right"),
                        ("DY+b / DY+c (ee)", W[4], "right"), ("slope pT(ℓℓ)", W[5], "right"), ("slope jet pT", W[6], "right")],
          rows, 20)
    deck.save(fig)
else:
    fig = page()
    y = heading(fig, "Summary of what the distributions show") + 10
    e0, m0 = CMP["Zee"]["incl"], CMP["Zmm"]["incl"]
    y = note(fig, y, "pT(ℓℓ) is flat with the new Z pT weights; the leading-jet pT falls",
             f"No tag: pT(ℓℓ) slope {e0['slope_zpt'][0]:+.1f} (ee) / {m0['slope_zpt'][0]:+.1f} (μμ) % per 100 GeV, jet pT "
             f"{e0['slope_jetpt'][0]:+.1f} / {m0['slope_jetpt'][0]:+.1f}. The pT(jet)/pT(ℓℓ) balance shows why: the data have "
             "more events with a jet much softer than the Z (already in the first full run).", OPEN, size=21) + 14
    y = note(fig, y, "Normalisation: data/MC 0.97 (ee) / 0.96 (μμ) without a tag, 0.96–1.02 in the tagged regions",
             "Inside the SF uncertainty everywhere except the μμ no-tag region (±2%); luminosity and cross sections are not yet in "
             "the uncertainties. Shapes: see the χ²/ndf in the statistics box of each plot.", INFO, size=21) + 14
    y = note(fig, y, "Known: MC above data at MET 50–100 GeV (all cuts except MET), in every region",
             "data/MC at MET 50–100 GeV, ee / μμ: no tag 0.69 / 0.67; b-tag L 0.76 / 0.74, M 0.85 / 0.83, T 0.90 / 0.89; c-tag L "
             "0.69 / 0.66, M 0.72 / 0.69, T 0.81 / 0.76. The JER effect of the MET study; smaller where tt̄ (real MET) is a larger "
             "part of the MC.", INFO, size=21) + 14
    note(fig, y, "Tighter tags: purer, fewer events, larger SF bands",
         "b-tag Tight is 84% DY + b, c-tag Tight 53% DY + c. The SF uncertainty of the MC yield is ±3–5% in the b-tag regions "
         "and about ±8–11% at c-tag Tight. Results and open points: slides_zbzc_full_v2_Summer22.pdf.", INFO, size=21)
    deck.save(fig)

deck.close()
print(OUT)
