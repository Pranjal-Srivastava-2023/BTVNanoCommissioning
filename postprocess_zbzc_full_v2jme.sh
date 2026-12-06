#!/bin/bash
# Full Summer22 run with the JetMET forward-jet recipe as nominal (zbzc_run3_full_v2jme = workflow Zb_Zc_ratio_v2_jmefull,
# launched 2026-12-06 16:43). Reference: the full run v2 (zbzc_run3_full_v2, same files and setup without the recipe).
# Steps: status + merge (event check vs DAS); brilcalc lumi (must equal v2: 7986.7 / 7979.0 /pb); standard plots of
# the 7 regions (plot_zbzc_run3.py, for the kinematics deck); SF up/down plots (plot_zbzc_syst.py); v2 vs v2+JME
# numbers (compare_zbzc_full_v2.py with v1 = v2); side-by-side v2 / v2+JME plots (plot_zbzc_jmefwd_compare.py, two
# columns) and the shape check (shape_zbzc_jmefwd.py) into hists_zbzc_run3_full_v2jme/Summer22/jmefwd_vs_v2/.
# Log: logs_zbzc_run3_full_v2jme/postprocess.log. Run with the zbb-btv env active.
cd "$(dirname "$0")"
R=zbzc_run3_full_v2jme
D=hists_$R/Summer22
CMPD=$D/jmefwd_vs_v2
LOG=logs_$R/postprocess.log
mkdir -p logs_$R $CMPD
exec >> $LOG 2>&1
echo "$(date +%T) start"
python zbzc_condor_chunks.py status --run $R
python zbzc_condor_chunks.py merge --run $R
cat $D/event_check.txt
ZBZC_RUN=$R python zbzc_lumi.py Summer22
python - <<'EOF'
import json
a = json.load(open("hists_zbzc_run3_full_v2/Summer22/lumi.json"))
b = json.load(open("hists_zbzc_run3_full_v2jme/Summer22/lumi.json"))
print("lumi v2", a["Zee"], a["Zmm"], "v2jme", b["Zee"], b["Zmm"],
      "EQUAL" if (round(a["Zee"], 3), round(a["Zmm"], 3)) == (round(b["Zee"], 3), round(b["Zmm"], 3)) else "DIFFERENT")
EOF
echo "$(date +%T) standard plots"
printf "%s\n" incl btagRobustParT_L btagRobustParT_M btagRobustParT_T ctagRobustParT_L ctagRobustParT_M ctagRobustParT_T \
  | xargs -P 3 -I{} sh -c 'ZBZC_RUN='$R' ZBZC_TAG={} python plot_zbzc_run3.py Summer22 > logs_'$R'/plot_{}.log 2>&1; echo "plot {} rc=$?"'
echo "$(date +%T) syst"
ZBZC_RUN=$R python plot_zbzc_syst.py Summer22 > logs_$R/syst.log 2>&1; echo "syst rc=$?"
echo "$(date +%T) compare v2 -> v2jme"
ZBZC_V1_DIR=hists_zbzc_run3_full_v2/Summer22 ZBZC_V2_DIR=$D ZBZC_CMP_OUT=$D/compare_v1 python compare_zbzc_full_v2.py \
  > logs_$R/compare.log 2>&1; echo "compare rc=$?"
echo "$(date +%T) side-by-side plots + shape check"
export JMEFWD_RUNS="base:zbzc_run3_full_v2:v2 (no JME forward-jet recipe);full:$R:v2 + JME forward-jet recipe"
export JMEFWD_OUT=$CMPD
printf "%s\n" incl btagRobustParT_L btagRobustParT_M btagRobustParT_T ctagRobustParT_L ctagRobustParT_M ctagRobustParT_T \
  | xargs -P 3 -I{} sh -c 'python plot_zbzc_jmefwd_compare.py {} > logs_'$R'/cmpplot_{}.log 2>&1; echo "cmpplot {} rc=$?"'
python shape_zbzc_jmefwd.py > logs_$R/shape.log 2>&1; echo "shape rc=$?"
echo "$(date +%T) postprocess done"
