"""Combine the full Summer22 JME-recipe run with the extra backgrounds (2026-12-10).

  base: hists_zbzc_run3_full_v2jme/Summer22/zbzc_run3/   DY, tt dilep (v5-v2), WW, WZ, ZZ, data
  new : hists_<NEWRUN>/Summer22/zbzc_run3/               single top (t-, s-channel, tW), tt semilep, tt dilep ext1
  out : hists_<OUTRUN>/Summer22/zbzc_run3/

Every base and new dataset is symlinked, except tt dilep: base (v5-v2) and new (ext1) are summed with
processor.accumulate into one output, so its sumw is the sum of both parts and xsec * lumi / sumw normalises the
combined sample (2x the statistics, same expected yield). lumi*.json are copied from the base run (same data).
Same workflow (Zb_Zc_ratio_v2_jmefull) and code for both runs (no change in src/ since 7a7b6c5).

Usage: python make_zbzc_allbkg_combined.py [NEWRUN] [OUTRUN]
       default NEWRUN = zbzc_run3_full_newbkg, OUTRUN = zbzc_run3_full_v2jme_allbkg
"""
import glob
import os
import shutil
import sys

from coffea import processor
from coffea.util import load, save

NEWRUN = sys.argv[1] if len(sys.argv) > 1 else "zbzc_run3_full_newbkg"
OUTRUN = sys.argv[2] if len(sys.argv) > 2 else "zbzc_run3_full_v2jme_allbkg"
BASE = "hists_zbzc_run3_full_v2jme/Summer22"
NEW = f"hists_{NEWRUN}/Summer22"
OUT = f"hists_{OUTRUN}/Summer22"
TT = "TTto2L2Nu_TuneCP5_13p6TeV_powheg-pythia8"

os.makedirs(f"{OUT}/zbzc_run3", exist_ok=True)
for f in glob.glob(f"{BASE}/lumi*.json"):
    shutil.copy(f, OUT)
files = {}
for d in (BASE, NEW):
    for f in sorted(glob.glob(f"{d}/zbzc_run3/zbzc_run3_*.coffea")):
        files.setdefault(os.path.basename(f), []).append(f)
lines = [f"combined {BASE} + {NEW} -> {OUT}"]
for name, src in sorted(files.items()):
    dst = f"{OUT}/zbzc_run3/{name}"
    if os.path.lexists(dst):
        os.remove(dst)
    if len(src) == 1:
        os.symlink(os.path.relpath(src[0], os.path.dirname(dst)), dst)
        lines.append(f"link  {name} <- {src[0]}")
        continue
    assert name == f"zbzc_run3_{TT}.coffea", src  # only tt dilep exists in both runs
    outs = [load(f) for f in src]
    tot = processor.accumulate(outs)
    save(tot, dst)
    n = [o[TT]["cutflow_raw"]["Zee"]["all"] for o in outs]
    lines.append(f"merge {name}: events {' + '.join(map(str, n))} = {tot[TT]['cutflow_raw']['Zee']['all']}, sumw "
                 f"{' + '.join('%.6g' % o[TT]['sumw'] for o in outs)} = {tot[TT]['sumw']:.6g}")
open(f"{OUT}/combined.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
