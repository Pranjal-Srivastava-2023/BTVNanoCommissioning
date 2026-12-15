#!/bin/bash
# Full-statistics MC map run (zbzc_run3_full_tageff = workflow Zb_Zc_ratio_v2_jmefull_eff, launched 2026-12-15 15:04):
# status + merge (event check vs DAS), the efficiency maps (make_zbzc_tageff.py, ~15 min) and their export for the
# method 1a weight (export_zbzc_tageff_maps.py -> src/BTVNanoCommissioning/data/ZbZc/tageff_maps_Summer22.json, read by
# workflow Zb_Zc_ratio_v2_jmefull_wsf). Log: logs_zbzc_run3_full_tageff/postprocess.log. Run with the zbb-btv env active.
cd "$(dirname "$0")"
R=zbzc_run3_full_tageff
D=hists_$R/Summer22
LOG=logs_$R/postprocess.log
mkdir -p logs_$R
exec >> $LOG 2>&1
echo "$(date +%T) start"
python zbzc_condor_chunks.py status --run $R
python zbzc_condor_chunks.py merge --run $R || { echo "merge FAILED"; exit 1; }
cat $D/event_check.txt
echo "$(date +%T) maps"
python make_zbzc_tageff.py $R > logs_$R/tageff.log 2>&1; echo "maps rc=$?"
python export_zbzc_tageff_maps.py $D/tageff/tageff_Summer22.json src/BTVNanoCommissioning/data/ZbZc/tageff_maps_Summer22.json
echo "$(date +%T) postprocess done"
