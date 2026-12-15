"""Slides (2026-12-15): MC b/c-tagging efficiency maps for the BTV fixed-WP method 1a, 20-file MC test.

Asked in the group meeting: compute eps(pT, eta, flav) = N(tagged jets) / N(all jets) per hadron flavour as 2D maps
(formula: BTV wiki "Recommendations for fixedWP SFs", src/BTVNanoCommissioning/Recommendations for fixedWP SFs -
BTV Internal Wiki.pdf; examples: Update_ZbJets_27Jan2026.pdf p. 9, Z_cjets_SMP_v_Meena_21_04_26.pdf p. 13).
Inputs: make_zbzc_tageff.py outputs in hists_<run>/Summer22/tageff/.
Usage:  PYTHONPATH=$PWD python make_zbzc_tageff_slides_pdf.py [run]
Output: hists_<run>/Summer22/slides_zbzc_tageff_Summer22.pdf
"""
import os
import re
import sys

RUN = sys.argv[1] if len(sys.argv) > 1 else "zbzc_run3_20f_tageff"
RD = f"hists_{RUN}/Summer22"
TD = f"{RD}/tageff"
os.environ["ZBZC_DECK_DIR"] = RD
from zbzc_slides_common import ACCENT, DARK, GOOD, INFO, OPEN, Deck, heading, image, note, page, table, text  # noqa: E402,E501

TEST = "20-file MC test" if "20f" in RUN else "full MC statistics"
OUT = f"{RD}/slides_zbzc_tageff_Summer22.pdf"
WPN = {"L": "Loose", "M": "Medium", "T": "Tight"}


def read_summary():
    """{(group label, jets label, mode): {wp: [(eff, err, n) for b, c, l]}} from tageff_summary.txt."""
    out, key = {}, None
    for line in open(f"{TD}/tageff_summary.txt"):
        m = re.match(r"== (.+), (all selected jets|leading jet), (sample|weighted|raw)", line.strip())
        if m:
            key = m.groups()
            out[key] = {}
            continue
        f = line.split()
        if key and f and (f[0].startswith("btag") or f[0].startswith("ctag")):
            vals = re.findall(r"([-\d.]+) ±\s*([-\d.]+) \(\s*(\d+)\)", line)
            out[key][f[0]] = [(float(a), float(b), int(c)) for a, b, c in vals]
    return out


S = read_summary()


def eff(group, wp, flav, jets="all selected jets", mode="sample"):
    return S[(group, jets, mode)][wp]["bcl".index(flav)]


def wpl(wp):
    """btagRobustParT_T -> RobustParT b-tag Tight"""
    kind, rest = wp[:4], wp[4:]
    t, w = rest.rsplit("_", 1)
    return f"{t} {kind[0]}-tag {WPN[w]}"


def fmt(v):
    e, u, _ = v
    return f"{e:.1f} ± {u:.1f}" if e >= 1 else f"{e:.2f} ± {u:.2f}"


deck = Deck(OUT, f"Summer22 (2022 C–D), 13.6 TeV · Z→ℓℓ + jet · MC b/c-tagging efficiency maps ({TEST})")

# ------------------------------------------------------------------ 1. question, formula, which jets
fig = page()
y = heading(fig, "MC b- and c-tagging efficiency maps, as the BTV fixed-WP recipe asks",
            "Asked in the group meeting: compute the tagging efficiency of our MC as 2D maps in jet pT and |η|, with "
            "the formula of the BTV wiki (Recommendations for fixed working point SFs), for b, c and light jets.")
y = text(fig, 110, y + 4, "Definition (BTV wiki)", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "ε(pT, η, flavour) = N(jets of this true flavour that pass the working point) / N(all jets of this "
         "true flavour), in bins of pT and |η|. True flavour = hadronFlavour (5 = b, 4 = c, else light).", 21, DARK,
         width=1700, ls=1.3) + 14
y = text(fig, 110, y, "Which jets", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "The inclusive jet candidates that pass our jet selection, before any tagging: every AK4 PUPPI jet "
         "with pT > 30 GeV, |η| < 2.5, Tight-lepton-veto ID and ΔR > 0.4 from the two leptons, in events that pass "
         "the full Z + jet selection (trigger, two leptons, 71 < m(ℓℓ) < 111 GeV, MET < 50 GeV, ≥ 1 jet). This "
         "follows the wiki: 'derive these efficiencies after the analysis event selection, but omitting any b-tagging "
         "selection'. As a cross-check we also made the maps from the leading jet only (the jet we tag today).",
         21, DARK, width=1700, ls=1.3) + 14
y = text(fig, 110, y, "Where ε is used: event weight of method 1a", 23, ACCENT, "bold") + 4
y = text(fig, 110, y, "w = Π over tagged jets of SF  ×  Π over untagged jets of (1 − SF·ε) / (1 − ε). For a tagged jet "
         "SF·ε / ε = SF: the efficiency cancels. It only enters through jets that are used as NOT tagged.",
         21, DARK, width=1700, ls=1.3) + 14
note(fig, y, "What this means for us today",
     "We tag only the leading jet and only use 'tagged' regions, so our current results already equal method 1a "
     "(weight = SF of the tagged jet) and do not change. The maps are needed as soon as we use untagged jets: a "
     "0-tag or anti-tag region, exclusive categories like 'passes Loose but not Tight', or tagging all jets as in the "
     "Z+b update of 27 Jan 2026.", INFO, size=20)
deck.save(fig)

# ------------------------------------------------------------------ 2. what was run
fig = page()
y = heading(fig, "What we ran",
            "Workflow Zb_Zc_ratio_v2_jmefull_eff = our nominal Summer22 setup (v2 + JetMET forward-jet recipe), plus "
            "one new histogram. Same cuts, corrections, scale factors and weights; only MC (efficiencies need no data).")
rows = [["DY → ℓℓ, amc@NLO, 5 LHE pT(ll) slices (inclusive < 100, 100–200, 200–400, 400–600, > 600)", "DY+jets", "5 × 20"],
        ["tt̄ dileptonic (TTto2L2Nu) + tt̄ semileptonic (TTtoLNu2Q) + tW (TWminus, TbarWplus)", "tt̄ + tW", "4 × 20"],
        ["WW, WZ, ZZ (pythia8)", "VV", "3 × 20"]]
y = table(fig, 110, y + 6, [("Samples (Run3Summer22 NanoAODv12)", 1150, "left"), ("group", 230, "left"),
                            ("files", 200, "right")], rows, 19) + 10
y = text(fig, 110, y, "• All processed event counts equal DAS (12/12 samples). Groups are kept separate, as the wiki "
         "asks (efficiencies differ between processes); 'all MC' is also given.", 19, DARK, width=1700, ls=1.3) + 6
y = text(fig, 110, y, "• Taggers and working points: RobustParT (our nominal tagger), plus PNet and DeepJet; b-tag (B > cut) "
         "and c-tag (CvL > cut and CvB > cut), Loose / Medium / Tight, BTV Summer22 values.", 19, DARK, width=1700,
         ls=1.3) + 6
y = text(fig, 110, y, "• Binning: pT 30, 50, 70, 100, 140, 200, 300, 600, 1000 GeV (BTV recommendation from our 30 GeV "
         "threshold on; jets above 1000 GeV go into the last bin); |η| 0, 0.5, 1.0, 1.5, 2.0, 2.5. Channels ee + μμ summed.",
         19, DARK, width=1700, ls=1.3) + 6
y = text(fig, 110, y, "• Each cell shows the efficiency in % ± its statistical uncertainty (binomial). Grey cells: fewer "
         "than 10 MC jets.", 19, DARK, width=1700, ls=1.3) + 12
note(fig, y, "Output", "2D maps, ε vs pT plots and one JSON file with every map (values, uncertainties, MC jet counts, "
     f"per channel) in {TD}/ (tageff_Summer22.json). The JSON can be read directly when we apply the method 1a weight.",
     GOOD, size=19)
deck.save(fig)

# ------------------------------------------------------------------ 3. how to fill the maps
fig = page()
y = heading(fig, "How to count the jets: event weights, plain counts, or sample-weighted counts",
            "The literal definition uses the full MC event weight (cross-section, pileup, lepton and trigger SFs, "
            "Z pT weight; no tag SF). For our amc@NLO DY sample this is very noisy in some cells.")
image(fig, f"{TD}/maps_weighted/DY_all/btagRobustParT_T.png", y, x=260, w=1400, hmax=372)
y += 380
y = note(fig, y, "1. Event weights: correct definition, but a few events decide sparse cells",
         "The DY slices differ by ~10⁴ in weight per event, and amc@NLO has negative weights. Example: b jets, 300–600 "
         "GeV, |η| < 0.5: ~2,000 jets of the PTLL-200/400/600 samples add up to a weight of ≈ 40, while 3 jets of the "
         "inclusive sample (LHE pT(ll) < 100) carry +20 and −62 → 187 % ± 329 % (map above).", OPEN, size=17) + 6
y = note(fig, y, "2. Plain counts (every MC jet counted once): smooth, but biased",
         "At the same jet pT the efficiency depends on the DY slice: RobustParT Tight, b jets, 100–140 GeV: 80.7 % "
         "(inclusive, < 100 GeV), 76.5 % (100–200), 73.8 % (200–400), 74.8 % (400–600), 72.3 % (> 600). Same trend "
         "for the c-tag efficiency of c jets; not for the mistag rates. Plain counts over-weight the high-pT(ll) slices "
         "(most MC jets, little cross-section): b-tag Tight efficiency 3–5 points too low at 70–300 GeV.", OPEN,
         size=17) + 6
note(fig, y, "3. Sample-weighted counts (our choice): each sample's jets get one weight, its mean weight per jet",
     "Keeps the cross-section mix of the samples, removes the per-event sign noise, always between 0 and 1. It follows "
     "the event-weight result (b-tag Tight, b jets, 100–300 GeV: 78–80 % vs 80–82 %) with ~3× smaller errors; the "
     "300–600 GeV cell above becomes 75 ± 9 %. Maps of all three versions are in the outputs; pages 10–11 compare them.",
     GOOD, size=17)
deck.save(fig)


def map_page(wp, title, sub, group="DY", jets="all", find=None):
    fig = page()
    y = heading(fig, title, sub)
    d = "maps"
    y = image(fig, f"{TD}/{d}/{group}_{jets}/{wp}.png", y, x=60, w=1800, hmax=600 if find else 680) + 8
    if find:
        note(fig, y, find[0], find[1], find[2] if len(find) > 2 else INFO, size=19)
    deck.save(fig)


# what the maps / the eps-vs-pT numbers show (read by hand from the 20-file outputs, 2026-12-15; DY+jets)
TREND = {
    "btagRobustParT_L": "b jets 91–96 % at all pT. Light mistag 6–12 % (lowest at 140–300 GeV), rising with |η| "
                        "to 18 % at 2.0–2.5. c mistag 40–51 %, higher in the endcap.",
    "btagRobustParT_M": "b jets 77 % at 30–50 GeV, 87–90 % at 70–300 GeV; lower in the endcap (74 % at |η| 2.0–2.5). "
                        "c mistag 12–15 %, flat. Light mistag 0.8–1.5 %, rising with |η| (0.7 → 1.8 %).",
    "btagRobustParT_T": "b jets 60 % at 30–50 GeV, 78–81 % at 100–300 GeV; 72 % in the barrel vs 58 % at |η| "
                        "2.0–2.5. c mistag 2.4–3.7 %, flat. Light mistag ≈ 0.1 %, up to 0.2 % at the highest pT.",
    "ctagRobustParT_L": "c jets 94–97 % everywhere; but also 81–92 % of light jets and 23–46 % of b jets pass "
                        "(Loose c-tag is very loose). b mistag falls with pT (46 % at 30–50 GeV → 23 % at 140–300).",
    "ctagRobustParT_M": "c jets 65–70 %, flat in pT and |η|. b mistag 32 % at 30–50 GeV → 15 % at high pT. Light "
                        "mistag 20–25 %, rising with |η| (20 → 32 %).",
    "ctagRobustParT_T": "c jets 39 % at 30–50 GeV, 45–49 % at 50–300 GeV, 36 % above 600 GeV; 46–48 % in the barrel "
                        "vs 30 % at |η| 2.0–2.5. b mistag 24 % → 12 % with pT. Light mistag 2.6–3.0 %, flat.",
}
for kind, kname in (("btag", "b-tag"), ("ctag", "c-tag")):
    for w in "LMT":
        wp = f"{kind}RobustParT_{w}"
        b, c, l_ = (eff("DY+jets", wp, f) for f in "bcl")
        map_page(wp, f"RobustParT {kname} {WPN[w]}: DY+jets, all selected jets",
                 "Efficiency (tagged flavour) and mistag rates (other flavours) in %, sample-weighted counts, ee + μμ.",
                 find=(f"Averaged over our jets: b {fmt(b)} %, c {fmt(c)} %, light {fmt(l_)} %", TREND[wp]))

MODES_NOTE = {
    "btagRobustParT_T": ("Sample-weighted counts follow the event weights; plain counts are 3–5 points low at 70–300 GeV",
                         "Above 300 GeV all three are limited by the few inclusive-DY jets (LHE pT(ll) < 100): e.g. b jets "
                         "70.6 ± 5.3 % at 300–600 GeV (sample-weighted) while tt̄ + tW gives 79 % there. The full run "
                         "will tell whether this dip is real."),
    "ctagRobustParT_T": ("Same picture for the c-tag: plain counts too low for c jets at 30–100 GeV, too high for the b "
                         "mistag", "Light mistag 600–1000 GeV: 7 ± 4 % (sample-weighted) vs 3.5 % (plain), again a few "
                         "inclusive-DY jets; one cell (|η| < 0.5) reads 15.8 ± 10.7 %."),
}
PROC_NOTE = {
    "btagRobustParT_T": ("b-jet efficiency: DY+jets and tt̄ + tW agree within ~1 point from 50 to 300 GeV",
                         "Differences: lowest bin 30–50 GeV (tt̄ 64.6 %, VV 62.5 %, DY 59.6 %) and above 300 GeV (DY "
                         "statistics, see above). Mistag rates agree within errors."),
    "ctagRobustParT_T": ("c-jet efficiency depends on the process: VV 4–7 points above DY, tt̄ + tW 5–12 points below",
                         "The c jets come from different sources (W → cs in VV and tt̄; gluon splitting and c-initial "
                         "states in DY), so separate maps per group are needed for the c-tag, as the wiki says. tt̄ has "
                         "only ~1,400 c jets in this test. b and light mistag agree within errors."),
    "btagRobustParT_L": ("b-jet efficiency 91–97 % in all groups",
                         "Light mistag: tt̄ ~1–2 points above DY at low pT. DY dip at 300–600 GeV (85 %) again from "
                         "low inclusive-DY statistics."),
    "ctagRobustParT_L": ("c-jet efficiency 94–98 % in all groups; light mistag 81–94 % everywhere",
                         "Loose c-tag rejects almost no light jets; b mistag similar in all groups (falls with pT)."),
}

# ------------------------------------------------------------------ the three estimators, 1D
for wp in ("btagRobustParT_T", "ctagRobustParT_T"):
    fig = page()
    y = heading(fig, f"Cross-check of the three ways to count, {wpl(wp)}",
                "ε vs jet pT, |η| integrated, DY+jets, all selected jets. Black: sample-weighted counts (our choice); "
                "red: full event weights; purple: plain counts.")
    y = image(fig, f"{TD}/modes/DY/{wp}.png", y, x=60, w=1800, hmax=600) + 8
    note(fig, y, MODES_NOTE[wp][0], MODES_NOTE[wp][1], INFO, size=19)
    deck.save(fig)

# ------------------------------------------------------------------ process dependence
for wp in ("btagRobustParT_T", "ctagRobustParT_T", "btagRobustParT_L", "ctagRobustParT_L"):
    fig = page()
    y = heading(fig, f"Process dependence: {wpl(wp)}",
                "ε vs jet pT, |η| integrated, all selected jets, sample-weighted counts: DY+jets, tt̄ + tW, VV and all MC. "
                "The wiki asks for separate maps per process group when they differ.")
    y = image(fig, f"{TD}/pt/all/{wp}.png", y, x=60, w=1800, hmax=590) + 8
    note(fig, y, PROC_NOTE[wp][0], PROC_NOTE[wp][1], INFO, size=19)
    deck.save(fig)

# ------------------------------------------------------------------ all vs leading
for wp in ("btagRobustParT_T", "ctagRobustParT_T"):
    fig = page()
    y = heading(fig, f"All selected jets vs leading jet only: {wpl(wp)}",
                "DY+jets, ε vs jet pT, |η| integrated, sample-weighted counts. The maps are binned in pT and |η|, so the two "
                "should agree within a bin unless the jet topology matters.")
    y = image(fig, f"{TD}/all_vs_lead/DY/{wp}.png", y, x=60, w=1800, hmax=600) + 8
    note(fig, y, "All selected jets and the leading jet agree within the errors in every pT bin",
         "So, within a (pT, |η|) cell, it does not matter whether the jet is the leading one: one map serves both.",
         GOOD, size=19)
    deck.save(fig)

# ------------------------------------------------------------------ summary table
fig = page()
y = heading(fig, "Integrated efficiencies (all pT and |η|), RobustParT, all selected jets, sample-weighted",
            "In %; tagged flavour in bold. These are averages over our jet spectrum, only for orientation: the "
            "method 1a weight uses the per-cell values of the maps.")
rows, bold = [], []
for g in ("DY+jets", "ttbar + tW", "VV"):
    key = (g, "all selected jets", "sample")
    if key not in S:
        continue
    for kind in ("btag", "ctag"):
        for w in "LMT":
            wp = f"{kind}RobustParT_{w}"
            rows.append([g.replace("ttbar", "tt̄"), f"{kind[0]}-tag {WPN[w]}"] + [fmt(v) for v in S[key][wp]])
y = table(fig, 110, y + 6, [("group", 260, "left"), ("working point", 300, "left"), ("b jets", 330, "right"),
                            ("c jets", 330, "right"), ("light jets", 330, "right")], rows, 17)
deck.save(fig)

# ------------------------------------------------------------------ new wiki note on charm + next steps
fig = page()
y = heading(fig, "Notes from the BTV wiki that matter for a b/c measurement",
            "New in the wiki version uploaded on 15 Dec 2026 (not in the copy uploaded earlier the same day).")
y = note(fig, y + 4, "In the b-tag working-point method, c jets get the b-jet SF",
         "'Charm jets are treated together with b jets, i.e. common scale factors and uncertainties.' This is what we "
         "do: btag <tagger>_comb is evaluated for hadronFlavour 4 and 5.", GOOD, size=19) + 10
y = note(fig, y, "b-tag and c-tag working-point SFs must not be used together",
         "'Both cannot be used together, as the scale factor corrections are not multiplicative. If you require both "
         "the identification of b and c jets, the recommendation is to use the shape correction c-tagging scale "
         "factors.' Today each of our regions uses one tagger type only (b-tag region: b-tag SFs; c-tag region: "
         "c-tag SFs), and the jets of the two regions overlap. If the final b/c result needs one event "
         "categorisation with both (e.g. exclusive b-tagged / c-tagged / untagged), BTV asks for the c-tag shape SFs "
         "instead of fixed working points; worth asking the group / BTV which they want.", OPEN, size=19) + 10
note(fig, y, "Next steps (proposed)",
     "(1) Group: OK to use sample-weighted counts for the maps (event weights as cross-check)? (2) Full-statistics MC run with the same workflow "
     "(fills the high-pT cells; ~3 h). (3) Decide where the maps are used: tag all jets / exclusive categories with "
     "the method 1a weight, or keep leading-jet tagged regions (then ε cancels).", INFO, size=19)
deck.save(fig)

# ------------------------------------------------------------------ appendix: other taggers, other groups
for t in ("PNet", "DeepJet"):
    for kind in ("btag", "ctag"):
        map_page(f"{kind}{t}_T", f"Appendix: {t} {kind[0]}-tag Tight, DY+jets, all selected jets",
                 "Sample-weighted counts, ee + μμ.")
for kind in ("btag", "ctag"):
    map_page(f"{kind}RobustParT_T", f"Appendix: RobustParT {kind[0]}-tag Tight, tt̄ + tW, all selected jets",
             "Sample-weighted counts, ee + μμ.", group="top")
deck.close()
print("wrote", OUT, deck.n, "pages")
