#!/bin/bash
# Full Summer22 analysis run with BTV fixed-WP method 1a (zbzc_run3_full_wsf, workflow Zb_Zc_ratio_v2_jmefull_wsf,
# efficiency maps data/ZbZc/tageff_maps_Summer22.json from the full map run zbzc_run3_full_tageff). One run gives both
# the leading-jet tag regions (as before) and the new all-jet regions (>= 1 selected jet tagged, MC x w_SF).
# Chain: merge + DAS check, lumi, standard plots of incl + 6 leading-jet + 6 all-jet regions, SF up/down plots,
# compare with the previous JME-recipe run (leading-jet regions should agree up to the added tW), and
# compare_zbzc_wsf.py (leading jet vs all jets, closure), make_zbzc_wsf_values.py (w_SF values). Log: logs_zbzc_run3_full_wsf/postprocess.log.
# Run with the zbb-btv env active.
cd "$(dirname "$0")"
R=zbzc_run3_full_wsf
D=hists_$R/Summer22
LOG=logs_$R/postprocess.log
mkdir -p logs_$R
exec >> $LOG 2>&1
echo "$(date +%T) start"
python zbzc_condor_chunks.py status --run $R
python zbzc_condor_chunks.py merge --run $R || { echo "merge FAILED"; exit 1; }
cat $D/event_check.txt
ZBZC_RUN=$R python zbzc_lumi.py Summer22
python - <<'EOF'
import json
a = json.load(open("hists_zbzc_run3_full_v2jme/Summer22/lumi.json"))
b = json.load(open("hists_zbzc_run3_full_wsf/Summer22/lumi.json"))
print("lumi v2jme", a["Zee"], a["Zmm"], "wsf", b["Zee"], b["Zmm"],
      "EQUAL" if (round(a["Zee"], 3), round(a["Zmm"], 3)) == (round(b["Zee"], 3), round(b["Zmm"], 3)) else "DIFFERENT")
EOF
REGS="incl"
for k in btag ctag; do for t in "" All; do for w in L M T; do REGS="$REGS ${k}${t}RobustParT_$w"; done; done; done
echo "$(date +%T) standard plots: $REGS"
printf "%s\n" $REGS \
  | xargs -P 3 -I{} sh -c 'ZBZC_RUN='$R' ZBZC_TAG={} python plot_zbzc_run3.py Summer22 > logs_'$R'/plot_{}.log 2>&1; echo "plot {} rc=$?"'
echo "$(date +%T) syst"
ZBZC_RUN=$R python plot_zbzc_syst.py Summer22 > logs_$R/syst.log 2>&1; echo "syst rc=$?"
echo "$(date +%T) compare v2jme -> wsf (leading-jet regions, expect only the tW difference)"
ZBZC_V1_DIR=hists_zbzc_run3_full_v2jme/Summer22 ZBZC_V2_DIR=$D ZBZC_CMP_OUT=$D/compare_v1 python compare_zbzc_full_v2.py \
  > logs_$R/compare.log 2>&1; echo "compare rc=$?"
echo "$(date +%T) leading jet vs all jets"
python compare_zbzc_wsf.py $D > logs_$R/wsf_vs_lead.log 2>&1; echo "wsf_vs_lead rc=$?"
echo "$(date +%T) w_SF values (BTV comparison)"
python make_zbzc_wsf_values.py $D > logs_$R/wsf_values.log 2>&1; echo "wsf_values rc=$?"
echo "$(date +%T) postprocess done"
