"""Export the MC tagging-efficiency maps for the BTV method 1a weight (workflow option wsf_maps, 2026-12-15).

Reads make_zbzc_tageff.py's tageff_<campaign>.json and keeps what Zb_Zc_ratio.load_wsf_maps needs: pT / |eta| edges
and, per process group, "all" selected jets, WP and flavour: eff (nominal estimator: sample-weighted counts) and
n_raw_den (MC jets in the denominator, for the low-statistics fallback).
Usage: python export_zbzc_tageff_maps.py <tageff json> <output json>
  e.g. python export_zbzc_tageff_maps.py hists_zbzc_run3_full_tageff/Summer22/tageff/tageff_Summer22.json \
           src/BTVNanoCommissioning/data/ZbZc/tageff_maps_Summer22.json
"""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
J = json.load(open(src))
out = {"source": src, "run": J["run"], "campaign": J["campaign"], "definition": J["definition"],
       "pt_edges": J["pt_edges"], "abseta_edges": J["abseta_edges"], "maps": {}}
for g, d in J["maps"].items():
    out["maps"][g] = {"all": {wp: {f: {"eff": m["eff"], "n_raw_den": m["n_raw_den"]} for f, m in fd.items()}
                              for wp, fd in d["all"].items()}}
json.dump(out, open(dst, "w"), indent=0)
print("wrote", dst, "groups", list(out["maps"]))
