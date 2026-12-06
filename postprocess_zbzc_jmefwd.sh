#!/bin/bash
# JetMET forward-jet recipe test (2026-12-06), 3 condor runs on the same 20 files per sample:
#   zbzc_run3_20f_v2base (Zb_Zc_ratio_full_v2), zbzc_run3_20f_v2jmejer (MC only), zbzc_run3_20f_v2jmefull.
# Steps: status + merge (event check vs DAS) of each run; link the baseline data into the rule-1 run (data have no JER);
# brilcalc lumi of the baseline and full-recipe data (must be equal: same files); comparison plots for the 7 regions
# (plot_zbzc_jmefwd_compare.py, <= 3 in parallel). Log: logs_zbzc_run3_20f_jmefwd/postprocess.log
# Run with the zbb-btv env active (coffea, dasgoclient from cvmfs, apptainer for brilcalc).
cd "$(dirname "$0")"
LOG=logs_zbzc_run3_20f_jmefwd/postprocess.log
mkdir -p logs_zbzc_run3_20f_jmefwd
exec >> $LOG 2>&1
echo "$(date +%T) start"
for r in v2base v2jmejer v2jmefull; do
  only=""; [ $r = v2jmejer ] && only="--only DYto2L TTto2L2Nu WW WZ ZZ"
  python zbzc_condor_chunks.py status --run zbzc_run3_20f_$r $only
  python zbzc_condor_chunks.py merge --run zbzc_run3_20f_$r $only
  cat hists_zbzc_run3_20f_$r/Summer22/event_check.txt
done
for f in hists_zbzc_run3_20f_v2base/Summer22/zbzc_run3/zbzc_run3_{Muon,EGamma}_*.coffea; do
  ln -sf "$PWD/$f" hists_zbzc_run3_20f_v2jmejer/Summer22/zbzc_run3/
done
for r in v2base v2jmefull; do ZBZC_RUN=zbzc_run3_20f_$r python zbzc_lumi.py Summer22; done
cp hists_zbzc_run3_20f_v2base/Summer22/lumi.json hists_zbzc_run3_20f_v2jmejer/Summer22/lumi.json
python - <<'EOF'
import json
a = json.load(open("hists_zbzc_run3_20f_v2base/Summer22/lumi.json"))
b = json.load(open("hists_zbzc_run3_20f_v2jmefull/Summer22/lumi.json"))
print("lumi base", a["Zee"], a["Zmm"], "full", b["Zee"], b["Zmm"], "EQUAL" if (a["Zee"], a["Zmm"]) == (b["Zee"], b["Zmm"]) else "DIFFERENT")
EOF
echo "$(date +%T) plots"
printf "%s\n" incl btagRobustParT_L btagRobustParT_M btagRobustParT_T ctagRobustParT_L ctagRobustParT_M ctagRobustParT_T \
  | xargs -P 3 -I{} sh -c 'python plot_zbzc_jmefwd_compare.py {} > logs_zbzc_run3_20f_jmefwd/plot_{}.log 2>&1; echo "{} rc=$?"'
echo "$(date +%T) postprocess done"
