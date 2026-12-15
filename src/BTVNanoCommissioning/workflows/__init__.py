from functools import partial

# Validation
from BTVNanoCommissioning.workflows.validation import (
    NanoProcessor as ValidationProcessor,
)

# TTbar
from BTVNanoCommissioning.workflows.ttsemilep_valid_sf import (
    NanoProcessor as TTsemilepValidSFProcessor,
)
from BTVNanoCommissioning.workflows.ttdilep_valid_sf import (
    NanoProcessor as TTdilepValidSFProcessor,
)
from BTVNanoCommissioning.workflows.sf_ttdilep_kin import (
    NanoProcessor as TTdilepKinSFProcessor,
)
from BTVNanoCommissioning.workflows.sf_ttsemilep_tnp import (
    NanoProcessor as TTsemilepTnPSFProcessor,
)

# C-tag
from BTVNanoCommissioning.workflows.ctag_emdileptt_valid_sf import (
    NanoProcessor as CTAGEMDilepttValidSFProcessor,
)
from BTVNanoCommissioning.workflows.ctag_dileptt_valid_sf import (
    NanoProcessor as CTAGDilepttValidSFProcessor,
)
from BTVNanoCommissioning.workflows.ctag_Wctt_valid_sf import (
    NanoProcessor as CTAGWcTTValidSFProcessor,
)
from BTVNanoCommissioning.workflows.ctag_DY_valid_sf import (
    NanoProcessor as CTAGDYValidSFProcessor,
)

# QCD
from BTVNanoCommissioning.workflows.QCD_validation import (
    NanoProcessor as QCDValidProcessor,
)
from BTVNanoCommissioning.workflows.Zb_Zc_ratio import (
    NanoProcessor as ZbZcRatioProcessor,
)
from BTVNanoCommissioning.workflows.QCD_soft_mu_validation import (
    NanoProcessor as QCDsmuValidProcessor,
)

# BTA - for SFs
from BTVNanoCommissioning.workflows.BTA_producer import (
    NanoProcessor as BTA_processor,
)
from BTVNanoCommissioning.workflows.BTA_ttbar_producer import (
    NanoProcessor as BTA_ttbar_processor,
)  # ttbar - kinFit

## QG
from BTVNanoCommissioning.workflows.dijet import (
    NanoProcessor as QGtagDijetProcessor,
)
from BTVNanoCommissioning.workflows.photonjet import (
    NanoProcessor as QGtagPhotonjetProcessor,
)

## Example
from BTVNanoCommissioning.workflows.example import (
    NanoProcessor as ExampleProcessor,
)

## SFl DY+Jets
from BTVNanoCommissioning.workflows.DY_sfl import (
    NanoProcessor as NegTagDYValidSFProcessor,
)

# FIXME - make names more systematic?
workflows = {}
workflows["validation"] = ValidationProcessor

# TTBar
workflows["ttdilep_sf"] = partial(TTdilepValidSFProcessor, selectionModifier="tt_dilep")
workflows["ttsemilep_sf"] = partial(
    TTsemilepValidSFProcessor, selectionModifier="tt_semilep"
)
workflows["sf_ttdilep_kin"] = TTdilepKinSFProcessor

workflows["c_ttsemilep_sf"] = partial(
    TTsemilepValidSFProcessor, selectionModifier="c_tt_semilep"
)
workflows["emctag_ttdilep_sf"] = CTAGEMDilepttValidSFProcessor
workflows["ctag_ttdilep_sf"] = partial(
    CTAGDilepttValidSFProcessor, selectionModifier="dilepttM"
)
workflows["ectag_ttdilep_sf"] = partial(
    CTAGDilepttValidSFProcessor, selectionModifier="dilepttE"
)
workflows["ctag_ttsemilep_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="semittM"
)
workflows["ctag_ttsemilep_noMuVeto_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="semittM_noMuVeto"
)
workflows["ectag_ttsemilep_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="semittE"
)

workflows["sf_ttsemilep_tnp"] = TTsemilepTnPSFProcessor

# QCD
workflows["QCD_sf"] = QCDValidProcessor
workflows["QCD_smu_sf"] = QCDsmuValidProcessor
workflows["Zb_Zc_ratio"] = ZbZcRatioProcessor  # AK4 jets
workflows["Zb_Zc_ratio_AK8"] = partial(ZbZcRatioProcessor, jet="AK8")
workflows["Zb_Zc_ratio_1jet"] = partial(ZbZcRatioProcessor, njet_exact=1)  # Z + exactly 1 AK4 jet
workflows["Zb_Zc_ratio_nojer"] = partial(ZbZcRatioProcessor, jer_smear=False)  # MC without JER smearing (MET study)
# cut-study decks 2026-11-16 (base = 2026-11-08 3-tagger setup + DY Z pT weights; one change each)
_zpt = dict(zpt_reweight=True, mu_variants=False)
workflows["Zb_Zc_ratio_zpt"] = partial(ZbZcRatioProcessor, **_zpt)
workflows["Zb_Zc_ratio_zpt_mupt30"] = partial(ZbZcRatioProcessor, mu_pt_min=30.0, **_zpt)
workflows["Zb_Zc_ratio_zpt_mueta21"] = partial(ZbZcRatioProcessor, mu_eta_max=2.1, **_zpt)
workflows["Zb_Zc_ratio_zpt_tauveto"] = partial(ZbZcRatioProcessor, tau_veto=True, **_zpt)
# MET > 50 study 2026-11-16: zpt setup + JME PuppiMET XY correction, with / without MC JER smearing
workflows["Zb_Zc_ratio_metxy"] = partial(ZbZcRatioProcessor, met_xy=True, **_zpt)
workflows["Zb_Zc_ratio_metxy_nojer"] = partial(ZbZcRatioProcessor, met_xy=True, jer_smear=False, **_zpt)
workflows["Zb_Zc_ratio_metxy_jermatched"] = partial(ZbZcRatioProcessor, met_xy=True, jer_met="matched", **_zpt)
workflows["Zb_Zc_ratio_metvar"] = partial(ZbZcRatioProcessor, met_xy=True, met_variants=True, **_zpt)  # MET > 50 Phase 2
# full Summer22 run (2026-11-29): run A setup (official recommendations, muon pT > 26, MET XY, JER in jets and
# MET, DY Z pT weights) with RobustParT L only + SF up/down variations (sys_* histograms)
workflows["Zb_Zc_ratio_full"] = partial(
    ZbZcRatioProcessor, met_xy=True, taggers=("RobustParT",), tag_wps=("L",), syst_sf=True, **_zpt
)
# full Summer22 run v2 (2026-11-29): as Zb_Zc_ratio_full, + RobustParT M and T, + DY Z pT weights derived after
# all cuts from the full run (data/ZbZc/zpt_weights_run3_zjet.json, Summer22 only)
from BTVNanoCommissioning.workflows.Zb_Zc_ratio import ZPT_WEIGHTS_ZJET as _ZPT_ZJET

workflows["Zb_Zc_ratio_full_v2"] = partial(
    ZbZcRatioProcessor, met_xy=True, taggers=("RobustParT",), tag_wps=("L", "M", "T"), syst_sf=True,
    zpt_file=_ZPT_ZJET, **_zpt
)
# JetMET forward-jet mitigations on top of v2 (2026-12-06, 20-file test): JER only for gen-matched jets in
# 2.5 <= |eta| < 3 ("jer"), + jets with pT < 50 GeV in 2.5 <= |eta| < 5 removed from jets and MET ("full")
for _m in ("jer", "full"):
    workflows[f"Zb_Zc_ratio_v2_jme{_m}"] = partial(
        ZbZcRatioProcessor, met_xy=True, taggers=("RobustParT",), tag_wps=("L", "M", "T"), syst_sf=True,
        zpt_file=_ZPT_ZJET, jme_fwd=_m, **_zpt
    )
# 2026-12-15: nominal (v2 + JME forward-jet recipe "full") + MC b/c-tagging efficiency maps (tageff histograms)
workflows["Zb_Zc_ratio_v2_jmefull_eff"] = partial(
    ZbZcRatioProcessor, met_xy=True, taggers=("RobustParT",), tag_wps=("L", "M", "T"), syst_sf=True,
    zpt_file=_ZPT_ZJET, jme_fwd="full", tag_eff=True, **_zpt
)
# 2026-12-15: nominal + BTV method 1a with the tag status of all selected jets (regions b/ctagAll<T>_<WP>), maps from
# the full MC map run (data/ZbZc/tageff_maps_Summer22.json); "_wsf20f": same with the 20-file test maps (tests only)
from BTVNanoCommissioning.workflows.Zb_Zc_ratio import TAGEFF_MAPS as _MAPS, TAGEFF_MAPS_20F as _MAPS20

for _n, _f in (("wsf", _MAPS), ("wsf20f", _MAPS20)):
    workflows[f"Zb_Zc_ratio_v2_jmefull_{_n}"] = partial(
        ZbZcRatioProcessor, met_xy=True, taggers=("RobustParT",), tag_wps=("L", "M", "T"), syst_sf=True,
        zpt_file=_ZPT_ZJET, jme_fwd="full", wsf_maps=_f, **_zpt
    )

# W+c
workflows["ctag_Wc_sf"] = partial(CTAGWcTTValidSFProcessor, selectionModifier="WcM")
workflows["ctag_Wc_noMuVeto_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="WcM_noMuVeto"
)
workflows["ectag_Wc_sf"] = partial(CTAGWcTTValidSFProcessor, selectionModifier="WcE")
workflows["ctag_Wc_WP_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="cutbased_WcM"
)
workflows["ectag_Wc_WP_sf"] = partial(
    CTAGWcTTValidSFProcessor, selectionModifier="cutbased_WcE"
)

# DY
workflows["ctag_DY_sf"] = partial(CTAGDYValidSFProcessor, selectionModifier="DYM_ctag")
workflows["ectag_DY_sf"] = partial(CTAGDYValidSFProcessor, selectionModifier="DYE_ctag")


# QG
workflows["QG_DY"] = partial(CTAGDYValidSFProcessor, selectionModifier="QG")
workflows["QG_dijet"] = partial(QGtagDijetProcessor, selectionModifier="DiPFJetAve")
workflows["QG_zerobias"] = partial(QGtagDijetProcessor, selectionModifier="ZB")
workflows["QG_pfjet"] = partial(QGtagDijetProcessor, selectionModifier="PFJet")
workflows["QG_photonjet"] = QGtagPhotonjetProcessor

# DY light jet SF with negative tag method
workflows["DY_sfl"] = partial(NegTagDYValidSFProcessor, selectionModifier="DYM")
workflows["eDY_sfl"] = partial(NegTagDYValidSFProcessor, selectionModifier="DYE")

# Tutorial
workflows["example"] = ExampleProcessor

# BTA producers
workflows["BTA"] = BTA_processor
workflows["BTA_addPFMuons"] = partial(BTA_processor, addPFMuons=True)
workflows["BTA_addAllTracks"] = partial(BTA_processor, addAllTracks=True)
workflows["BTA_ttbar"] = BTA_ttbar_processor

__all__ = ["workflows"]
