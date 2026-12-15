"""MC fileset for the b/c-tagging efficiency maps (workflow Zb_Zc_ratio_v2_jmefull_eff, 2026-12-15).

20-file test: the MC of the nominal Summer22 setup, 20 files per sample, no data (efficiencies are MC only):
  DY (5 LHE pT(ll) slices), TTto2L2Nu, WW, WZ, ZZ  <- metadata/Zb_Zc_ratio_run3_Summer22_20files_v2.json
  tW (TWminus, TbarWplus), TTtoLNu2Q              <- metadata/Zb_Zc_ratio_run3_Summer22_newbkg_20files.json
(single top t-/s-channel and tt hadronic left out: <= 0.02 % of the MC.)
-> metadata/Zb_Zc_ratio_run3_Summer22_tageff_20files.json
"""
import json

base = json.load(open("metadata/Zb_Zc_ratio_run3_Summer22_20files_v2.json"))
newbkg = json.load(open("metadata/Zb_Zc_ratio_run3_Summer22_newbkg_20files.json"))
out = {k: v for k, v in base.items() if not k.startswith(("Muon", "EGamma", "SingleMuon"))}
for k in (
    "TWminus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8",
    "TbarWplus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8",
    "TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8",
):
    out[k] = newbkg[k]
path = "metadata/Zb_Zc_ratio_run3_Summer22_tageff_20files.json"
json.dump(out, open(path, "w"), indent=1)
print(path, {k: len(v) for k, v in out.items()}, sum(map(len, out.values())), "files")
