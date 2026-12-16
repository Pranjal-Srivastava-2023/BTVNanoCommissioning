"""
Run 3 Z(->ee/mumu) + heavy-flavour jet workflow, for measuring the Z+b / Z+c
ratio. The jet collection is chosen with `jet`:

- "AK4" (default, workflow "Zb_Zc_ratio"): resolved Z+jet. Leading AK4 (PUPPI)
  jet with pT > 30, |eta| < 2.5, tight-lepton-veto jet ID and dR > 0.4 from the
  leptons; no Z pT requirement. Tagger: ParticleNet AK4 B / CvL / CvB.
  Flavour from Jet_hadronFlavour: b (5), c (4), l (else). AK4 jets carry no
  hadron counts in NanoAOD, so there is no b/bb or c/cc split. Every AK4
  histogram also has a second flavour axis "pflav" from |Jet_partonFlavour|:
  b (5), c (4), uds (1-3), g (21), none (0, no parton matched), so the two
  definitions can be compared; nevt_migration holds the raw hadron x parton
  flavour counts.
- "AK8" (workflow "Zb_Zc_ratio_AK8"): boosted selection following the Run 2
  QCD_sf workflow (QCD_validation.py) -- leading AK8 jet with pT > 200,
  |eta| < 2.5, msoftdrop > 40 and two subjets, dR > 0.8 from the leptons.
  Tagger: ParticleNet XbbVsQCD / XccVsQCD (particleNetMD_* no longer exist).
  Flavour from B/C hadron counts: bb (>= 2 B), b (1 B), cc (0 B, >= 2 C),
  c (0 B, 1 C), l.

Common Z selection, with these Run 3 changes w.r.t. Run 2: two leptons in the
Z mass window, low MET, tight muon ID (matches the MUO tight ID / tight PF iso
SFs), opposite-sign lepton pair, PuppiMET; framework correctionlib SFs (pileup,
lepton ID/iso/reco) instead of the old framework's histograms; no L1 prefiring
weight (none in Run 3).

Campaigns: Summer22 (2022 C-D), Summer22EE (2022 E-G), Summer23 (2023 C),
Summer23BPix (2023 D), MC and data. The framework's common_shifts applies the
JEC/JER (jets and type-1 PuppiMET), muon and electron scale/smearing and the
jet veto map (JME recipe: events with a jet of pT > 15, tight ID, EM fraction
< 0.9 and no PF muon within 0.2 in a vetoed region are dropped). MC weights:
pileup, lepton ID/iso/reco SFs and the single-lepton trigger SF. Either lepton
can fire the trigger, so the event SF is [1 - (1 - eD0)(1 - eD1)] /
[1 - (1 - eM0)(1 - eM1)] with the POG data/MC efficiencies of both leptons:
Zee EGM Ele30, Zmm MUO IsoMu24 (nominal_DATAeff / nominal_MCeff, in the MUO
file since its 2026-06 update). Muons: pT > mu_pt_min (default 26 GeV, where the
MUO trigger SFs start), |eta| < 2.4, leading lepton pT > 35 in both channels.
mu_trig_sf="lead" gives the earlier leading-muon-only SF (used until 2026-11-08).
Data datasets must carry their run era (e.g. "Muon_Run2022C") so that the JEC
era can be matched. JME MET filters (selection.MET_filters) on data and MC.

AK4 tag regions (axis "tag" on all histograms of the selected events and on
n_jet): "incl" (no tag requirement), and for each tagger in `taggers` and each
working point in tag_wps (default L, M, T) a b-tag region (leading jet B > WP)
and a c-tag region (leading jet CvL > WP and CvB > WP); cuts from the BTV
correctionlib files of the campaign. Region names: PNet "btag_<WP>" /
"ctag_<WP>", the others "btag<Tagger>_<WP>" / "ctag<Tagger>_<WP>" with Tagger =
DeepJet (btagDeepFlav*) or RobustParT (btagRobustParTAK4*).
All regions are filled independently, so a jet can be in several. In MC the tagged events
are weighted by the BTV fixed-WP SF of the leading jet for its hadron flavour,
from the tagger's own corrections: btag <t>_comb (b, c) / <t>_light (udsg);
ctag <t>_wc (c, W+c) / <t>_tnp (b, ttbar) / <t>_light (udsg), <t> = particleNet,
deepJet, robustParticleTransformer. Only tagged
events are plotted, so no MC tagging efficiencies are needed. Jets outside the
SF pT / |eta| range get the SF at the edge.

met_pt_nm1: PUPPI MET up to 200 GeV for events passing every cut except MET < 50.
pu_ntrue_npv (MC): true pileup vs N good PV of the selected events, to reweight
the MC to the pileup profile of the data lumisections actually processed.
mu_variants=True: muvar_* histograms (Zmm only, axes variant x stage) where each
variant changes one thing in the muon selection or weights (MU_VARIANTS); since
2026-11-15 also one cut at a time (muon pT / |eta|, Z mass window, MET, jet pT /
|eta| / ID, loose tau veto) for the data/MC pT-slope study.
dphi_met / stage_dphi_met: Delta phi between MET and the jets, Z and leptons per
MET bin (MET > 50 data/MC deficit study). stage_jany: pT and |eta| of that leading
any-eta jet ("jany") per MET bin and Delta phi(MET, jany) region (2026-11-16).
jer_smear=False (workflow "Zb_Zc_ratio_nojer"): MC jets and type-1 MET without JER
smearing, everything else as nominal (test of the MET > 50 deficit, 2026-11-16).
jer_met="matched" (workflow "Zb_Zc_ratio_metxy_jermatched"): the jets that enter the
type-1 MET sum are JER-smeared only if they have a gen jet (Genpt > 0, scaling
method); the gen-unmatched ones (all CorrT1METJet, pileup jets) keep factor 1 there
instead of the random (stochastic) smearing. The analysis jets keep the full
nominal smearing (2026-11-16).
met_xy=True (workflows "Zb_Zc_ratio_metxy", "Zb_Zc_ratio_metxy_nojer"): JME PuppiMET
XY (phi-modulation) correction on top of the type-1 MET, data and MC (MET_XY;
2022 / 2022EE only). met_phi_nm1 (MET phi before / after XY) and recoil (u_par + qT,
u_perp vs pT(ll)) histograms are filled in every AK4 run (2026-11-16).

The DY pT(ll)-binned samples (PTLL-X) are inclusive above X, so each one is
restricted to its own LHE pT(ll) slice (STITCH below) and the inclusive sample
covers pT(ll) < 100. sumw is over the full sample, before the slice cut.

stage_* histograms: Z pT, LHE pT(ll), lepton pT/eta and MET for all Z events
before the MET and jet cuts, split by which of the two cuts they pass (STAGES),
to tell generator-level Z pT mismodelling from jet/MET effects.

DY MC Z pT weights (zpt_reweight=True; off by default since 2026-11-05, not a
POG correction): per campaign, in bins of reco
pT(ll), from Z->mumu data/MC before the MET and jet cuts, normalised so that the
total DY yield is unchanged (data/ZbZc/zpt_weights_run3.json, made by
derive_zbzc_zpt_weights.py from an unweighted run). Applied to both channels.
zpt_file=ZPT_WEIGHTS_ZJET (workflow "Zb_Zc_ratio_full_v2", 2026-11-29, Summer22 only):
weights derived where they are used, Z->mumu after all cuts (MET < 50 and >= 1 jet),
from the full run (derive_zbzc_zpt_weights_zjet.py), DY yield after all cuts unchanged.

syst_sf=True (workflow "Zb_Zc_ratio_full", 2026-11-29): MC SF up/down variations
(SYST_NAMES: pileup, lepton ID/iso/reco, trigger, Z pT weight, b/c/light tag SFs),
weight-only, on the sys_* histograms (jet pT / eta, Z pT, leading-lepton pT, MET)
with the axes channel x flav x tag x syst. No JES/JER shape variations.

jme_fwd (workflows "Zb_Zc_ratio_v2_jmejer" / "Zb_Zc_ratio_v2_jmefull", 2026-12-06): the JetMET
forward-jet mitigations for 2022-2024 (A. Benecke, JetMET performance in Run 3, 4 Dec 2025,
slide 14; src/BTVNanoCommissioning/20251204_JetMET_PerformanceRun3.pdf):
  "jer":  JER smearing only for gen-matched jets (genJetIdx >= 0) in 2.5 <= |eta| < 3.0; the
          gen-unmatched jets there (and all CorrT1METJet there) get JER factor 1. Applied to the
          analysis jets and to the jets of the type-1 MET (MC only; data have no JER).
  "full": "jer" + jets with pT < 50 GeV (after JEC, and JER in MC) in 2.5 <= |eta| < 5.0
          (HE 2.5-3 and, for 2022/2023, HF 3-5) are removed: from the Jet collection, and from
          the type-1 PuppiMET entirely (their muon-subtracted raw momentum is added back to the
          raw MET and they get no type-1 term). Data and MC.

tag_eff=True (workflow "Zb_Zc_ratio_v2_jmefull_eff", 2026-12-15): MC b/c-tagging efficiency
maps for the BTV fixed-WP method 1a (btv-wiki PerformanceCalibration/fixedWPSFRecommendations):
eps(pT, |eta|, flav) = N(jets of hadron flavour flav passing the WP) / N(jets of flavour flav),
from the selected jet candidates (pT > 30, |eta| < 2.5, jet ID, lepton cleaning) of events
passing the full event selection (incl. MET < 50) with NO tagging requirement. Histograms
"tageff" (MC weight without any tag SF) and "tageff_raw" (unweighted jet counts), axes
channel x jets ("all" = every selected jet, "lead" = leading jet only) x flav (b, c, l) x
wp ("all" = denominator, then btag<Tagger>_<WP> / ctag<Tagger>_<WP> for all three taggers,
independent of `taggers`) x pT x |eta| (EFF_PT_BINS / EFF_ETA_BINS; pT > 1000 in the last bin).

wsf_maps=<maps JSON> (workflow "Zb_Zc_ratio_v2_jmefull_wsf", 2026-12-15): BTV fixed-WP method 1a with the tag
status of ALL selected jets (as in the Z+b update of 27 Jan 2026). Per tagger and WP two more regions,
"btagAll<Tagger>_<WP>" / "ctagAll<Tagger>_<WP>" = >= 1 selected jet b-tagged / c-tagged, MC weight
w_SF = prod(tagged jets) SF x prod(untagged jets) (1 - SF eps) / (1 - eps) over all selected jets, b-tag and c-tag
separately (BTV: their SFs must not be combined). SF as in tag_regions (TAG_SFS); eps(pT, |eta|, hadron flavour) from
the maps of the sample's process group (wsf_group: DY / top / VV), low-statistics cells replaced (load_wsf_maps).
Data: the same masks, weight 1. Histograms keep the LEADING jet's flavour and kinematics in these regions too.
tagB/tagC/tagL variations: w_SF recomputed with that flavour's SFs up / down. Closure counters "wsf_closure":
sum of weights of >= 1-tag and 0-tag events with w_SF vs all events (identical if eps describes the MC).
w_SF values (MC, 2026-12-15, for the comparison with the BTV recommendation): "wsf_value" (event weight without tag
SF) and "wsf_value_raw" (unweighted events), axes channel x region x sel (pass = >= 1 tag, fail = 0 tag) x evflav
(any b > any c > light among the selected jets) x njet (selected jets, 6 = >= 6) x w (w_SF, nominal SFs);
"wsf_jetfac" (unweighted jets): region x status (tagged: SF; untagged: (1 - SF eps) / (1 - eps) BEFORE the
clipping at 0) x hflav x factor.
"""

import json
import threading
import os

import numpy as np
import awkward as ak
import correctionlib
import hist
from coffea import processor
from coffea.analysis_tools import PackedSelection, Weights
from BTVNanoCommissioning.helpers.func import update, dump_lumi
from BTVNanoCommissioning.helpers.update_branch import missing_branch
from BTVNanoCommissioning.utils.correction import (
    _cvmfs_dir,
    load_lumi,
    load_SF,
    reweighting,
    common_shifts,
    puwei,
    muSFs,
    eleSFs,
)
from BTVNanoCommissioning.utils.selection import (
    ele_ip_mask,
    lep_kin,
    ele_EE_EB_removal,
    ele_ID,
    mu_iso,
    jet_id,
    MET_filters,
)

FLAVOURS = {
    "AK4": ["b", "c", "l", "data"],
    "AK8": ["bb", "b", "cc", "c", "l", "data"],
}
PARTON_FLAVOURS = ["b", "c", "uds", "g", "none", "data"]
CHANNELS = ["Zee", "Zmm"]
# stage_* histograms: Z events (trigger, leptons, OS, Z mass) split by which of
# the MET < 50 and >= 1 jet cuts they pass
STAGES = ["none", "MET", "jet", "MET+jet"]
# AK4 taggers: name -> (NanoAOD Jet branch prefix, BTV correction prefix)
TAGGERS = {
    "PNet": ("btagPNet", "particleNet"),
    "DeepJet": ("btagDeepFlav", "deepJet"),
    "RobustParT": ("btagRobustParTAK4", "robustParticleTransformer"),
}
# AK4 leading-jet tag regions (filled independently, may overlap)
# BTV fixed-WP SFs: (correction set, correction ({} = BTV tagger prefix), hadron
# flavours, max |eta|, max pT); same ranges for all three taggers (Summer22 files)
TAG_SFS = {
    "btag": [
        ("btag", "{}_comb", (4, 5), 2.5, 1000.0),
        ("btag", "{}_light", (0,), 2.5, 1000.0),
    ],
    "ctag": [
        ("ctag", "{}_wc", (4,), 2.4, 200.0),
        ("ctag", "{}_tnp", (5,), 2.4, 300.0),
        ("ctag", "{}_light", (0,), 2.5, 1000.0),
    ],
}


def tag_name(kind, tagger, wp):
    """Region name: PNet keeps the original "btag_L"; others "btagDeepJet_L"."""
    return f"{kind}_{wp}" if tagger == "PNet" else f"{kind}{tagger}_{wp}"


# tag_eff: binning of the MC tagging efficiency maps. pT: BTV recommendation
# [20, 30, 50, 70, 100, 140, 200, 300, 600, 1000] from our jet threshold (30 GeV) on;
# |eta|: as in the Z+b update of 27 Jan 2026 (5 bins up to the jet cut 2.5)
EFF_PT_BINS = [30, 50, 70, 100, 140, 200, 300, 600, 1000]
EFF_ETA_BINS = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
EFF_WPS = ["L", "M", "T"]

# wsf_maps: BTV method 1a over all selected jets. Regions "<kind>All<Tagger>_<WP>" = >= 1 selected
# jet tagged at that WP; MC weight w_SF = prod(tagged) SF x prod(untagged) (1 - SF eps) / (1 - eps).
WSF_MIN_RAW = 10  # map cells with fewer MC jets in the denominator are replaced (see load_wsf_maps)
WSF_FLAV = {5: "b", 4: "c", 0: "l"}


def wsf_name(kind, tagger, wp):
    return f"{kind}All{tagger}_{wp}"


def wsf_group(dataset):
    """Process group of the efficiency maps (make_zbzc_tageff.py) for a dataset; data -> None."""
    if dataset.startswith("DYto2L"):
        return "DY"
    if dataset.startswith(("TTto", "TW", "TbarW", "TBbar", "TbarB")):
        return "top"
    if dataset.split("_")[0] in ("WW", "WZ", "ZZ"):
        return "VV"
    if dataset.startswith(("Muon", "SingleMuon", "EGamma")):
        return None
    return "all"


def load_wsf_maps(path):
    """
    {(group, wp, flav): eps[pt bin, |eta| bin]} from make_zbzc_tageff.py's tageff_<campaign>.json
    ("all" selected jets, nominal estimator "eff" = sample-weighted counts), + (edges_pt, edges_eta).
    Empty cells or cells with < WSF_MIN_RAW MC jets: taken from the "all" MC map of the same cell,
    else from the nearest filled pT bin of the same |eta| row. eps clipped to [1e-4, 1 - 1e-4].
    """
    with open(path) as f:
        J = json.load(f)
    maps = {}
    for g in ["all"] + [g for g in J["maps"] if g != "all"]:
        for wp, fd in J["maps"][g]["all"].items():
            for fl, m in fd.items():
                e = np.array([[np.nan if v is None else v for v in row] for row in m["eff"]], dtype=float)
                e[np.array(m["n_raw_den"], dtype=float) < WSF_MIN_RAW] = np.nan
                if g != "all":
                    a = maps[("all", wp, fl)]
                    e = np.where(np.isfinite(e), e, a)
                for j in range(e.shape[1]):
                    good = np.flatnonzero(np.isfinite(e[:, j]))
                    if len(good) == 0:
                        e[:, j] = np.nanmean(e) if np.isfinite(e).any() else 0.5
                        continue
                    for i in np.flatnonzero(~np.isfinite(e[:, j])):
                        e[i, j] = e[good[np.argmin(np.abs(good - i))], j]
                maps[(g, wp, fl)] = np.clip(e, 1e-4, 1 - 1e-4)
    return {"maps": maps, "pt": np.array(J["pt_edges"]), "eta": np.array(J["abseta_edges"]), "path": path}


# syst_sf=True: MC SF up/down variations (weight-only), filled on the sys_* histograms
# (axis "syst"). pu: pileup; muID / muIso / eleID / eleReco: lepton SFs, both Z leptons
# varied together; trig: single-lepton trigger SF (Zee: EGM data efficiency up/down
# in the two-electron formula; Zmm: relative MUO systup/systdown of the leading-muon
# SF on the pair SF); zpt: DY Z pT weight doubled (Up: w^2) / removed (Down: 1);
# tagB / tagC / tagL: BTV fixed-WP tag SF of b / c / light leading jets (b-tag region:
# <t>_comb for b and c, <t>_light; c-tag region: <t>_tnp for b, <t>_wc for c with stat
# and syst added in quadrature, <t>_light). Data: "nominal" only.
SF_SYSTS = ["pu", "muID", "muIso", "eleID", "eleReco", "trig", "zpt", "tagB", "tagC", "tagL"]
SYST_NAMES = ["nominal"] + [f"{s}{v}" for s in SF_SYSTS for v in ("Up", "Down")]
# framework Weights names (MUO_cfg / EGM_cfg keys) -> our names
LEP_SYST = {"mu_ID": "muID", "mu_Iso": "muIso", "ele_ID": "eleID", "ele_Reco": "eleReco"}
TAG_FLAV_SYST = {5: "tagB", 4: "tagC", 0: "tagL"}


# Zmm muon-selection study (mu_variants=True): each variant changes one setting
# w.r.t. the nominal; settings: trig (pair | lead | none: trigger SF), lead /
# sub (leading / other muon pT threshold), eta (max |eta|), match (leading muon
# matched to an IsoMu24 trigger object), ss (muon scale/smearing applied), idiso
# (ID + iso SFs), pu (pileup weight); cut study (2026-11-15, one cut changed at
# a time, values within the POG SF ranges): zlo / zhi (m(mumu) window), met (MET
# upper cut, None = no cut), jpt / jeta (AK4 jet pT / |eta|), jid ("lepveto" =
# tight lepton veto, "tight" = tight ID without the muEF / chEmEF < 0.8 cuts),
# tau (loose hadronic tau veto, tau_veto_mask)
MU_NOMINAL = dict(trig="pair", lead=35.0, sub=26.0, eta=2.4, match=False, ss=True, idiso=True, pu=True,
                  zlo=71.0, zhi=111.0, met=50.0, jpt=30.0, jeta=2.5, jid="lepveto", tau=False)
MU_VARIANTS = {
    "nominal": {},
    "prev": dict(trig="lead", sub=25.0),  # analysis until 2026-11-08
    "trigLead": dict(trig="lead"),
    "sub25": dict(sub=25.0),
    "lead26": dict(lead=26.0),
    "eta21": dict(eta=2.1),
    "trigMatch": dict(trig="lead", match=True),
    "noSS": dict(ss=False),
    "noTrigSF": dict(trig="none"),
    "noIDIsoSF": dict(idiso=False),
    "noPU": dict(pu=False),
    # cut study 2026-11-15 (muons only; electrons untouched)
    "sub30": dict(sub=30.0),
    "lead30": dict(lead=30.0),
    "mass76": dict(zlo=76.0, zhi=106.0),
    "mass81": dict(zlo=81.0, zhi=101.0),
    "met40": dict(met=40.0),
    "met60": dict(met=60.0),
    "noMET": dict(met=None),
    "jpt25": dict(jpt=25.0),
    "jpt40": dict(jpt=40.0),
    "jeta24": dict(jeta=2.4),
    "jidTight": dict(jid="tight"),
    "tauVeto": dict(tau=True),
}
# loose hadronic tau veto (advisor 2026-11-08, item 3): DeepTau2018v2p5, TAU POG
# Run 3 style loose selection; NanoAOD id codes VSjet/VSe 1..8 = VVVLoose..VVTight,
# VSmu 1..4 = VLoose..Tight
TAU_VETO = dict(pt=20.0, eta=2.5, dz=0.2, dms=(0, 1, 10, 11), vsjet=4, vse=2, vsmu=1, dr=0.4)
# MET study (2026-11-15): Delta phi between MET and other objects, per MET bin
DPHI_OBJS = ["j1", "jmin", "z", "lep0", "lep1"]
METBINS = ["0-50", "50-100", "100+"]
STAGE_DPHI_OBJS = ["z", "jany"]
# Delta phi(MET, jany) regions for stage_jany: MET along / sideways / opposite the jet
DPHI_REGIONS = ["<0.6", "0.6-2.5", ">2.5"]
# JME PuppiMET XY corrections (met_xy=True): {campaign: (cvmfs dir, epoch)}
MET_XY = {
    "Summer22": ("Run3-22CDSep23-Summer22-NanoAODv12", "2022"),
    "Summer22EE": ("Run3-22EFGSep23-Summer22EE-NanoAODv12", "2022EE"),
}
# recoil u = -(MET + pT(ll)): u_par + qT and u_perp (w.r.t. the Z direction) in pT(ll) bins,
# for Z events before the MET/jet cuts ("Z") and with every cut but MET ("Z+jet")
RECOIL_SEL = ["Z", "Z+jet"]
RECOIL_COMP = ["upar_qt", "uperp"]
RECOIL_ZPT = [0, 10, 20, 30, 50, 75, 100, 150, 1000]
# MET > 50 study Phase 2 (met_variants=True, MC): extra type-1 PuppiMET versions built from the same
# type-1 jets as the framework MET; only the JER factor of some jets in the MET sum is set to 1.
# Jet classes use the full-jet JEC pT (before JER) and the jet |eta|. "all" must reproduce the
# framework MET (check stored in metvar_check). The analysis jets are always smeared as nominal.
MET_VARIANTS = {
    "all": "JER in the MET for every jet (= nominal, run A)",
    "noJERfwd": "no JER in the MET for 2.5 <= |eta| < 3.139",
    "noJERhighSF": "no JER in the MET for 2.65 <= |eta| < 2.964 (JER SF 1.60 / 1.64)",
    "noJERsoftfwd": "no JER in the MET for JEC pT < 30 and 2.5 <= |eta| < 3.139",
    "noJERsoft": "no JER in the MET for JEC pT < 30",
    "noJERcorrT1": "no JER in the MET for the CorrT1METJet jets",
    "noJER": "no JER in the MET at all",
}


def met_bin(met):
    return np.select([met < 50, met < 100], METBINS[:2], default=METBINS[2])


def dphi_region(d):
    return np.select([d < 0.6, d < 2.5], DPHI_REGIONS[:2], default=DPHI_REGIONS[2])


def dphi(a_phi, b_phi):
    d = np.abs(np.asarray(a_phi) - np.asarray(b_phi))
    return np.where(d > np.pi, 2 * np.pi - d, d)


def tau_veto_mask(events, *cleaning):
    """True for events with a loose hadronic tau (TAU_VETO) that is dR > 0.4
    away from every object in `cleaning` (the leptons used for jet cleaning)."""
    c = TAU_VETO
    tau = events.Tau
    good = (
        (tau.pt > c["pt"]) & (abs(tau.eta) < c["eta"]) & (abs(tau.dz) < c["dz"])
        & (tau.idDeepTau2018v2p5VSjet >= c["vsjet"])
        & (tau.idDeepTau2018v2p5VSe >= c["vse"])
        & (tau.idDeepTau2018v2p5VSmu >= c["vsmu"])
    )
    dm = ak.zeros_like(tau.pt, dtype=bool)
    for m in c["dms"]:
        dm = dm | (tau.decayMode == m)
    tau = tau[good & dm]
    for objs in cleaning:
        tau = tau[ak.all(tau.metric_table(objs) > c["dr"], axis=2)]
    return ak.to_numpy(ak.num(tau) > 0)
MU_STAGES = ["Z", "final"]
ZPT_WEIGHTS = os.path.join(
    os.path.dirname(__file__), "..", "data", "ZbZc", "zpt_weights_run3.json"
)
ZPT_WEIGHTS_ZJET = os.path.join(
    os.path.dirname(__file__), "..", "data", "ZbZc", "zpt_weights_run3_zjet.json"
)
# MC tagging-efficiency maps for the method 1a weight (export_zbzc_tageff_maps.py): full-statistics maps and the
# 20-file test maps
TAGEFF_MAPS = os.path.join(os.path.dirname(__file__), "..", "data", "ZbZc", "tageff_maps_Summer22.json")
TAGEFF_MAPS_20F = os.path.join(os.path.dirname(__file__), "..", "data", "ZbZc", "tageff_maps_Summer22_20files.json")


# jme_fwd (2026-12-06): thread-safe replacement of correction.get_JER / calc_T1_MET. The module functions
# are replaced ONCE by dispatchers that call the original unless the current thread has set a wrapper
# (_JME_TL.get_JER / _JME_TL.calc_T1_MET, called as wrapper(original, *args)). Threads without a wrapper
# (every other workflow) get exactly the original function.
_JME_TL = threading.local()


def _jme_dispatch_install():
    import BTVNanoCommissioning.utils.correction as corr

    if getattr(corr, "_zbzc_jme_dispatch", False):
        return
    with _JME_LOCK:
        if getattr(corr, "_zbzc_jme_dispatch", False):
            return
        orig_jer, orig_t1 = corr.get_JER, corr.calc_T1_MET

        def get_jer(*a, **k):
            w = getattr(_JME_TL, "get_JER", None)
            return w(orig_jer, *a, **k) if w else orig_jer(*a, **k)

        def calc_t1(*a, **k):
            w = getattr(_JME_TL, "calc_T1_MET", None)
            return w(orig_t1, *a, **k) if w else orig_t1(*a, **k)

        corr.get_JER, corr.calc_T1_MET = get_jer, calc_t1
        corr._zbzc_jme_dispatch = True


_JME_LOCK = threading.Lock()


class NanoProcessor(processor.ProcessorABC):
    trigger_config = {
        c: {"eleTrig": ["Ele30_WPTight_Gsf"], "muonTrig": ["IsoMu24"]}
        for c in ["Summer22", "Summer22EE", "Summer23", "Summer23BPix"]
    }
    # (dataset-name substring, LHE pT(ll) lower edge, upper edge); first match wins
    STITCH = [
        ("_PTLL-600_", 600.0, np.inf),
        ("_PTLL-400_", 400.0, 600.0),
        ("_PTLL-200_", 200.0, 400.0),
        ("_PTLL-100_", 100.0, 200.0),
        ("DYto2L-2Jets_MLL-50_TuneCP5", 0.0, 100.0),
    ]

    def __init__(
        self,
        year="2022",
        campaign="Summer22",
        name="",
        isSyst=False,
        isArray=False,
        noHist=False,
        chunksize=75000,
        jet="AK4",
        zpt_reweight=False,
        zpt_file=None,
        njet_exact=None,
        tag_wps=("L", "M", "T"),
        taggers=("PNet", "DeepJet", "RobustParT"),
        mu_trig_sf="pair",
        mu_pt_min=26.0,
        mu_eta_max=2.4,
        tau_veto=False,
        mu_variants=True,
        jer_smear=True,
        met_xy=False,
        jer_met="all",
        met_variants=False,
        syst_sf=False,
        jme_fwd=None,
        tag_eff=False,
        wsf_maps=None,
    ):
        if campaign not in self.trigger_config:
            raise KeyError(
                f"Zb_Zc_ratio: campaign {campaign} not configured "
                f"(have {list(self.trigger_config)})"
            )
        if jet not in FLAVOURS:
            raise KeyError(f"Zb_Zc_ratio: jet must be one of {list(FLAVOURS)}")
        self._year = year
        self._campaign = campaign
        self.jet = jet
        self.name = name
        self.isSyst = isSyst
        self.isArray = isArray
        self.noHist = noHist
        self.chunksize = chunksize
        # njet_exact=N: jet requirement is exactly N selected jets (Zb_Zc_ratio_1jet)
        self.njet_exact = njet_exact
        if mu_trig_sf not in ("pair", "lead"):
            raise ValueError(f"mu_trig_sf must be 'pair' or 'lead', not {mu_trig_sf}")
        self.mu_trig_sf = mu_trig_sf
        self.mu_pt_min = float(mu_pt_min)
        # muon |eta| cut of the main selection (2.4 = lep_kin; smaller values for the
        # cut study decks of 2026-11-16)
        self.mu_eta_max = float(mu_eta_max)
        # tau_veto=True: events with a loose hadronic tau (TAU_VETO) are removed in both
        # channels (selection step "tauveto" after the Z mass window)
        self.tau_veto = bool(tau_veto)
        self.mu_variants = bool(mu_variants)
        # jer_smear=False (workflow Zb_Zc_ratio_nojer): MC jets and type-1 MET without
        # JER smearing (JER factor 1 in correction.JME_shifts); data unchanged
        self.jer_smear = bool(jer_smear)
        # jer_met="matched": no stochastic JER smearing in the type-1 MET jets
        # (common_shifts_jermatched); "all" = nominal
        if jer_met not in ("all", "matched"):
            raise ValueError(f"jer_met must be 'all' or 'matched', not {jer_met}")
        self.jer_met = jer_met
        # met_variants=True: MET_VARIANTS filled side by side (MC; data = nominal MET)
        self.met_variants = bool(met_variants)
        # syst_sf=True: SF up/down variations on the sys_* histograms (SYST_NAMES)
        self.syst_sf = bool(syst_sf)
        # jme_fwd: JetMET forward-jet mitigations (None / "jer" / "full", see the docstring)
        if jme_fwd not in (None, "jer", "full"):
            raise ValueError(f"jme_fwd must be None, 'jer' or 'full', not {jme_fwd}")
        if jme_fwd and (not jer_smear or jer_met != "all" or met_variants):
            raise ValueError("jme_fwd cannot be combined with jer_smear=False, jer_met or met_variants")
        self.jme_fwd = jme_fwd
        # met_xy=True: JME PuppiMET XY correction (data and MC) on the type-1 MET
        self.met_xy = None
        if met_xy:
            if campaign not in MET_XY:
                raise KeyError(f"Zb_Zc_ratio: no MET XY correction for {campaign}")
            d, epoch = MET_XY[campaign]
            f = f"/cvmfs/cms-griddata.cern.ch/cat/metadata/JME/{d}/latest/met_xyCorrections_2022_2022.json.gz"
            self.met_xy = (correctionlib.CorrectionSet.from_file(f)["met_xy_corrections"], epoch)
        # common_shifts: only JME-recipe jets (pT > 15, tight ID, EM fraction < 0.9,
        # no PF muon within 0.2) in a vetoed region drop the event
        self.jetveto_jme = True
        self.lumiMask = load_lumi(self._campaign)
        self.SF_map = load_SF(self._year, self._campaign)
        # DY MC: Z pT shape weights from Z->mumu (derive_zbzc_zpt_weights.py)
        self.zpt_weights = None
        if zpt_reweight:
            with open(zpt_file or ZPT_WEIGHTS) as f:
                w = json.load(f)[campaign]
            self.zpt_weights = (np.array(w["edges"], dtype=float), np.array(w["weights"]))
        # AK4 b/c tagging: PNet working points and fixed-WP SFs (BTV, cvmfs)
        if jet == "AK4":
            btv = f"/cvmfs/cms-griddata.cern.ch/cat/metadata/BTV/{_cvmfs_dir(campaign, 'BTV')}/latest"
            self.btv = {
                k: correctionlib.CorrectionSet.from_file(f"{btv}/{k}ging.json.gz")
                for k in ("btag", "ctag")
            }
            for t in taggers:
                if t not in TAGGERS:
                    raise KeyError(f"Zb_Zc_ratio: tagger {t} not in {list(TAGGERS)}")
            self.taggers = tuple(taggers)
            self.tag_wps = tuple(tag_wps)
            # {region: (kind, tagger, WP, cuts)}; cuts = (B,) for b-tag, (CvL, CvB) for c-tag
            self.tag_defs = {}
            for t in self.taggers:
                wpv = TAGGERS[t][1] + "_wp_values"
                for wp in self.tag_wps:
                    self.tag_defs[tag_name("btag", t, wp)] = (
                        "btag", t, wp, (self.btv["btag"][wpv].evaluate(wp),)
                    )
                    self.tag_defs[tag_name("ctag", t, wp)] = (
                        "ctag", t, wp,
                        tuple(self.btv["ctag"][wpv].evaluate(wp, a) for a in ("CvL", "CvB")),
                    )
            # PNet first, in the order of the earlier runs (btag_L, ctag_L, btag_M, ...)
            self.tags = ["incl"] + [
                tag_name(k, t, wp) for t in self.taggers for wp in self.tag_wps for k in ("btag", "ctag")
            ]
        # tag_eff: MC tagging efficiency maps for all three taggers and L/M/T
        # {wp name: (kind, tagger, cuts)}, wp name always "btag<Tagger>_<WP>" (also PNet)
        self.tag_eff = bool(tag_eff) and jet == "AK4"
        if tag_eff and jet != "AK4":
            raise ValueError("tag_eff needs AK4 jets")
        self.eff_defs = {}
        if self.tag_eff:
            for t in TAGGERS:
                wpv = TAGGERS[t][1] + "_wp_values"
                for wp in EFF_WPS:
                    self.eff_defs[f"btag{t}_{wp}"] = ("btag", t, (self.btv["btag"][wpv].evaluate(wp),))
                    self.eff_defs[f"ctag{t}_{wp}"] = (
                        "ctag", t,
                        tuple(self.btv["ctag"][wpv].evaluate(wp, a) for a in ("CvL", "CvB")),
                    )
        # wsf_maps: BTV method 1a event weight over ALL selected jets (see the module docstring)
        self.wsf = None
        if wsf_maps:
            if jet != "AK4":
                raise ValueError("wsf_maps needs AK4 jets")
            self.wsf = load_wsf_maps(wsf_maps)
            self.wsf_defs = {}
            for t in self.taggers:
                for wp in self.tag_wps:
                    for k in ("btag", "ctag"):
                        self.wsf_defs[wsf_name(k, t, wp)] = self.tag_defs[tag_name(k, t, wp)]
            self.tags = self.tags + list(self.wsf_defs)

    def zpt_weight(self, zpt):
        """Z pT shape weight of DY MC events (reco pT(ll); last bin open)."""
        edges, w = self.zpt_weights
        idx = np.clip(np.searchsorted(edges, zpt, side="right") - 1, 0, len(w) - 1)
        return w[idx]

    def make_hists(self):
        ch = hist.axis.StrCategory(CHANNELS, name="channel")
        fl = [hist.axis.StrCategory(FLAVOURS[self.jet], name="flav")]
        if self.jet == "AK4":
            fl.append(hist.axis.StrCategory(PARTON_FLAVOURS, name="pflav"))

        tag = [hist.axis.StrCategory(self.tags, name="tag")] if self.jet == "AK4" else []

        def h(*axes, tagged=True):
            # tagged: with the AK4 tag-region axis (all but the stage_* histograms)
            return hist.Hist(
                ch, *fl, *(tag if tagged else []), *axes, storage=hist.storage.Weight()
            )

        Reg = hist.axis.Regular
        if self.jet == "AK4":
            hists = {
                "jet_pt": h(Reg(50, 30, 530, name="pt", label="AK4 jet $p_T$ [GeV]")),
                "jet_eta": h(Reg(25, -2.5, 2.5, name="eta", label=r"AK4 jet $\eta$")),
                "jet_PNetB": h(Reg(50, 0, 1, name="score", label="PNet B")),
                "jet_PNetCvL": h(Reg(50, 0, 1, name="score", label="PNet CvL")),
                "jet_PNetCvB": h(Reg(50, 0, 1, name="score", label="PNet CvB")),
                "jet_CvL_CvB": h(
                    Reg(25, 0, 1, name="cvl", label="PNet CvL"),
                    Reg(25, 0, 1, name="cvb", label="PNet CvB"),
                ),
                "n_jet": h(hist.axis.Integer(0, 10, name="n", label="N AK4 jets")),
                "jet_phi": h(Reg(32, -np.pi, np.pi, name="phi", label=r"AK4 jet $\phi$")),
                # subleading jet and the two leading jets, events with >= 2 jets
                "jet1_pt": h(Reg(50, 30, 530, name="pt", label="Subleading AK4 jet $p_T$ [GeV]")),
                "jet1_eta": h(Reg(25, -2.5, 2.5, name="eta", label=r"Subleading AK4 jet $\eta$")),
                "dR_jj": h(Reg(30, 0, 6, name="dr", label=r"$\Delta R(j_1, j_2)$")),
                "dphi_jj": h(Reg(32, 0, np.pi, name="dphi", label=r"$\Delta\phi(j_1, j_2)$")),
                "m_jj": h(Reg(50, 0, 1000, name="mass", label="$m_{jj}$ [GeV]")),
            }
            # B / CvL / CvB of the other taggers (PNet ones above keep their names)
            for t in self.taggers:
                if t == "PNet":
                    continue
                for s in ("B", "CvL", "CvB"):
                    hists[f"jet_{t}{s}"] = h(Reg(50, 0, 1, name="score", label=f"{t} {s}"))
        else:
            hists = {
                "fj_pt": h(Reg(50, 200, 1200, name="pt", label="AK8 jet $p_T$ [GeV]")),
                "fj_eta": h(Reg(25, -2.5, 2.5, name="eta", label=r"AK8 jet $\eta$")),
                "fj_msd": h(Reg(52, 40, 300, name="mass", label="AK8 jet $m_{SD}$ [GeV]")),
                "fj_mreg": h(Reg(60, 0, 300, name="mass", label="AK8 jet PNet regressed mass [GeV]")),
                "fj_Xbb": h(Reg(50, 0, 1, name="score", label="PNet XbbVsQCD")),
                "fj_Xcc": h(Reg(50, 0, 1, name="score", label="PNet XccVsQCD")),
                "fj_Xbb_Xcc": h(
                    Reg(25, 0, 1, name="xbb", label="PNet XbbVsQCD"),
                    Reg(25, 0, 1, name="xcc", label="PNet XccVsQCD"),
                ),
                "fj_tau21": h(Reg(25, 0, 1, name="tau21", label=r"AK8 jet $\tau_{21}$")),
                "n_fj": h(hist.axis.Integer(0, 6, name="n", label="N AK8 jets")),
            }
        # Z events before the MET and jet cuts (data/MC slope study)
        st = hist.axis.StrCategory(STAGES, name="stage")
        V = hist.axis.Variable
        ptll_bins = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 600, 1000]
        hists.update(
            {
                "stage_z_pt": h(st, V(ptll_bins, name="pt", label="$p_T^{\\ell\\ell}$ [GeV]"), tagged=False),
                "stage_lhe_vpt": h(st, V(ptll_bins, name="pt", label="LHE $p_T^{\\ell\\ell}$ [GeV]"), tagged=False),
                "stage_lep0_pt": h(st, V([35, 40, 45, 50, 55, 60, 70, 80, 100, 125, 150, 200, 300, 500, 1000], name="pt", label="Leading lepton $p_T$ [GeV]"), tagged=False),
                "stage_lep1_pt": h(st, V([25, 30, 35, 40, 45, 50, 60, 70, 80, 100, 150, 200, 500], name="pt", label="Subleading lepton $p_T$ [GeV]"), tagged=False),
                "stage_lep0_eta": h(st, Reg(25, -2.5, 2.5, name="eta", label="Leading lepton $\\eta$"), tagged=False),
                "stage_met_pt": h(st, Reg(40, 0, 200, name="pt", label="PUPPI $p_T^{miss}$ [GeV]"), tagged=False),
            }
        )
        hists.update(
            {
                "z_mass": h(Reg(40, 71, 111, name="mass", label="$m_{\\ell\\ell}$ [GeV]")),
                "z_pt": h(Reg(100, 0, 1000, name="pt", label="$p_T^{\\ell\\ell}$ [GeV]")),
                "lep0_pt": h(Reg(100, 0, 1000, name="pt", label="Leading lepton $p_T$ [GeV]")),
                "lep1_pt": h(Reg(50, 0, 500, name="pt", label="Subleading lepton $p_T$ [GeV]")),
                "lhe_vpt": h(Reg(150, 0, 1500, name="pt", label="LHE $p_T^{\\ell\\ell}$ [GeV]")),
                "z_eta": h(Reg(50, -5, 5, name="eta", label="$\\eta^{\\ell\\ell}$")),
                "lep0_eta": h(Reg(25, -2.5, 2.5, name="eta", label="Leading lepton $\\eta$")),
                "lep1_eta": h(Reg(25, -2.5, 2.5, name="eta", label="Subleading lepton $\\eta$")),
                "lep0_phi": h(Reg(32, -np.pi, np.pi, name="phi", label="Leading lepton $\\phi$")),
                "lep1_phi": h(Reg(32, -np.pi, np.pi, name="phi", label="Subleading lepton $\\phi$")),
                # both Z leptons, e.g. to locate the 2023D BPix hole
                "lep_eta_phi": h(
                    Reg(25, -2.5, 2.5, name="eta", label="Lepton $\\eta$"),
                    Reg(32, -np.pi, np.pi, name="phi", label="Lepton $\\phi$"),
                ),
                # same map in 10 x 10 bins, split by jet multiplicity (1, 2, >= 3 in
                # the overflow) to check the hot cells in the Z + 1 jet sub-sample
                "lep_eta_phi_nj": h(
                    hist.axis.Integer(1, 3, name="nj", label="N AK4 jets", underflow=False),
                    Reg(10, -2.5, 2.5, name="eta", label="Lepton $\\eta$"),
                    Reg(10, -np.pi, np.pi, name="phi", label="Lepton $\\phi$"),
                ),
                "dR_ll": h(Reg(30, 0, 6, name="dr", label="$\\Delta R(\\ell_1, \\ell_2)$")),
                "dphi_ll": h(Reg(32, 0, np.pi, name="dphi", label="$\\Delta\\phi(\\ell_1, \\ell_2)$")),
                # Z vs leading jet
                "dphi_zj": h(Reg(32, 0, np.pi, name="dphi", label="$\\Delta\\phi(Z, j_1)$")),
                "dR_zj": h(Reg(30, 0, 6, name="dr", label="$\\Delta R(Z, j_1)$")),
                "dR_lj_min": h(Reg(30, 0, 6, name="dr", label="min $\\Delta R(\\ell, j_1)$")),
                "pt_balance": h(Reg(40, 0, 4, name="ratio", label="$p_T^{j_1} / p_T^{\\ell\\ell}$")),
                "met_pt": h(Reg(25, 0, 50, name="pt", label="PUPPI $p_T^{miss}$ [GeV]")),
                # every cut except MET < 50
                "met_pt_nm1": h(Reg(40, 0, 200, name="pt", label="PUPPI $p_T^{miss}$ [GeV] (no MET cut)")),
                "npv": h(hist.axis.Integer(0, 80, name="n", label="N good primary vertices")),
                # MC only, selected events, no tag / flavour axes
                "pu_ntrue_npv": hist.Hist(
                    ch,
                    Reg(100, 0, 100, name="ntrue", label="Pileup nTrueInt"),
                    hist.axis.Integer(0, 80, name="npv", label="N good primary vertices"),
                    storage=hist.storage.Weight(),
                ),
            }
        )
        if self.mu_variants:
            mv = [
                hist.axis.StrCategory(list(MU_VARIANTS), name="variant"),
                hist.axis.StrCategory(MU_STAGES, name="stage"),
            ]

            def hm(axis):
                return hist.Hist(*mv, axis, storage=hist.storage.Weight())

            hists.update(
                {
                    "muvar_z_pt": hm(V(ptll_bins, name="pt", label="$p_T^{\\mu\\mu}$ [GeV]")),
                    "muvar_lep0_pt": hm(V([26, 30, 35, 40, 45, 50, 55, 60, 70, 80, 100, 125, 150, 200, 300, 500, 1000], name="pt", label="Leading muon $p_T$ [GeV]")),
                    "muvar_lep1_pt": hm(V([25, 26, 30, 35, 40, 45, 50, 60, 70, 80, 100, 150, 200, 500], name="pt", label="Subleading muon $p_T$ [GeV]")),
                    "muvar_lep0_eta": hm(Reg(24, -2.4, 2.4, name="eta", label="Leading muon $\\eta$")),
                    "muvar_lep1_eta": hm(Reg(24, -2.4, 2.4, name="eta", label="Subleading muon $\\eta$")),
                    "muvar_z_mass": hm(Reg(40, 71, 111, name="mass", label="$m_{\\mu\\mu}$ [GeV]")),
                    "muvar_n_jet": hm(hist.axis.Integer(0, 6, name="n", label="N AK4 jets")),
                    "muvar_jet_pt": hm(V([25, 30, 40, 50, 60, 70, 80, 100, 125, 150, 200, 300, 500, 1000], name="pt", label="Leading AK4 jet $p_T$ [GeV]")),
                    "muvar_jet_eta": hm(Reg(25, -2.5, 2.5, name="eta", label="Leading AK4 jet $\\eta$")),
                    "muvar_met_pt": hm(Reg(40, 0, 200, name="pt", label="PUPPI $p_T^{miss}$ [GeV]")),
                }
            )
        if self.jet == "AK4":
            # MET study: Delta phi(MET, object) per MET bin. dphi_met: events with
            # every cut except MET < 50 (inclusive, no tag axis); stage_dphi_met: Z
            # events before the MET and jet cuts (stage axis), objects Z and the
            # leading lepton-cleaned jet with pT > 15 at any |eta| ("jany")
            mb = hist.axis.StrCategory(METBINS, name="metbin")
            dp = Reg(16, 0, np.pi, name="dphi", label="$\\Delta\\phi(p_T^{miss}, X)$")
            hists.update(
                {
                    "dphi_met": h(hist.axis.StrCategory(DPHI_OBJS, name="obj"), mb, dp, tagged=False),
                    "stage_dphi_met": h(st, hist.axis.StrCategory(STAGE_DPHI_OBJS, name="obj"), mb, dp, tagged=False),
                    # MET phi before / after the XY correction (every cut but MET), per MET bin
                    "met_phi_nm1": h(
                        hist.axis.StrCategory(["noXY", "XY"], name="xy"), mb,
                        Reg(32, -np.pi, np.pi, name="phi", label="PUPPI $p_T^{miss}$ $\\phi$"), tagged=False,
                    ),
                    # hadronic recoil u = -(MET + pT(ll)) along / across the Z direction
                    "recoil": h(
                        hist.axis.StrCategory(RECOIL_SEL, name="sel"),
                        hist.axis.StrCategory(RECOIL_COMP, name="comp"),
                        V(RECOIL_ZPT, name="zpt", label="$p_T(\\ell\\ell)$ [GeV]"),
                        Reg(50, -100, 100, name="u", label="Recoil [GeV]"), tagged=False,
                    ),
                    **({
                        # MET > 50 study Phase 2: MET (every cut but MET) and recoil per MET version
                        "metvar_nm1": h(hist.axis.StrCategory(list(MET_VARIANTS), name="metvar"),
                                        Reg(40, 0, 200, name="pt", label="PUPPI $p_T^{miss}$ [GeV] (no MET cut)")),
                        "metvar_recoil": h(
                            hist.axis.StrCategory(list(MET_VARIANTS), name="metvar"),
                            hist.axis.StrCategory(RECOIL_SEL, name="sel"),
                            hist.axis.StrCategory(RECOIL_COMP, name="comp"),
                            V(RECOIL_ZPT, name="zpt", label="$p_T(\\ell\\ell)$ [GeV]"),
                            Reg(50, -100, 100, name="u", label="Recoil [GeV]"), tagged=False,
                        ),
                    } if self.met_variants else {}),
                    # the jany jet itself: pT and |eta| per MET bin and Delta phi(MET, jany) region
                    "stage_jany": h(
                        st, mb, hist.axis.StrCategory(DPHI_REGIONS, name="dphireg"),
                        V([15, 20, 25, 30, 40, 50, 70, 100, 150, 1000], name="pt", label="Leading any-$\\eta$ jet $p_T$ [GeV]"),
                        V([0, 1.3, 2.0, 2.5, 2.75, 3.0, 3.2, 4.0, 5.0], name="abseta", label="Leading any-$\\eta$ jet $|\\eta|$"),
                        tagged=False,
                    ),
                }
            )
        if self.syst_sf and self.jet == "AK4":
            sy = hist.axis.StrCategory(SYST_NAMES, name="syst")
            tg = hist.axis.StrCategory(self.tags, name="tag")

            def hs(axis):
                return hist.Hist(ch, fl[0], tg, sy, axis, storage=hist.storage.Weight())

            hists.update({
                "sys_jet_pt": hs(Reg(50, 30, 530, name="pt", label="AK4 jet $p_T$ [GeV]")),
                "sys_jet_eta": hs(Reg(25, -2.5, 2.5, name="eta", label=r"AK4 jet $\eta$")),
                "sys_z_pt": hs(Reg(100, 0, 1000, name="pt", label="$p_T^{\\ell\\ell}$ [GeV]")),
                "sys_lep0_pt": hs(Reg(100, 0, 1000, name="pt", label="Leading lepton $p_T$ [GeV]")),
                "sys_met_pt": hs(Reg(25, 0, 50, name="pt", label="PUPPI $p_T^{miss}$ [GeV]")),
            })
        if self.tag_eff:
            eff_axes = (
                ch,
                hist.axis.StrCategory(["all", "lead"], name="jets"),
                hist.axis.StrCategory(["b", "c", "l"], name="flav"),
                hist.axis.StrCategory(["all"] + list(self.eff_defs), name="wp"),
                V(EFF_PT_BINS, name="pt", label="AK4 jet $p_T$ [GeV]"),
                V(EFF_ETA_BINS, name="abseta", label=r"AK4 jet $|\eta|$"),
            )
            hists["tageff"] = hist.Hist(*eff_axes, storage=hist.storage.Weight())
            hists["tageff_raw"] = hist.Hist(*eff_axes, storage=hist.storage.Double())
        if self.wsf is not None:
            wsf_axes = (
                ch,
                hist.axis.StrCategory(list(self.wsf_defs), name="region"),
                hist.axis.StrCategory(["pass", "fail"], name="sel"),
                hist.axis.StrCategory(["b", "c", "l"], name="evflav"),
                hist.axis.Integer(1, 7, name="njet", label="N selected jets", underflow=False),
                Reg(300, 0, 3, name="w", label="$w_{SF}$"),
            )
            hists["wsf_value"] = hist.Hist(*wsf_axes, storage=hist.storage.Weight())
            hists["wsf_value_raw"] = hist.Hist(*wsf_axes, storage=hist.storage.Double())
            hists["wsf_jetfac"] = hist.Hist(
                ch,
                hist.axis.StrCategory(list(self.wsf_defs), name="region"),
                hist.axis.StrCategory(["tagged", "untagged"], name="status"),
                hist.axis.StrCategory(["b", "c", "l"], name="hflav"),
                Reg(400, -1, 3, name="fac", label="per-jet factor"),
                storage=hist.storage.Double(),
            )
        return hists

    @property
    def accumulator(self):
        return self._accumulator

    def process(self, events):
        events = missing_branch(events)
        sumws = reweighting(events, self.isSyst)
        isRealData = not hasattr(events, "genWeight")
        dataset = events.metadata["dataset"]

        def count(ev):
            # (raw events, sum of genWeight) for the cutflow
            if isRealData:
                return len(ev), float(len(ev))
            return len(ev), float(ak.sum(ev.genWeight))

        pre = {"all": count(events)}
        ## Lumi mask (data) / LHE pT(ll) stitching slice (DY MC)
        req_lumi = np.ones(len(events), dtype="bool")
        if isRealData:
            req_lumi = self.lumiMask(events.run, events.luminosityBlock)
        else:
            for tag, lo, hi in self.STITCH:
                if tag in dataset:
                    vpt = ak.to_numpy(events.LHE.Vpt)
                    req_lumi = (vpt >= lo) & (vpt < hi)
                    break
        events = events[req_lumi]
        pre["lumi_slice"] = count(events)
        events = events[ak.to_numpy(MET_filters(events, self._campaign))]
        pre["met_filters"] = count(events)
        if self.mu_variants and len(events) > 0:
            # muon pT before the scale/smearing correction (muvar "noSS");
            # MUO_shifts keeps the other muon fields
            events["Muon", "pt_raw"] = events.Muon.pt

        ## JEC/JER + type-1 MET, lepton scale/smearing, jet veto map
        if len(events) == 0:
            vetoed_events, shifts = events, [({}, None)]
        elif not self.jer_smear and not isRealData:
            vetoed_events, shifts = self.common_shifts_nojer(events)
        elif self.jer_met == "matched" and not isRealData:
            vetoed_events, shifts = self.common_shifts_jermatched(events)
        elif self.jme_fwd:
            vetoed_events, shifts = self.common_shifts_jmefwd(events, isRealData)
        elif self.met_variants and not isRealData:
            vetoed_events, shifts = self.common_shifts_metvar(events)
        else:
            vetoed_events, shifts = common_shifts(self, events)
        pre["jetveto"] = count(vetoed_events)
        output = processor.accumulate(
            self.process_shift(update(vetoed_events, collections), sumws, name)
            for collections, name in shifts
        )

        out = output[dataset]
        if isRealData:
            # golden-JSON lumisections processed, for brilcalc
            dump_lumi(events, out)
        # prepend the pre-selection steps to the per-channel cutflows
        for key, idx, typ in (("cutflow_raw", 0, int), ("cutflow", 1, float)):
            for c in CHANNELS:
                steps = processor.defaultdict_accumulator(typ)
                for step, n in pre.items():
                    steps[step] = n[idx]
                for step, n in out[key][c].items():
                    steps[step] = n
                out[key][c] = steps
        return output

    def process_shift(self, events, sumws, shift_name):
        isRealData = not hasattr(events, "genWeight")
        dataset = events.metadata["dataset"]
        output = {} if self.noHist else self.make_hists()
        output["sumw"] = sumws["sumw"]
        cutflow = {
            c: processor.defaultdict_accumulator(float) for c in CHANNELS
        }
        cutflow_raw = {c: processor.defaultdict_accumulator(int) for c in CHANNELS}
        output["cutflow"] = cutflow
        if self.met_variants:
            output["metvar_check"] = {c: processor.defaultdict_accumulator(float) for c in CHANNELS}
        output["cutflow_raw"] = cutflow_raw
        # unweighted number of selected events per jet flavour
        output["nevt_flav"] = {
            c: processor.defaultdict_accumulator(int) for c in CHANNELS
        }
        # MC sum of weights with the nominal trigger SF ("pair": both electrons for
        # Zee) and with the leading-lepton-only trigger SF ("lead"), after the Z
        # selection ("Z_*") and the full selection ("jet_*")
        output["sumw_trigsf"] = {
            c: processor.defaultdict_accumulator(float) for c in CHANNELS
        }
        if self.jet == "AK4":
            # unweighted hadron x parton flavour counts, keys "hadron|parton"
            output["nevt_migration"] = {
                c: processor.defaultdict_accumulator(int) for c in CHANNELS
            }
            # leading-jet GenJet match (Jet_genJetIdx >= 0) per hadron x parton
            # flavour, keys "hadron|parton|gen" with gen = matched / nomatch;
            # unmatched jets are the pileup candidates
            output["nevt_genmatch"] = {
                c: processor.defaultdict_accumulator(int) for c in CHANNELS
            }
            output["sumw_genmatch"] = {
                c: processor.defaultdict_accumulator(float) for c in CHANNELS
            }
            # selected events per tag region and hadron flavour, keys "region|flav"
            # (+ "btag_<WP>&ctag_<WP>|flav" for the overlap); MC: sum of the tag SFs, for the mean SF
            output["nevt_tag"] = {
                c: processor.defaultdict_accumulator(int) for c in CHANNELS
            }
            output["sumsf_tag"] = {
                c: processor.defaultdict_accumulator(float) for c in CHANNELS
            }
            if self.wsf is not None:
                # method 1a closure (alljet_regions), keys "all|<lead|event>|<flav>",
                # "<region>|<pass|fail>[_noSF]|<lead|event>|<flav>", "neg_untagged"
                output["wsf_closure"] = {
                    c: processor.defaultdict_accumulator(float) for c in CHANNELS
                }

        if len(events) == 0:
            return {dataset: output}

        ## HLT
        trig = {}
        for key, paths in self.trigger_config[self._campaign].items():
            trig[key] = np.zeros(len(events), dtype="bool")
            for p in paths:
                trig[key] = trig[key] | ak.to_numpy(events.HLT[p])

        ## Electrons: IP, pT > 25 |eta| < 2.4, EB-EE gap veto, tight cut-based ID
        ele = events.Electron[ele_ip_mask(events, self._campaign)]
        ele_jetveto = ele[(abs(ele.eta) < 2.5) & (ele.pt > 25) & (ele.cutBased >= 4)]
        ele = ele[lep_kin(ele)]
        ele = ele[ele_EE_EB_removal(ele)]
        ele = ele[ele_ID(ele)]

        ## Muons: pT > mu_pt_min (26) |eta| < 2.4, tight ID, PF iso < 0.15
        mu_jetveto = events.Muon[
            (abs(events.Muon.eta) < 2.5)
            & (events.Muon.pt > 25)
            & events.Muon.tightId
            & (events.Muon.pfRelIso04_all < 0.15)
        ]
        mu = events.Muon[lep_kin(events.Muon)]
        mu = mu[mu.tightId]
        mu = mu[mu_iso(mu)]
        mu = mu[mu.pt > self.mu_pt_min]
        mu = mu[abs(mu.eta) < self.mu_eta_max]

        # pT order can change after the scale/smearing corrections
        ele = ele[ak.argsort(ele.pt, ascending=False)]
        mu = mu[ak.argsort(mu.pt, ascending=False)]

        jets, lead, req_jet = self.select_jets(events, ele_jetveto, mu_jetveto)
        # events.MET = type-1 corrected PuppiMET from common_shifts
        # (+ JME XY correction if met_xy; MET.phi_noxy = phi before it)
        events["MET", "phi_noxy"] = events.MET.phi
        if self.met_xy is not None and len(events) > 0:
            corr, epoch = self.met_xy
            dtmc = "DATA" if isRealData else "MC"
            args = (ak.to_numpy(events.MET.pt).astype(float), ak.to_numpy(events.MET.phi).astype(float),
                    ak.to_numpy(events.PV.npvsGood).astype(float))
            new_pt = corr.evaluate("pt", "PuppiMET", epoch, dtmc, "nom", *args)
            new_phi = corr.evaluate("phi", "PuppiMET", epoch, dtmc, "nom", *args)
            events["MET", "pt"] = new_pt
            events["MET", "phi"] = new_phi
            if self.met_variants:
                for v in MET_VARIANTS:
                    if f"pt_{v}" not in events.MET.fields:
                        continue
                    a = (ak.to_numpy(events.MET[f"pt_{v}"]).astype(float),
                         ak.to_numpy(events.MET[f"phi_{v}"]).astype(float), args[2])
                    events["MET", f"pt_{v}"] = corr.evaluate("pt", "PuppiMET", epoch, dtmc, "nom", *a)
                    events["MET", f"phi_{v}"] = corr.evaluate("phi", "PuppiMET", epoch, dtmc, "nom", *a)
        req_met = ak.to_numpy(events.MET.pt < 50)
        # MET study: leading lepton-cleaned jet with pT > 15 at any |eta| (the jets
        # that enter type-1 MET; no ID), phi = nan if none
        jany = events.Jet[events.Jet.pt > 15]
        jany = jany[ak.all(jany.metric_table(ele_jetveto) > 0.4, axis=2)]
        jany = jany[ak.all(jany.metric_table(mu_jetveto) > 0.4, axis=2)]
        jany = jany[ak.argsort(jany.pt, ascending=False)]
        jany0 = ak.pad_none(jany, 1, axis=1)[:, 0]
        jany_phi = ak.to_numpy(ak.fill_none(jany0.phi, np.nan))
        jany_pt = ak.to_numpy(ak.fill_none(jany0.pt, np.nan))
        jany_aeta = ak.to_numpy(ak.fill_none(abs(jany0.eta), np.nan))

        ## Per-channel selection
        genw = (
            np.ones(len(events))
            if isRealData
            else ak.to_numpy(events.genWeight).astype(float)
        )
        leps = {"Zee": ele, "Zmm": mu}
        trigkey = {"Zee": "eleTrig", "Zmm": "muonTrig"}
        for channel in CHANNELS:
            lep = ak.pad_none(leps[channel], 2, axis=1)
            l0, l1 = lep[:, 0], lep[:, 1]
            zcand = l0 + l1
            sel = PackedSelection()
            sel.add("trigger", trig[trigkey[channel]])
            sel.add(
                "leptons",
                ak.to_numpy(
                    ak.fill_none((ak.num(leps[channel]) >= 2) & (l0.pt > 35), False)
                ),
            )
            sel.add("OS", ak.to_numpy(ak.fill_none(l0.charge * l1.charge < 0, False)))
            sel.add(
                "Zmass",
                ak.to_numpy(
                    ak.fill_none((zcand.mass > 71) & (zcand.mass < 111), False)
                ),
            )
            sel.add("MET", req_met)
            sel.add("jet", req_jet)
            steps = ["trigger", "leptons", "OS", "Zmass", "MET", "jet"]
            if self.tau_veto:
                sel.add("tauveto", ~tau_veto_mask(events, ele_jetveto, mu_jetveto))
                steps = ["trigger", "leptons", "OS", "Zmass", "tauveto", "MET", "jet"]
            for i, step in enumerate(steps):
                passed = sel.all(*steps[: i + 1])
                cutflow[channel][step] += float(np.sum(genw[passed]))
                cutflow_raw[channel][step] += int(np.sum(passed))

            # Z events before the MET and jet cuts: stage_* histograms
            zpre = sel.all(*steps[:-2])
            if self.noHist or not zpre.any():
                continue
            preweight = genw[zpre]
            sysr = None
            if not isRealData:
                sf, sf_lead = self.mc_sf(events[zpre], l0[zpre], l1[zpre], channel)
                zw = None
                if self.zpt_weights is not None and dataset.startswith("DYto2L"):
                    zw = self.zpt_weight(ak.to_numpy(zcand[zpre].pt))
                    sf, sf_lead = sf * zw, sf_lead * zw
                if self.syst_sf:
                    # {variation: weight / nominal weight} of the Z events
                    sysr = self.mc_sf_variations(events[zpre], l0[zpre], l1[zpre], channel, zw)
                preweight_lead = preweight * sf_lead
                preweight = preweight * sf
            self.fill_stage(
                output, channel, isRealData, events[zpre], lead[zpre],
                zcand[zpre], l0[zpre], l1[zpre], req_met[zpre], req_jet[zpre], preweight,
            )
            # every cut except MET: met_pt_nm1 (AK4 tag regions, same weights)
            if self.jet == "AK4":
                nm1 = req_jet[zpre]
                if nm1.any():
                    self.fill_tagged(
                        output, "met_pt_nm1", channel, isRealData, lead[zpre][nm1],
                        preweight[nm1], pt=ak.to_numpy(events[zpre][nm1].MET.pt),
                        jets=jets[zpre][nm1], group=wsf_group(dataset),
                    )
                    self.fill_dphi_nm1(
                        output, channel, isRealData, events[zpre][nm1], lead[zpre][nm1],
                        jets[zpre][nm1], zcand[zpre][nm1], l0[zpre][nm1], l1[zpre][nm1],
                        preweight[nm1],
                    )
                    self.fill_recoil(
                        output, "Z+jet", channel, isRealData, events[zpre][nm1],
                        lead[zpre][nm1], zcand[zpre][nm1], preweight[nm1],
                    )
                    self.fill_metvar(output, "Z+jet", channel, isRealData, events[zpre][nm1],
                                     lead[zpre][nm1], zcand[zpre][nm1], preweight[nm1], nm1_hist=True)
                self.fill_recoil(
                    output, "Z", channel, isRealData, events[zpre], lead[zpre],
                    zcand[zpre], preweight,
                )
                self.fill_metvar(output, "Z", channel, isRealData, events[zpre], lead[zpre],
                                 zcand[zpre], preweight)
                # Delta phi(MET, Z / any-eta jet) for all Z events (stage axis)
                self.fill_stage_dphi(
                    output, channel, isRealData, events[zpre], lead[zpre], zcand[zpre],
                    jany_phi[zpre], req_met[zpre], req_jet[zpre], preweight,
                    jany_pt[zpre], jany_aeta[zpre],
                )

            # Z events before the jet requirement: only the jet multiplicity is
            # filled here, so that its 0 bin is populated
            zmask = sel.all(*steps[:-1])
            if not zmask.any():
                continue
            zweight = preweight[req_met[zpre]]
            if not isRealData:
                zweight_lead = preweight_lead[req_met[zpre]]
                output["sumw_trigsf"][channel]["Z_pair"] += float(np.sum(zweight))
                output["sumw_trigsf"][channel]["Z_lead"] += float(np.sum(zweight_lead))
                output["sumw_trigsf"][channel]["jet_pair"] += float(
                    np.sum(zweight[req_jet[zmask]])
                )
                output["sumw_trigsf"][channel]["jet_lead"] += float(
                    np.sum(zweight_lead[req_jet[zmask]])
                )
            self.fill_njet(output, channel, isRealData, lead[zmask], jets[zmask], zweight, wsf_group(dataset))

            mask = sel.all(*steps)
            if not mask.any():
                continue

            ev = events[mask]
            jet = lead[mask]
            z = zcand[mask]
            l0m, l1m = l0[mask], l1[mask]
            weight = zweight[req_jet[zmask]]

            if isRealData:
                flav = np.full(len(ev), "data")
            else:
                flav = self.jet_flavour(jet)
            for f, n in zip(*np.unique(flav, return_counts=True)):
                output["nevt_flav"][channel][str(f)] += int(n)
            flavs = {"flav": flav}
            if self.jet == "AK4":
                pflav = (
                    np.full(len(ev), "data")
                    if isRealData
                    else self.parton_flavour(jet)
                )
                for hp, n in zip(
                    *np.unique(np.char.add(np.char.add(flav, "|"), pflav), return_counts=True)
                ):
                    output["nevt_migration"][channel][str(hp)] += int(n)
                flavs["pflav"] = pflav
                if not isRealData:
                    gen = np.where(
                        ak.to_numpy(jet.genJetIdx) >= 0, "matched", "nomatch"
                    )
                    key = np.char.add(np.char.add(np.char.add(flav, "|"), pflav), "|")
                    key = np.char.add(key, gen)
                    for k in np.unique(key):
                        sel_k = key == k
                        output["nevt_genmatch"][channel][str(k)] += int(np.sum(sel_k))
                        output["sumw_genmatch"][channel][str(k)] += float(
                            np.sum(weight[sel_k])
                        )

            # MC tagging efficiency maps: all selected jets of the fully selected
            # events, before any tag requirement, weight without tag SF
            if self.tag_eff and not isRealData and not self.noHist:
                self.fill_tag_eff(output, channel, jets[mask], weight)

            # AK4: tag regions of the leading jet {region: (mask, SF)}
            regions = None
            wsf_var = None
            if self.jet == "AK4":
                regions = self.tag_regions(jet, isRealData)
                if self.wsf is not None:
                    # method 1a over all selected jets; closure: >= 1 tag + 0 tag (both x w_SF) vs all
                    # events (no w_SF), per leading-jet flavour and per event flavour (any b > any c > l)
                    extra, wsf_var, fail, jinfo = self.alljet_regions(
                        jets[mask], isRealData, wsf_group(dataset), syst=self.syst_sf, jetinfo=True)
                    regions.update(extra)
                    if not isRealData:
                        clo = output["wsf_closure"][channel]
                        clo["neg_untagged"] += fail.pop("neg_untagged")
                        hfa = ak.to_numpy(ak.fill_none(ak.max(jets[mask].hadronFlavour, axis=1), 0))
                        evf = np.select([hfa == 5, hfa == 4], ["b", "c"], default="l")
                        if not self.noHist:
                            self.fill_wsf_values(output, channel, extra, fail, jinfo, evf,
                                                 ak.to_numpy(ak.num(jets[mask])), weight)
                        for lab, fl in (("lead", flav), ("event", evf)):
                            for f in np.unique(fl):
                                k = fl == f
                                clo[f"all|{lab}|{f}"] += float(np.sum(weight[k]))
                                clo[f"all_raw|{lab}|{f}"] += float(np.sum(k))
                                for name, (m, w) in extra.items():
                                    m0, w0 = fail[name]
                                    clo[f"{name}|pass|{lab}|{f}"] += float(np.sum((weight * w)[m & k]))
                                    clo[f"{name}|pass_noSF|{lab}|{f}"] += float(np.sum(weight[m & k]))
                                    clo[f"{name}|fail|{lab}|{f}"] += float(np.sum((weight * w0)[m0 & k]))
                                    clo[f"{name}|fail_noSF|{lab}|{f}"] += float(np.sum(weight[m0 & k]))
                for t in self.tags[1:]:
                    m, sf = regions[t]
                    for f in np.unique(flav[m]):
                        k = flav[m] == f
                        output["nevt_tag"][channel][f"{t}|{f}"] += int(np.sum(k))
                        output["sumsf_tag"][channel][f"{t}|{f}"] += float(np.sum(sf[m][k]))
                for tg in self.taggers:
                    for wp in self.tag_wps:
                        bt, ct = tag_name("btag", tg, wp), tag_name("ctag", tg, wp)
                        both = regions[bt][0] & regions[ct][0]
                        for f, n in zip(*np.unique(flav[both], return_counts=True)):
                            output["nevt_tag"][channel][f"{bt}&{ct}|{f}"] += int(n)

            if self.syst_sf and regions is not None:
                self.fill_syst(
                    output, channel, isRealData, regions, flav, weight,
                    None if sysr is None else {
                        k: v[req_met[zpre]][req_jet[zmask]] for k, v in sysr.items()
                    },
                    jet, z, l0m, ev, wsf_var=wsf_var,
                )

            def fill(name, sel=None, **values):
                # sel: optional event mask (e.g. events with >= 2 jets); values
                # are already restricted to sel
                if regions is None:
                    if sel is None:
                        output[name].fill(channel=channel, **flavs, **values, weight=weight)
                    else:
                        output[name].fill(
                            channel=channel,
                            **{k: v[sel] for k, v in flavs.items()},
                            **values,
                            weight=weight[sel],
                        )
                    return
                for t, (tmask, sf) in regions.items():
                    m = tmask if sel is None else tmask & sel
                    vm = tmask if sel is None else tmask[sel]
                    output[name].fill(
                        channel=channel,
                        tag=t,
                        **{k: v[m] for k, v in flavs.items()},
                        **{k: v[vm] for k, v in values.items()},
                        weight=(weight * sf)[m],
                    )

            self.fill_jets(fill, jet, jets[mask])
            fill("z_mass", mass=ak.to_numpy(z.mass))
            fill("z_pt", pt=ak.to_numpy(z.pt))
            fill("z_eta", eta=ak.to_numpy(z.eta))
            fill("lep0_pt", pt=ak.to_numpy(l0m.pt))
            fill("lep1_pt", pt=ak.to_numpy(l1m.pt))
            fill("lep0_eta", eta=ak.to_numpy(l0m.eta))
            fill("lep1_eta", eta=ak.to_numpy(l1m.eta))
            fill("lep0_phi", phi=ak.to_numpy(l0m.phi))
            fill("lep1_phi", phi=ak.to_numpy(l1m.phi))
            nj = ak.to_numpy(ak.num(jets[mask]))
            for lm in (l0m, l1m):
                fill("lep_eta_phi", eta=ak.to_numpy(lm.eta), phi=ak.to_numpy(lm.phi))
                fill(
                    "lep_eta_phi_nj", nj=nj, eta=ak.to_numpy(lm.eta), phi=ak.to_numpy(lm.phi)
                )
            fill("dR_ll", dr=ak.to_numpy(l0m.delta_r(l1m)))
            fill("dphi_ll", dphi=ak.to_numpy(abs(l0m.delta_phi(l1m))))
            fill("dphi_zj", dphi=ak.to_numpy(abs(z.delta_phi(jet))))
            fill("dR_zj", dr=ak.to_numpy(z.delta_r(jet)))
            fill(
                "dR_lj_min",
                dr=np.minimum(ak.to_numpy(jet.delta_r(l0m)), ak.to_numpy(jet.delta_r(l1m))),
            )
            fill("pt_balance", ratio=ak.to_numpy(jet.pt / z.pt))
            fill("met_pt", pt=ak.to_numpy(ev.MET.pt))
            fill("npv", n=ak.to_numpy(ev.PV.npvsGood))
            if not isRealData:
                output["pu_ntrue_npv"].fill(
                    channel=channel,
                    ntrue=ak.to_numpy(ev.Pileup.nTrueInt),
                    npv=ak.to_numpy(ev.PV.npvsGood),
                    weight=weight,
                )
            # pure pythia8 samples (WW, WZ, ZZ) have no LHE block
            if not isRealData and "LHE" in ev.fields:
                fill("lhe_vpt", pt=ak.to_numpy(ev.LHE.Vpt))

        # Zmm muon-selection study (Zmm data come from the Muon PDs only)
        if self.mu_variants and not self.noHist and not (
            isRealData and dataset.startswith("EGamma")
        ):
            self.fill_mu_variants(
                output, events, isRealData, genw, trig["muonTrig"], req_met, req_jet, jets,
                ele_jetveto, mu_jetveto,
            )

        return {dataset: output}

    def select_jets(self, events, ele_jetveto, mu_jetveto):
        """Selected jet collection, its leading jet and the per-event jet requirement."""
        if self.jet == "AK4":
            # pT > 30, |eta| < 2.5, tight-lepton-veto ID (with the NanoAODv12
            # jetId fix), lepton cleaning dR > 0.4
            jets = events.Jet[jet_id(events, self._campaign, max_eta=2.5, min_pt=30)]
            jets = jets[ak.all(jets.metric_table(ele_jetveto) > 0.4, axis=2)]
            jets = jets[ak.all(jets.metric_table(mu_jetveto) > 0.4, axis=2)]
            lead = ak.pad_none(jets, 1, axis=1)[:, 0]
            if self.njet_exact is None:
                req_jet = ak.to_numpy(ak.num(jets) >= 1)
            else:
                req_jet = ak.to_numpy(ak.num(jets) == self.njet_exact)
            return jets, lead, req_jet

        ## AK8 jets: lepton cleaning (dR > 0.8), tight jet ID, two subjets.
        # FatJet_jetId in NanoAODv12 is only wrong for |eta| > 2.7, outside our
        # |eta| < 2.5 selection, so it is used as is.
        fj = events.FatJet
        fj = fj[ak.all(fj.metric_table(ele_jetveto) > 0.8, axis=2)]
        fj = fj[ak.all(fj.metric_table(mu_jetveto) > 0.8, axis=2)]
        fj = fj[fj.jetId >= 2]
        fj = fj[(fj.subJetIdx1 >= 0) & (fj.subJetIdx2 >= 0)]
        lead = ak.pad_none(fj, 1, axis=1)[:, 0]
        req_jet = ak.to_numpy(
            ak.fill_none(
                (lead.pt > 200) & (abs(lead.eta) < 2.5) & (lead.msoftdrop > 40),
                False,
            )
        )
        return fj, lead, req_jet

    def jet_flavour(self, jet):
        if self.jet == "AK4":
            hf = ak.to_numpy(jet.hadronFlavour)
            return np.select([hf == 5, hf == 4], ["b", "c"], default="l")
        nb = ak.to_numpy(jet.nBHadrons)
        nc = ak.to_numpy(jet.nCHadrons)
        return np.select(
            [nb >= 2, nb == 1, nc >= 2, nc == 1],
            ["bb", "b", "cc", "c"],
            default="l",
        )

    @staticmethod
    def parton_flavour(jet):
        pf = np.abs(ak.to_numpy(jet.partonFlavour))
        return np.select(
            [pf == 5, pf == 4, (pf >= 1) & (pf <= 3), pf == 21],
            ["b", "c", "uds", "g"],
            default="none",
        )

    def fill_jets(self, fill, jet, jets):
        if self.jet == "AK4":
            cvl = ak.to_numpy(jet.btagPNetCvL)
            cvb = ak.to_numpy(jet.btagPNetCvB)
            fill("jet_pt", pt=ak.to_numpy(jet.pt))
            fill("jet_eta", eta=ak.to_numpy(jet.eta))
            fill("jet_PNetB", score=ak.to_numpy(jet.btagPNetB))
            fill("jet_PNetCvL", score=cvl)
            fill("jet_PNetCvB", score=cvb)
            fill("jet_CvL_CvB", cvl=cvl, cvb=cvb)
            for t in self.taggers:
                if t == "PNet":
                    continue
                for s in ("B", "CvL", "CvB"):
                    fill(f"jet_{t}{s}", score=ak.to_numpy(jet[TAGGERS[t][0] + s]))
            fill("jet_phi", phi=ak.to_numpy(jet.phi))
            # subleading jet, events with >= 2 jets
            sub = ak.pad_none(jets, 2, axis=1)[:, 1]
            has2 = ak.to_numpy(~ak.is_none(sub))
            if has2.any():
                j1, j2 = jet[has2], sub[has2]
                fill("jet1_pt", sel=has2, pt=ak.to_numpy(j2.pt))
                fill("jet1_eta", sel=has2, eta=ak.to_numpy(j2.eta))
                fill("dR_jj", sel=has2, dr=ak.to_numpy(j1.delta_r(j2)))
                fill("dphi_jj", sel=has2, dphi=ak.to_numpy(abs(j1.delta_phi(j2))))
                fill("m_jj", sel=has2, mass=ak.to_numpy((j1 + j2).mass))
            return
        xbb = ak.to_numpy(jet.particleNet_XbbVsQCD)
        xcc = ak.to_numpy(jet.particleNet_XccVsQCD)
        fill("fj_pt", pt=ak.to_numpy(jet.pt))
        fill("fj_eta", eta=ak.to_numpy(jet.eta))
        fill("fj_msd", mass=ak.to_numpy(jet.msoftdrop))
        fill("fj_mreg", mass=ak.to_numpy(jet.particleNet_massCorr * jet.mass))
        fill("fj_Xbb", score=xbb)
        fill("fj_Xcc", score=xcc)
        fill("fj_Xbb_Xcc", xbb=xbb, xcc=xcc)
        fill(
            "fj_tau21",
            tau21=ak.to_numpy(ak.where(jet.tau1 > 0, jet.tau2 / jet.tau1, -1.0)),
        )

    def fill_njet(self, output, channel, isRealData, lead, jets, weight, group=None):
        """
        Jet multiplicity of the Z events before the jet requirement. Flavour
        from the leading jet; MC events without a jet count as light (parton
        flavour "none").
        """
        flavs = self.z_flavours(isRealData, lead)
        n = ak.to_numpy(ak.num(jets))
        if self.jet != "AK4":
            output["n_fj"].fill(channel=channel, **flavs, n=n, weight=weight)
            return
        regions = self.tag_regions(lead, isRealData)
        if self.wsf is not None:
            regions.update(self.alljet_regions(jets, isRealData, group)[0])
        for t, (m, sf) in regions.items():
            output["n_jet"].fill(
                channel=channel,
                tag=t,
                **{k: v[m] for k, v in flavs.items()},
                n=n[m],
                weight=(weight * sf)[m],
            )

    def fill_tagged(self, output, name, channel, isRealData, lead, weight, jets=None, group=None, **values):
        """Fill histogram `name` for every AK4 tag region of the leading jet `lead`
        (events with a jet); flavours from the leading jet, MC weight x tag SF. jets / group: + the
        all-jet method 1a regions (wsf_maps)."""
        flavs = self.z_flavours(isRealData, lead)
        regions = self.tag_regions(lead, isRealData)
        if self.wsf is not None and jets is not None:
            regions.update(self.alljet_regions(jets, isRealData, group)[0])
        for t, (m, sf) in regions.items():
            output[name].fill(
                channel=channel,
                tag=t,
                **{k: v[m] for k, v in flavs.items()},
                **{k: v[m] for k, v in values.items()},
                weight=(weight * sf)[m],
            )

    def fill_tag_eff(self, output, channel, jets, weight):
        """tageff / tageff_raw: per selected jet (jets: jagged, pT-ordered, every
        event has >= 1 jet), "all" jets and the leading jet only ("lead"); wp "all" =
        denominator, the btag/ctag WPs = numerators (B > WP; CvL > WP and CvB > WP)."""
        for which, js in (("all", jets), ("lead", jets[:, :1])):
            nj = ak.to_numpy(ak.num(js))
            if nj.sum() == 0:
                continue
            w = np.repeat(np.asarray(weight, dtype=float), nj)
            flat = ak.flatten(js)
            pt = np.clip(ak.to_numpy(flat.pt), EFF_PT_BINS[0], EFF_PT_BINS[-1] - 1e-3)
            aeta = np.clip(np.abs(ak.to_numpy(flat.eta)), 0.0, EFF_ETA_BINS[-1] - 1e-6)
            fl = self.jet_flavour(flat)

            def score(t, s):
                return ak.to_numpy(ak.fill_none(flat[TAGGERS[t][0] + s], -1.0))

            sc = {t: {s: score(t, s) for s in ("B", "CvL", "CvB")} for t in TAGGERS}
            passes = {"all": np.ones(len(pt), dtype=bool)}
            for name, (kind, t, cuts) in self.eff_defs.items():
                if kind == "btag":
                    passes[name] = sc[t]["B"] > cuts[0]
                else:
                    passes[name] = (sc[t]["CvL"] > cuts[0]) & (sc[t]["CvB"] > cuts[1])
            for name, m in passes.items():
                if not m.any():
                    continue
                common = dict(channel=channel, jets=which, flav=fl[m], wp=name, pt=pt[m], abseta=aeta[m])
                output["tageff"].fill(**common, weight=w[m])
                output["tageff_raw"].fill(**common)

    def tag_regions(self, jet, isRealData):
        """
        {region: (event mask, SF)} for the AK4 leading jet (None = no jet, never
        tagged): incl, and per tagger and WP (self.tag_defs) a b-tag region (B > WP)
        and a c-tag region (CvL > WP and CvB > WP). SF = 1
        in data and for untagged jets; in MC the BTV fixed-WP SF of the tagged
        jet for its hadron flavour (TAG_SFS with the tagger's own corrections),
        pT and |eta| clipped to the SF range.
        """
        n = len(jet)
        ones = np.ones(n)

        def var(x, default):
            return ak.to_numpy(ak.fill_none(x, default))

        scores = {
            t: {s: var(jet[TAGGERS[t][0] + s], -1.0) for s in ("B", "CvL", "CvB")}
            for t in self.taggers
        }
        tagged = {}
        for region, (kind, t, wp, cuts) in self.tag_defs.items():
            if kind == "btag":
                tagged[region] = scores[t]["B"] > cuts[0]
            else:
                tagged[region] = (scores[t]["CvL"] > cuts[0]) & (scores[t]["CvB"] > cuts[1])
        regions = {"incl": (np.ones(n, dtype=bool), ones)}
        if isRealData:
            regions.update({t: (m, ones) for t, m in tagged.items()})
            return regions
        hf = var(jet.hadronFlavour, 0).astype(int)
        pt = var(jet.pt, 30.0)
        aeta = np.abs(var(jet.eta, 0.0))
        for t, m in tagged.items():
            sf = np.ones(n)
            kind, tagger, wp, _ = self.tag_defs[t]
            for cset, name, flavours, etamax, ptmax in TAG_SFS[kind]:
                name = name.format(TAGGERS[tagger][1])
                k = m & np.isin(hf, flavours)
                if k.any():
                    sf[k] = self.btv[cset][name].evaluate(
                        "central",
                        wp,
                        hf[k],
                        np.clip(aeta[k], 0.0, etamax - 1e-3),
                        np.clip(pt[k], 20.0, ptmax - 1e-3),
                    )
            regions[t] = (m, sf)
        return regions

    def tag_sf_all(self, kind, tagger, wp, hf, aeta, pt, var=None):
        """BTV fixed-WP SF of every jet (flat arrays), as in tag_regions (TAG_SFS, pT / |eta| clipped to
        the SF range). var = (hadron flavour, "Up" / "Down"): that flavour at its up / down value
        (<t>_wc: stat and syst in quadrature, as in tag_sf_variations)."""
        sf = np.ones(len(hf))
        for cset, name, flavours, etamax, ptmax in TAG_SFS[kind]:
            name = name.format(TAGGERS[tagger][1])
            corr = self.btv[cset][name]
            for f in flavours:
                k = hf == f
                if not k.any():
                    continue
                args = (wp, hf[k], np.clip(aeta[k], 0.0, etamax - 1e-3), np.clip(pt[k], 20.0, ptmax - 1e-3))
                c = corr.evaluate("central", *args)
                if var is not None and var[0] == f:
                    if name.endswith("_wc"):
                        v = var[1].lower()
                        d = np.hypot(corr.evaluate(f"{v}_stat", *args) - c, corr.evaluate(f"{v}_syst", *args) - c)
                        c = c + d if var[1] == "Up" else c - d
                    else:
                        c = corr.evaluate(var[1].lower(), *args)
                sf[k] = c
        return sf

    def alljet_regions(self, jets, isRealData, group, syst=False, jetinfo=False):
        """
        wsf_maps: BTV method 1a with the tag status of ALL selected jets (jets: jagged, may be empty).
        Returns (regions, variations, fail):
          regions    {name: (>= 1 jet tagged, w_SF)}  (data: w_SF = 1)
          variations {name: {tagB/tagC/tagL Up/Down: w_SF}} (syst=True, MC) else None
          fail       {name: (0 jets tagged, w_SF)}  for the closure check (MC)
        w_SF = prod(tagged) SF x prod(untagged) (1 - SF eps) / (1 - eps), eps from the map of the
        sample's process group (wsf_group) for the jet's (pT, |eta|, hadron flavour). An untagged factor
        < 0 (SF x eps > 1) is set to 0 and counted (key "neg_untagged" of the returned fail dict).
        jetinfo=True (MC): a 4th return value {name: (tagged, hadron flavour, factor before clipping)} per jet.
        """
        n = len(jets)
        nj = ak.to_numpy(ak.num(jets))
        flat = ak.flatten(jets)
        hf = ak.to_numpy(flat.hadronFlavour).astype(int) if not isRealData else np.zeros(len(flat), int)
        hf = np.where(np.isin(hf, (4, 5)), hf, 0)
        pt = ak.to_numpy(flat.pt)
        aeta = np.abs(ak.to_numpy(flat.eta))
        evt = np.repeat(np.arange(n), nj)

        def score(t, s):
            return ak.to_numpy(ak.fill_none(flat[TAGGERS[t][0] + s], -1.0))

        regions, variations, fail = {}, ({} if syst and not isRealData else None), {}
        info = {}
        neg = 0
        for name, (kind, tagger, wp, cuts) in self.wsf_defs.items():
            if kind == "btag":
                tg = score(tagger, "B") > cuts[0]
            else:
                tg = (score(tagger, "CvL") > cuts[0]) & (score(tagger, "CvB") > cuts[1])
            ntag = np.bincount(evt[tg], minlength=n) if len(evt) else np.zeros(n, int)
            mask = ntag >= 1
            if isRealData:
                regions[name] = (mask, np.ones(n))
                continue
            maps, ptb, etab = self.wsf["maps"], self.wsf["pt"], self.wsf["eta"]
            ipt = np.clip(np.searchsorted(ptb, pt, side="right") - 1, 0, len(ptb) - 2)
            ieta = np.clip(np.searchsorted(etab, aeta, side="right") - 1, 0, len(etab) - 2)
            wpkey = f"{kind}{tagger}_{wp}"
            g = group if (group, wpkey, "b") in maps else "all"
            eps = np.ones(len(pt))
            for f, fl in WSF_FLAV.items():
                k = hf == f
                eps[k] = maps[(g, wpkey, fl)][ipt[k], ieta[k]]

            def product(sf):
                fac0 = np.where(tg, sf, (1.0 - sf * eps) / (1.0 - eps))
                bad = ~tg & (fac0 < 0)
                fac = np.where(bad, 0.0, fac0)
                w = np.ones(n)
                if len(fac):
                    np.multiply.at(w, evt, fac)
                return w, int(bad.sum()), fac0

            w, nb, fac0 = product(self.tag_sf_all(kind, tagger, wp, hf, aeta, pt))
            neg += nb
            if jetinfo:
                info[name] = (tg, hf, fac0)
            regions[name] = (mask, w)
            fail[name] = (~mask, w)
            if variations is not None:
                variations[name] = {}
                for f, s in TAG_FLAV_SYST.items():
                    for v in ("Up", "Down"):
                        variations[name][f"{s}{v}"] = product(
                            self.tag_sf_all(kind, tagger, wp, hf, aeta, pt, var=(f, v)))[0]
        fail["neg_untagged"] = neg
        if jetinfo:
            return regions, variations, fail, info
        return regions, variations, fail

    def fill_wsf_values(self, output, channel, regions, fail, jinfo, evf, njet, weight):
        """wsf_value / wsf_value_raw (per event, w_SF of >= 1-tag and 0-tag events) and wsf_jetfac
        (per selected jet: SF if tagged, untagged factor before clipping); MC only, nominal SFs."""
        njet = np.minimum(njet, 6)
        for name, (m, w) in regions.items():
            m0 = fail[name][0]
            for sel, k in (("pass", m), ("fail", m0)):
                if not k.any():
                    continue
                common = dict(channel=channel, region=name, sel=sel, evflav=evf[k], njet=njet[k], w=w[k])
                output["wsf_value"].fill(**common, weight=weight[k])
                output["wsf_value_raw"].fill(**common)
            tg, hf, fac0 = jinfo[name]
            if len(fac0):
                hfl = np.select([hf == 5, hf == 4], ["b", "c"], default="l")
                for st, k in (("tagged", tg), ("untagged", ~tg)):
                    if k.any():
                        output["wsf_jetfac"].fill(channel=channel, region=name, status=st, hflav=hfl[k], fac=fac0[k])

    def z_flavours(self, isRealData, lead):
        """Flavour axes for Z events with or without a selected jet: from the
        leading jet; MC events without a jet count as light (parton flavour "none")."""
        n = len(lead)
        has_jet = ak.to_numpy(~ak.is_none(lead))
        flavs = {"flav": np.full(n, "data" if isRealData else "l", dtype="<U4")}
        if self.jet == "AK4":
            flavs["pflav"] = np.full(n, "data" if isRealData else "none", dtype="<U4")
        if not isRealData and has_jet.any():
            flavs["flav"][has_jet] = self.jet_flavour(lead[has_jet])
            if self.jet == "AK4":
                flavs["pflav"][has_jet] = self.parton_flavour(lead[has_jet])
        return flavs

    def fill_stage(self, output, channel, isRealData, ev, lead, z, l0, l1, met, jet, weight):
        """stage_* histograms for the Z events before the MET and jet cuts, with
        the stage axis telling which of the two cuts each event passes."""
        flavs = self.z_flavours(isRealData, lead)
        stage = np.select([met & jet, met, jet], ["MET+jet", "MET", "jet"], default="none")
        common = dict(channel=channel, stage=stage, **flavs, weight=weight)
        output["stage_z_pt"].fill(pt=ak.to_numpy(z.pt), **common)
        output["stage_lep0_pt"].fill(pt=ak.to_numpy(l0.pt), **common)
        output["stage_lep1_pt"].fill(pt=ak.to_numpy(l1.pt), **common)
        output["stage_lep0_eta"].fill(eta=ak.to_numpy(l0.eta), **common)
        output["stage_met_pt"].fill(pt=ak.to_numpy(ev.MET.pt), **common)
        if not isRealData and "LHE" in ev.fields:
            output["stage_lhe_vpt"].fill(pt=ak.to_numpy(ev.LHE.Vpt), **common)

    def mc_sf_variations(self, ev, l0, l1, channel, zw):
        """
        SF up/down variations of the MC event weight, as {name: varied / nominal}
        for every name in SYST_NAMES except nominal and the tag SFs (those are
        per region, tag_sf_variations). Same ingredients as mc_sf.
        """
        n = len(ev)
        ones = np.ones(n)

        def ratio(a, b):
            return np.where(b != 0, a / np.where(b != 0, b, 1.0), 1.0)

        r = {f"{s}{v}": ones for s in SF_SYSTS[:7] for v in ("Up", "Down")}
        w = Weights(n)
        puwei(ev.Pileup.nTrueInt, self.SF_map, w, True)
        for v in ("Up", "Down"):
            r[f"pu{v}"] = ratio(w.weight(f"puweight{v}"), w.weight())
        # lepton SFs: per lepton (see mc_sf), the two leptons varied together
        for lep in (l0, l1):
            wl = Weights(n)
            if channel == "Zee":
                eleSFs(lep, self.SF_map, wl, True, False)
            else:
                muSFs(lep, self.SF_map, wl, True, False)
            for name in wl.variations:
                base = name[:-2] if name.endswith("Up") else name[:-4]
                v = name[len(base):]
                if base not in LEP_SYST:
                    raise KeyError(f"Zb_Zc_ratio: unexpected lepton SF variation {name}")
                r[f"{LEP_SYST[base]}{v}"] = r[f"{LEP_SYST[base]}{v}"] * ratio(
                    wl.weight(name), wl.weight()
                )
        # trigger SF
        if channel == "Zee":
            year = next(iter(self.SF_map["EGM_cfg"])).split(" ")[1]
            hlt = self.SF_map["EGM_HLT"]

            def eff(name, valtype, lep):
                return hlt[name].evaluate(
                    year, valtype, "HLT_SF_Ele30_TightID",
                    np.clip(ak.to_numpy(lep.eta + lep.deltaEtaSC), -2.5, 2.5),
                    np.clip(ak.to_numpy(lep.pt), 25.0, None),
                )

            e_mc = 1 - (1 - eff("Electron-HLT-McEff", "nom", l0)) * (1 - eff("Electron-HLT-McEff", "nom", l1))
            e_dn = 1 - (1 - eff("Electron-HLT-DataEff", "nom", l0)) * (1 - eff("Electron-HLT-DataEff", "nom", l1))
            for v, vt in (("Up", "up"), ("Down", "down")):
                e_dv = 1 - (1 - eff("Electron-HLT-DataEff", vt, l0)) * (
                    1 - eff("Electron-HLT-DataEff", vt, l1)
                )
                r[f"trig{v}"] = np.where(e_mc > 0, ratio(e_dv, e_dn), 1.0)
        else:
            corr = self.SF_map["MUO"][self.MU_HLT]
            eta = np.clip(ak.to_numpy(l0.eta), -2.4, 2.399999)
            pt = np.clip(ak.to_numpy(l0.pt), 26.0, None)
            nom = corr.evaluate(eta, pt, "nominal")
            for v, vt in (("Up", "systup"), ("Down", "systdown")):
                r[f"trig{v}"] = ratio(corr.evaluate(eta, pt, vt), nom)
        # DY Z pT weights: doubled / removed
        if zw is not None:
            r["zptUp"] = np.asarray(zw, dtype=float)
            r["zptDown"] = ratio(ones, np.asarray(zw, dtype=float))
        return r

    def tag_sf_variations(self, jet, regions):
        """
        {region: {tagB/tagC/tagL Up/Down: SF}} for the MC tag regions: the nominal
        SF of tag_regions with the jets of one hadron flavour moved to the BTV
        up / down value (TAG_FLAV_SYST; <t>_wc: stat and syst in quadrature).
        """
        hf = ak.to_numpy(ak.fill_none(jet.hadronFlavour, 0)).astype(int)
        pt = ak.to_numpy(ak.fill_none(jet.pt, 30.0))
        aeta = np.abs(ak.to_numpy(ak.fill_none(jet.eta, 0.0)))
        out = {}
        for t, (m, sf) in regions.items():
            out[t] = {f"{s}{v}": sf for s in SF_SYSTS[7:] for v in ("Up", "Down")}
            if t == "incl" or t not in self.tag_defs:  # all-jet regions: alljet_regions
                continue
            kind, tagger, wp, _ = self.tag_defs[t]
            for cset, name, flavours, etamax, ptmax in TAG_SFS[kind]:
                name = name.format(TAGGERS[tagger][1])
                corr = self.btv[cset][name]
                for f in flavours:
                    k = m & (hf == f)
                    if not k.any():
                        continue
                    args = (wp, hf[k], np.clip(aeta[k], 0.0, etamax - 1e-3),
                            np.clip(pt[k], 20.0, ptmax - 1e-3))
                    if name.endswith("_wc"):
                        c = corr.evaluate("central", *args)
                        d = {v: np.hypot(corr.evaluate(f"{v}_stat", *args) - c,
                                         corr.evaluate(f"{v}_syst", *args) - c) for v in ("up", "down")}
                        vals = {"Up": c + d["up"], "Down": c - d["down"]}
                    else:
                        vals = {"Up": corr.evaluate("up", *args), "Down": corr.evaluate("down", *args)}
                    for v, x in vals.items():
                        key = f"{TAG_FLAV_SYST[f]}{v}"
                        arr = out[t][key].copy()
                        arr[k] = x
                        out[t][key] = arr
        return out

    def fill_syst(self, output, channel, isRealData, regions, flav, weight, sysr, jet, z, l0, ev, wsf_var=None):
        """sys_* histograms: every tag region x SYST_NAMES (data: nominal only). wsf_var: tag SF
        variations of the all-jet (method 1a) regions from alljet_regions."""
        values = {
            "sys_jet_pt": ("pt", ak.to_numpy(jet.pt)),
            "sys_jet_eta": ("eta", ak.to_numpy(jet.eta)),
            "sys_z_pt": ("pt", ak.to_numpy(z.pt)),
            "sys_lep0_pt": ("pt", ak.to_numpy(l0.pt)),
            "sys_met_pt": ("pt", ak.to_numpy(ev.MET.pt)),
        }
        tvar = None if isRealData else self.tag_sf_variations(jet, regions)
        for t, (tmask, sf) in regions.items():
            if not tmask.any():
                continue
            ws = {"nominal": weight * sf}
            if not isRealData:
                for s in SYST_NAMES[1:]:
                    if s.startswith("tag") and wsf_var is not None and t in wsf_var:
                        ws[s] = weight * wsf_var[t][s]
                    elif s.startswith("tag"):
                        ws[s] = weight * tvar[t][s]
                    else:
                        ws[s] = weight * sf * sysr[s]
            for s, w in ws.items():
                for hname, (ax, x) in values.items():
                    output[hname].fill(
                        channel=channel, flav=flav[tmask], tag=t, syst=s,
                        **{ax: x[tmask]}, weight=w[tmask],
                    )

    def mc_sf(self, ev, l0, l1, channel):
        """
        Pileup x lepton ID/iso/reco SFs for the two Z leptons x single-lepton
        trigger SF. Returns (nominal, same with the leading-lepton trigger SF).

        Each lepton's ID/iso/reco SF is evaluated separately and the products
        are multiplied here (written for the old eleSFs, which kept only the
        last electron's SF; still correct with the fixed version). The trigger
        SF is evaluated here rather than through muSFs/eleSFs.
        Zee: either electron can fire Ele30, so the event SF is
        [1 - (1 - eD0)(1 - eD1)] / [1 - (1 - eM0)(1 - eM1)] with the EGM data/MC
        HLT efficiencies (binned from pT 25, i.e. including the turn-on).
        Zmm: same formula with the MUO IsoMu24 data/MC efficiencies (nominal_DATAeff /
        nominal_MCeff, in muon_Z.json since its 2026-06 update), see mu_trig;
        mu_trig_sf="lead" gives the leading-muon-only SF used until 2026-11-08.
        """
        w = Weights(len(ev))
        puwei(ev.Pileup.nTrueInt, self.SF_map, w, False)
        sf = w.weight()
        for lep in (l0, l1):
            wl = Weights(len(ev))
            if channel == "Zee":
                eleSFs(lep, self.SF_map, wl, False, False)
            else:
                muSFs(lep, self.SF_map, wl, False, False)
            sf = sf * wl.weight()
        if channel == "Zee":
            # EGM year/scenario label, e.g. "2022Re-recoBCD", as in the ID SF key
            year = next(iter(self.SF_map["EGM_cfg"])).split(" ")[1]
            hlt = self.SF_map["EGM_HLT"]

            def ele_hlt(name, valtype, lep, ptmin):
                return hlt[name].evaluate(
                    year,
                    valtype,
                    "HLT_SF_Ele30_TightID",
                    np.clip(ak.to_numpy(lep.eta + lep.deltaEtaSC), -2.5, 2.5),
                    np.clip(ak.to_numpy(lep.pt), ptmin, None),
                )

            trig_lead = ele_hlt("Electron-HLT-SF", "sf", l0, 30.0)
            eff = {
                k: [ele_hlt(f"Electron-HLT-{k}", "nom", lep, 25.0) for lep in (l0, l1)]
                for k in ("DataEff", "McEff")
            }
            e_data = 1 - (1 - eff["DataEff"][0]) * (1 - eff["DataEff"][1])
            e_mc = 1 - (1 - eff["McEff"][0]) * (1 - eff["McEff"][1])
            trig = np.where(e_mc > 0, e_data / np.where(e_mc > 0, e_mc, 1.0), 1.0)
        else:
            trig_lead = self.mu_trig(l0, l1, "lead")
            trig = self.mu_trig(l0, l1, self.mu_trig_sf)
        return sf * trig, sf * trig_lead

    MU_HLT = "NUM_IsoMu24_DEN_CutBasedIdTight_and_PFIsoTight"

    def mu_trig(self, l0, l1, mode):
        """
        Zmm IsoMu24 trigger SF from the MUO file (signed eta x pT >= 26 bins).
        mode "lead": SF of the leading muon only (pT clipped to >= 26).
        mode "pair": either muon can fire, [1 - (1 - eD0)(1 - eD1)] /
        [1 - (1 - eM0)(1 - eM1)] with nominal_DATAeff / nominal_MCeff; a muon
        below 26 GeV (outside the MUO range) counts as not firing (eff 0).
        mode "none": 1.
        """
        corr = self.SF_map["MUO"][self.MU_HLT]

        def ev(lep, valtype, clip_pt):
            pt = ak.to_numpy(lep.pt)
            eta = np.clip(ak.to_numpy(lep.eta), -2.4, 2.399999)
            val = corr.evaluate(eta, np.clip(pt, 26.0, None), valtype)
            return val if clip_pt else np.where(pt >= 26.0, val, 0.0)

        if mode == "none":
            return np.ones(len(l0))
        if mode == "lead":
            return ev(l0, "nominal", True)
        if mode != "pair":
            raise ValueError(mode)
        e = {
            k: [ev(lep, f"nominal_{k}", False) for lep in (l0, l1)]
            for k in ("DATAeff", "MCeff")
        }
        e_data = 1 - (1 - e["DATAeff"][0]) * (1 - e["DATAeff"][1])
        e_mc = 1 - (1 - e["MCeff"][0]) * (1 - e["MCeff"][1])
        return np.where(e_mc > 0, e_data / np.where(e_mc > 0, e_mc, 1.0), 1.0)

    def fill_dphi_nm1(self, output, channel, isRealData, ev, lead, jets, z, l0, l1, weight):
        """dphi_met: Delta phi between MET and the leading jet (j1), the closest
        selected jet (jmin), the Z and each lepton, for events passing every cut
        except MET < 50, split by MET bin (inclusive region)."""
        met_phi = ak.to_numpy(ev.MET.phi)
        common = dict(channel=channel, metbin=met_bin(ak.to_numpy(ev.MET.pt)),
                      **self.z_flavours(isRealData, lead), weight=weight)
        jmin = ak.to_numpy(ak.min(abs(jets.delta_phi(ev.MET)), axis=1))
        vals = {
            "j1": dphi(met_phi, ak.to_numpy(lead.phi)),
            "jmin": jmin,
            "z": dphi(met_phi, ak.to_numpy(z.phi)),
            "lep0": dphi(met_phi, ak.to_numpy(l0.phi)),
            "lep1": dphi(met_phi, ak.to_numpy(l1.phi)),
        }
        for obj, v in vals.items():
            output["dphi_met"].fill(obj=obj, dphi=v, **common)
        if "met_phi_nm1" in output:
            output["met_phi_nm1"].fill(xy="XY", phi=met_phi, **common)
            output["met_phi_nm1"].fill(xy="noXY", phi=ak.to_numpy(ev.MET.phi_noxy), **common)

    def fill_metvar(self, output, selname, channel, isRealData, ev, lead, z, weight, nm1_hist=False):
        """metvar_nm1 (with the tag regions, only for selname "Z+jet") and metvar_recoil for every
        MET_VARIANTS version; data (no JER) and missing fields use the nominal MET."""
        if "metvar_nm1" not in output or len(ev) == 0:
            return
        qt, zphi = ak.to_numpy(z.pt), ak.to_numpy(z.phi)
        flavs = self.z_flavours(isRealData, lead)
        fields = ev.MET.fields
        if selname == "Z" and "metvar_diff" in fields:
            d = np.abs(ak.to_numpy(ev.MET.metvar_diff))
            output["metvar_check"][channel]["n"] += len(d)
            output["metvar_check"][channel]["n_diff_gt_0p01"] += int(np.sum(d > 0.01))
            output["metvar_check"][channel]["sum_absdiff"] += float(d.sum())
        n = len(ev)
        for v in MET_VARIANTS:
            if f"pt_{v}" in fields:
                mpt, mphi = ak.to_numpy(ev.MET[f"pt_{v}"]), ak.to_numpy(ev.MET[f"phi_{v}"])
            else:
                mpt, mphi = ak.to_numpy(ev.MET.pt), ak.to_numpy(ev.MET.phi)
            vv = np.full(n, v)
            if nm1_hist:
                self.fill_tagged(output, "metvar_nm1", channel, isRealData, lead, weight, metvar=vv, pt=mpt)
            ux = -(mpt * np.cos(mphi) + qt * np.cos(zphi))
            uy = -(mpt * np.sin(mphi) + qt * np.sin(zphi))
            upar = ux * np.cos(zphi) + uy * np.sin(zphi)
            uperp = -ux * np.sin(zphi) + uy * np.cos(zphi)
            for comp, u in (("upar_qt", upar + qt), ("uperp", uperp)):
                output["metvar_recoil"].fill(channel=channel, metvar=vv, sel=selname, comp=comp, zpt=qt,
                                             u=u, **flavs, weight=weight)

    def fill_recoil(self, output, selname, channel, isRealData, ev, lead, z, weight):
        """recoil: u = -(MET + pT(ll)); u_par + qT (u_par along the Z direction, ~0
        for a well-measured recoil) and u_perp, in bins of qT = pT(ll)."""
        if "recoil" not in output:
            return
        met_pt, met_phi = ak.to_numpy(ev.MET.pt), ak.to_numpy(ev.MET.phi)
        qt, zphi = ak.to_numpy(z.pt), ak.to_numpy(z.phi)
        ux = -(met_pt * np.cos(met_phi) + qt * np.cos(zphi))
        uy = -(met_pt * np.sin(met_phi) + qt * np.sin(zphi))
        upar = ux * np.cos(zphi) + uy * np.sin(zphi)
        uperp = -ux * np.sin(zphi) + uy * np.cos(zphi)
        flavs = self.z_flavours(isRealData, lead)
        for comp, u in (("upar_qt", upar + qt), ("uperp", uperp)):
            output["recoil"].fill(channel=channel, sel=selname, comp=comp, zpt=qt,
                                  u=u, **flavs, weight=weight)

    def fill_stage_dphi(self, output, channel, isRealData, ev, lead, z, jany_phi, met, jet, weight,
                        jany_pt=None, jany_aeta=None):
        """stage_dphi_met: Delta phi(MET, Z) and Delta phi(MET, leading any-eta
        jet with pT > 15) for Z events before the MET and jet cuts (stage axis
        as in fill_stage), split by MET bin; "jany" only for events with such a jet."""
        met_phi = ak.to_numpy(ev.MET.phi)
        stage = np.select([met & jet, met, jet], ["MET+jet", "MET", "jet"], default="none")
        flavs = self.z_flavours(isRealData, lead)
        mb = met_bin(ak.to_numpy(ev.MET.pt))
        output["stage_dphi_met"].fill(
            channel=channel, stage=stage, obj="z", metbin=mb, **flavs,
            dphi=dphi(met_phi, ak.to_numpy(z.phi)), weight=weight,
        )
        has = ~np.isnan(jany_phi)
        if has.any():
            output["stage_dphi_met"].fill(
                channel=channel, stage=stage[has], obj="jany", metbin=mb[has],
                **{k: v[has] for k, v in flavs.items()},
                dphi=dphi(met_phi[has], jany_phi[has]), weight=weight[has],
            )
            if jany_pt is not None and "stage_jany" in output:
                output["stage_jany"].fill(
                    channel=channel, stage=stage[has], metbin=mb[has],
                    **{k: v[has] for k, v in flavs.items()},
                    dphireg=dphi_region(dphi(met_phi[has], jany_phi[has])),
                    pt=jany_pt[has], abseta=jany_aeta[has], weight=weight[has],
                )

    def common_shifts_nojer(self, events):
        """common_shifts with the MC JER smearing switched off (JER factor 1 for the
        jets and the type-1 MET); correction.get_JER is swapped only for this call."""
        import BTVNanoCommissioning.utils.correction as corr

        get_jer = corr.get_JER
        corr.get_JER = lambda *a, **k: ak.ones_like(get_jer(*a, **k))
        try:
            return common_shifts(self, events)
        finally:
            corr.get_JER = get_jer

    def common_shifts_jermatched(self, events):
        """common_shifts where the jets of the type-1 MET sum get JER factor 1 if they
        have no gen jet (Genpt < 0, i.e. the stochastic branch of JERSmear). The
        type-1 collection is recognised by the missing "jetId" field (it only has the
        get_MET_corr_keys fields); the analysis Jet collection is smeared as nominal."""
        import BTVNanoCommissioning.utils.correction as corr

        get_jer = corr.get_JER
        self._jer_calls = {"jets": 0, "t1": 0}

        def get_jer_matched(correct_map, jername, j, *a, **k):
            f = get_jer(correct_map, jername, j, *a, **k)
            if "jetId" in j.fields:
                self._jer_calls["jets"] += 1
                return f
            self._jer_calls["t1"] += 1
            return ak.where(j.Genpt > 0, f, ak.ones_like(f))

        corr.get_JER = get_jer_matched
        try:
            return common_shifts(self, events)
        finally:
            corr.get_JER = get_jer

    # JetMET forward-jet mitigations (jme_fwd): |eta| ranges
    JME_JER_MATCHED_ETA = (2.5, 3.0)  # JER only for gen-matched jets
    JME_PT50_ETA = (2.5, 5.0)  # jets need pT > 50 GeV (HE 2.5-3 + HF 3-5 for 2022/2023)
    JME_PT_MIN = 50.0

    def common_shifts_jmefwd(self, events, isRealData):
        """common_shifts with the JetMET forward-jet mitigations (jme_fwd = "jer" / "full").
        correction.get_JER (MC) and correction.calc_T1_MET are replaced through the THREAD-LOCAL
        dispatch of _jme_dispatch (not by swapping the module functions per call: dask/lpc workers
        run 3 threads, and per-call swapping nested across threads, removing jets twice; found
        2026-12-06 in the first condor run). get_JER is called once for the analysis jets and once for
        the type-1 jets (Jet + CorrT1METJet; CorrT1METJet have Genpt = -1, so they are never smeared in
        2.5-3.0). Counters (jets touched) in self._jmefwd_stats for the tests."""
        _jme_dispatch_install()
        lo, hi = self.JME_JER_MATCHED_ETA
        plo, phi_ = self.JME_PT50_ETA
        st = self._jmefwd_stats = {"jer_calls": 0, "jer_jets": 0, "jer_off": 0,
                                   "t1_calls": 0, "t1_jets": 0, "t1_removed": 0}

        def get_jer_jme(get_jer, correct_map, jername, j, *a, **k):
            f = get_jer(correct_map, jername, j, *a, **k)
            aeta = abs(j.eta)
            off = (aeta >= lo) & (aeta < hi) & (j.Genpt <= 0)
            st["jer_calls"] += 1
            st["jer_jets"] += int(ak.count(f))
            st["jer_off"] += int(ak.sum(off))
            return ak.where(off, ak.ones_like(f), f)

        def calc_t1_jme(calc_t1, met_raw, met_nano, shifted_jets, campaign, *a, **k):
            st["t1_calls"] += 1
            if self.jme_fwd != "full":
                return calc_t1(met_raw, met_nano, shifted_jets, campaign, *a, **k)
            aeta = abs(shifted_jets["eta"])
            drop = (aeta >= plo) & (aeta < phi_) & (shifted_jets["pt"] < self.JME_PT_MIN)
            st["t1_jets"] += int(ak.count(aeta))
            st["t1_removed"] += int(ak.sum(drop))
            # remove the jet from the MET entirely: MET = -(sum of particles), so add its
            # muon-subtracted raw momentum back to the raw MET, and give it no type-1 term
            ptr = shifted_jets["pt_raw"] * (1.0 - shifted_jets["muonSubtrFactor"])
            phr = shifted_jets["phi_noMuRaw"]
            mx = met_raw.pt * np.cos(met_raw.phi) + ak.sum(ak.where(drop, ptr * np.cos(phr), 0.0), axis=-1)
            my = met_raw.pt * np.sin(met_raw.phi) + ak.sum(ak.where(drop, ptr * np.sin(phr), 0.0), axis=-1)
            raw2 = ak.zip({"pt": np.hypot(mx, my), "phi": np.arctan2(my, mx)})
            jets2 = ak.with_field(shifted_jets, ak.where(drop, 0.0, shifted_jets["pt_noMu_fullcorr"]),
                                  "pt_noMu_fullcorr")
            return calc_t1(raw2, met_nano, jets2, campaign, *a, **k)

        if getattr(_JME_TL, "active", False):
            raise RuntimeError("jme_fwd: dispatch already active in this thread")
        _JME_TL.active = True
        _JME_TL.get_JER = None if isRealData else get_jer_jme
        _JME_TL.calc_T1_MET = calc_t1_jme
        try:
            vetoed_events, shifts = common_shifts(self, events)
        finally:
            _JME_TL.active, _JME_TL.get_JER, _JME_TL.calc_T1_MET = False, None, None
        if self.jme_fwd == "full":
            for col, _ in shifts:
                j = col["Jet"]
                aeta = abs(j.eta)
                col["Jet"] = j[~((aeta >= plo) & (aeta < phi_) & (j.pt < self.JME_PT_MIN))]
        return vetoed_events, shifts

    def common_shifts_metvar(self, events):
        """common_shifts (nominal, run A) + the MET_VARIANTS type-1 PuppiMET versions as MET
        fields pt_<v> / phi_<v>. The flat type-1 jet list (Jet + CorrT1METJet per event, with
        pt = full-jet JEC pT, pt_noMu_JEC, pt_noMuL1, phi_noMuRaw, eta, EmEF) and its nominal
        JER factor are taken from the framework's own get_JER call; the type-1 sum is redone as
        in correction.calc_T1_MET (Summer22: smeared pt_noMu > 15, |eta| < 5.2, EmEF < 0.9).
        MET.metvar_diff = pt_all - framework MET pt (must be ~0)."""
        import BTVNanoCommissioning.utils.correction as corr

        get_jer = corr.get_JER
        cap = {}

        def get_jer_capture(correct_map, jername, j, *a, **k):
            f = get_jer(correct_map, jername, j, *a, **k)
            jersyst = a[0] if a else k.get("jersyst")
            if "jetId" not in j.fields and jersyst == "nom" and "t1" not in cap:
                cap["t1"] = {key: np.asarray(j[key]) for key in
                             ("pt", "eta", "pt_noMu_JEC", "pt_noMuL1", "phi_noMuRaw", "EmEF")}
                cap["f"] = np.asarray(f)
            return f

        events["zbzc_idx"] = np.arange(len(events))
        corr.get_JER = get_jer_capture
        try:
            vetoed_events, shifts = common_shifts(self, events)
        finally:
            corr.get_JER = get_jer
        if "t1" not in cap:
            raise RuntimeError("met_variants: type-1 jets not captured from get_JER")
        t1, fac = cap["t1"], cap["f"]
        nj = ak.to_numpy(ak.num(events.Jet))
        nc = ak.to_numpy(ak.num(events.CorrT1METJet))
        ntot = nj + nc
        if ntot.sum() != len(fac):
            raise RuntimeError(f"met_variants: {ntot.sum()} type-1 jets expected, {len(fac)} captured")
        ev = np.repeat(np.arange(len(events)), ntot)
        pos = np.arange(len(fac)) - np.repeat(np.cumsum(ntot) - ntot, ntot)
        is_c1 = pos >= np.repeat(nj, ntot)
        aeta, ptj = np.abs(t1["eta"]), t1["pt"]
        fwd = (aeta >= 2.5) & (aeta < 3.139)
        nofac = {
            "all": np.zeros(len(fac), bool),
            "noJERfwd": fwd,
            "noJERhighSF": (aeta >= 2.65) & (aeta < 2.964),
            "noJERsoftfwd": fwd & (ptj < 30),
            "noJERsoft": ptj < 30,
            "noJERcorrT1": is_c1,
            "noJER": np.ones(len(fac), bool),
        }
        raw = events.RawPuppiMET
        mx0 = ak.to_numpy(raw.pt * np.cos(raw.phi))
        my0 = ak.to_numpy(raw.pt * np.sin(raw.phi))
        cosp, sinp = np.cos(t1["phi_noMuRaw"]), np.sin(t1["phi_noMuRaw"])
        base = (aeta < 5.2) & (t1["EmEF"] < 0.9)
        idx = ak.to_numpy(vetoed_events.zbzc_idx)
        met = shifts[0][0]["MET"]
        for v, off in nofac.items():
            full = t1["pt_noMu_JEC"] * np.where(off, 1.0, fac)
            dpt = np.where(base & (full > 15.0), full - t1["pt_noMuL1"], 0.0)
            mx = mx0 - np.bincount(ev, dpt * cosp, len(events))
            my = my0 - np.bincount(ev, dpt * sinp, len(events))
            met[f"pt_{v}"] = np.hypot(mx, my)[idx]
            met[f"phi_{v}"] = np.arctan2(my, mx)[idx]
        met["metvar_diff"] = met["pt_all"] - met["pt"]
        shifts[0][0]["MET"] = met
        return vetoed_events, shifts

    def variant_jets(self, events, jpt, jeta, jid, ele_clean, mu_clean):
        """AK4 jets for a cut-study variant: select_jets with pT / |eta| / ID changed
        (lepton cleaning dR > 0.4). jid "tight": the NanoAODv12-fixed tight ID
        without the lepton-veto cuts (muEF, chEmEF < 0.8), i.e. jetId >= 2 for
        |eta| <= 2.7 (the only range used here)."""
        if jid == "lepveto":
            mask = jet_id(events, self._campaign, max_eta=jeta, min_pt=jpt)
        else:
            j = events.Jet
            mask = (j.pt > jpt) & (abs(j.eta) <= jeta) & (j.jetId >= 2)
        jets = events.Jet[mask]
        jets = jets[ak.all(jets.metric_table(ele_clean) > 0.4, axis=2)]
        jets = jets[ak.all(jets.metric_table(mu_clean) > 0.4, axis=2)]
        return jets

    def fill_mu_variants(self, output, events, isRealData, genw, trig_mu, req_met, req_jet, jets,
                         ele_clean, mu_clean):
        """
        muvar_* histograms: the Zmm selection redone for each MU_VARIANTS entry
        (one change w.r.t. MU_NOMINAL), at stage "Z" (trigger, two muons, OS, Z
        mass) and "final" (+ MET < met and >= 1 jet). Cut study (2026-11-15): the
        Z mass window (zlo, zhi), MET cut (met, None = none), jets (jpt, jeta,
        jid; variant_jets) and the loose tau veto (tau, both stages) can also be
        changed; n_jet / jet_pt / jet_eta use the variant's jets.
        Weights as in mc_sf (pileup x per-muon ID x iso SFs from puwei / muSFs x
        mu_trig), with the parts switched off by the variant. "nominal" must
        reproduce the Zmm channel of the main histograms; "prev" the analysis
        before 2026-11-08 (leading-muon trigger SF, muon pT > 25).
        """
        cand = events.Muon[events.Muon.tightId & mu_iso(events.Muon)]
        cand_raw = ak.with_field(cand, cand.pt_raw, "pt")
        # IsoMu24 trigger objects: muon, filter bits 1 (Iso) and 3 (1mu)
        to = events.TrigObj
        to = to[(to.id == 13) & ((to.filterBits & 2) > 0) & ((to.filterBits & 8) > 0)]
        met = ak.to_numpy(events.MET.pt)
        tau_veto = tau_veto_mask(events, ele_clean, mu_clean)
        nom_jets = (MU_NOMINAL["jpt"], MU_NOMINAL["jeta"], MU_NOMINAL["jid"])
        jet_cache = {nom_jets: jets}  # (jpt, jeta, jid) -> jets
        cache = {}  # (ss, sub, eta, zlo, zhi) -> selected-muon quantities
        for vname, change in MU_VARIANTS.items():
            s = dict(MU_NOMINAL, **change)
            jkey = (s["jpt"], s["jeta"], s["jid"])
            if jkey not in jet_cache:
                jet_cache[jkey] = self.variant_jets(events, *jkey, ele_clean, mu_clean)
            vjets = jet_cache[jkey]
            nj = ak.to_numpy(ak.num(vjets))
            vlead = ak.pad_none(vjets, 1, axis=1)[:, 0]
            v_met = np.ones(len(events), dtype=bool) if s["met"] is None else met < s["met"]
            v_final = v_met & (nj >= 1)
            key = (s["ss"], s["sub"], s["eta"], s["zlo"], s["zhi"])
            if key not in cache:
                mu = cand if s["ss"] else cand_raw
                mu = mu[(mu.pt > s["sub"]) & (abs(mu.eta) < s["eta"])]
                mu = mu[ak.argsort(mu.pt, ascending=False)]
                pad = ak.pad_none(mu, 2, axis=1)
                l0, l1 = pad[:, 0], pad[:, 1]
                z = l0 + l1
                base = ak.to_numpy(
                    ak.fill_none(
                        (ak.num(mu) >= 2)
                        & (l0.charge * l1.charge < 0)
                        & (z.mass > s["zlo"])
                        & (z.mass < s["zhi"]),
                        False,
                    )
                ) & trig_mu
                lead_pt = ak.to_numpy(ak.fill_none(l0.pt, 0.0))
                matched = ak.to_numpy(
                    ak.fill_none(ak.any(to.delta_r(l0) < 0.1, axis=1), False)
                )
                parts = None
                if not isRealData and base.any():
                    ev = events[base]
                    w = Weights(int(np.sum(base)))
                    puwei(ev.Pileup.nTrueInt, self.SF_map, w, False)
                    pu = w.weight()
                    idiso = np.ones(len(ev))
                    for lep in (l0[base], l1[base]):
                        wl = Weights(len(ev))
                        muSFs(lep, self.SF_map, wl, False, False)
                        idiso = idiso * wl.weight()
                    parts = dict(pu=pu, idiso=idiso,
                                 trig={m: self.mu_trig(l0[base], l1[base], m) for m in ("pair", "lead", "none")})
                cache[key] = (base, lead_pt, matched, l0, l1, z, parts)
            base, lead_pt, matched, l0, l1, z, parts = cache[key]
            sel_z = base & (lead_pt > s["lead"])
            if s["match"]:
                sel_z = sel_z & matched
            if s["tau"]:
                sel_z = sel_z & ~tau_veto
            if not sel_z.any():
                continue
            # weights of the base events, restricted to sel_z
            if isRealData:
                w = np.ones(int(np.sum(sel_z)))
            else:
                inb = sel_z[base]
                w = genw[sel_z] * parts["trig"][s["trig"]][inb]
                if s["pu"]:
                    w = w * parts["pu"][inb]
                if s["idiso"]:
                    w = w * parts["idiso"][inb]
            for stage in MU_STAGES:
                if stage == "Z":
                    m, ws = sel_z, w
                else:
                    keep = v_final[sel_z]
                    m, ws = sel_z & v_final, w[keep]
                if not m.any():
                    continue
                a0, a1, zz = l0[m], l1[m], z[m]
                common = dict(variant=vname, stage=stage, weight=ws)
                output["muvar_z_pt"].fill(pt=ak.to_numpy(zz.pt), **common)
                output["muvar_z_mass"].fill(mass=ak.to_numpy(zz.mass), **common)
                output["muvar_lep0_pt"].fill(pt=ak.to_numpy(a0.pt), **common)
                output["muvar_lep1_pt"].fill(pt=ak.to_numpy(a1.pt), **common)
                output["muvar_lep0_eta"].fill(eta=ak.to_numpy(a0.eta), **common)
                output["muvar_lep1_eta"].fill(eta=ak.to_numpy(a1.eta), **common)
                output["muvar_n_jet"].fill(n=nj[m], **common)
                output["muvar_met_pt"].fill(pt=met[m], **common)
                hj = m & (nj >= 1)
                if hj.any():
                    cj = dict(variant=vname, stage=stage, weight=ws[hj[m]])
                    output["muvar_jet_pt"].fill(pt=ak.to_numpy(vlead[hj].pt), **cj)
                    output["muvar_jet_eta"].fill(eta=ak.to_numpy(vlead[hj].eta), **cj)

    def postprocess(self, accumulator):
        return accumulator
