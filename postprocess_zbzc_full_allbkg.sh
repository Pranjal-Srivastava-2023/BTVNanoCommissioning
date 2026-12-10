#!/bin/bash
# Full Summer22 run of the extra backgrounds (zbzc_run3_full_newbkg: single top t-/s-channel + tW, tt semilep, tt dilep
# ext1; workflow Zb_Zc_ratio_v2_jmefull, launched 2026-12-10 10:54) combined with the full JME-recipe run
# (zbzc_run3_full_v2jme) into zbzc_run3_full_v2jme_allbkg (make_zbzc_allbkg_combined.py: links + tt dilep v5-v2 + ext1
# summed). Then the usual chain on the combined run: standard plots of the 7 regions, SF up/down plots, compare
# (v1 = v2jme, v2 = allbkg), side-by-side plots + shape check (before / after the new backgrounds), new-background
# yields with full statistics (compare_zbzc_newbkg.py). Log: logs_zbzc_run3_full_v2jme_allbkg/postprocess.log.
# Run with the zbb-btv env active.
cd "$(dirname "$0")"
N=zbzc_run3_full_newbkg
R=zbzc_run3_full_v2jme_allbkg
D=hists_$R/Summer22
CMPD=$D/allbkg_vs_v2jme
LOG=logs_$R/postprocess.log
mkdir -p logs_$R
exec >> $LOG 2>&1
echo "$(date +%T) start"
python zbzc_condor_chunks.py status --run $N
python zbzc_condor_chunks.py merge --run $N
cat hists_$N/Summer22/event_check.txt
python make_zbzc_allbkg_combined.py $N $R
mkdir -p $CMPD
echo "$(date +%T) standard plots"
printf "%s\n" incl btagRobustParT_L btagRobustParT_M btagRobustParT_T ctagRobustParT_L ctagRobustParT_M ctagRobustParT_T \
  | xargs -P 3 -I{} sh -c 'ZBZC_RUN='$R' ZBZC_TAG={} python plot_zbzc_run3.py Summer22 > logs_'$R'/plot_{}.log 2>&1; echo "plot {} rc=$?"'
echo "$(date +%T) syst"
ZBZC_RUN=$R python plot_zbzc_syst.py Summer22 > logs_$R/syst.log 2>&1; echo "syst rc=$?"
echo "$(date +%T) compare v2jme -> allbkg"
ZBZC_V1_DIR=hists_zbzc_run3_full_v2jme/Summer22 ZBZC_V2_DIR=$D ZBZC_CMP_OUT=$D/compare_v1 python compare_zbzc_full_v2.py \
  > logs_$R/compare.log 2>&1; echo "compare rc=$?"
echo "$(date +%T) side-by-side plots + shape check"
export JMEFWD_RUNS="base:zbzc_run3_full_v2jme:JME recipe, DY + tt dilep + VV;full:$R:JME recipe + single top + tt semilep"
export JMEFWD_OUT=$CMPD
printf "%s\n" incl btagRobustParT_L btagRobustParT_M btagRobustParT_T ctagRobustParT_L ctagRobustParT_M ctagRobustParT_T \
  | xargs -P 3 -I{} sh -c 'python plot_zbzc_jmefwd_compare.py {} > logs_'$R'/cmpplot_{}.log 2>&1; echo "cmpplot {} rc=$?"'
python shape_zbzc_jmefwd.py > logs_$R/shape.log 2>&1; echo "shape rc=$?"
echo "$(date +%T) new-background yields, full statistics"
ZBZC_NEWBKG_DIR=hists_$N/Summer22 python compare_zbzc_newbkg.py > logs_$R/newbkg.log 2>&1; echo "newbkg rc=$?"
echo "$(date +%T) postprocess done"
