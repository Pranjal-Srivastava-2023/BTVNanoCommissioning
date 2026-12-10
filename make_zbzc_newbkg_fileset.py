"""20-file test of the extra Summer22 backgrounds the group asked for (2026-12-10).

Samples not yet in the full run (metadata/Zb_Zc_ratio_run3_Summer22_full_v2.json):
  tt semileptonic (TTtoLNu2Q), tt fully hadronic (TTto4Q): v5-v2 + ext1 (10 + 10 files)
  tt dileptonic ext1 only (the v5-v2 part is already in the full run): 20 files
  single top t-channel (top, antitop), s-channel (top, antitop), tW (top, antitop): 20 files each
ZH (H->bb, Z->ll) skipped for now: no cross-section yet.

Files are spread evenly over each DAS dataset (not the first 20), read via root://cmsxrootd.fnal.gov.
Per-file DAS event counts are stored next to the fileset (for the processed-events check).

Output: metadata/Zb_Zc_ratio_run3_Summer22_newbkg_20files.json (+ _nevents.json)

--full (2026-12-10, after the test): ALL files of single top (t-, s-channel, tW), tt semilep (v5-v2 + ext1) and
tt dilep ext1 (to be merged with the full run's tt dilep v5-v2); tt hadronic dropped (negligible in the test).
Output: metadata/Zb_Zc_ratio_run3_Summer22_newbkg_full.json (+ _nevents.json)
"""
import json
import subprocess
import sys

FULL = "--full" in sys.argv

DAS = "/cvmfs/cms.cern.ch/common/dasgoclient"
XRD = "root://cmsxrootd.fnal.gov/"
OUT = "metadata/Zb_Zc_ratio_run3_Summer22_newbkg_20files.json"
NFILES = 20
TAG = "Run3Summer22NanoAODv12-130X_mcRun3_2022_realistic_v5"

SAMPLES = {
    "TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8": ["-v2", "_ext1-v2"],
    "TTto4Q_TuneCP5_13p6TeV_powheg-pythia8": ["-v2", "_ext1-v2"],
    "TTto2L2Nu_TuneCP5_13p6TeV_powheg-pythia8": ["_ext1-v2"],
    "TBbarQ_t-channel_4FS_TuneCP5_13p6TeV_powheg-madspin-pythia8": ["-v2"],
    "TbarBQ_t-channel_4FS_TuneCP5_13p6TeV_powheg-madspin-pythia8": ["-v2"],
    "TBbartoLplusNuBbar-s-channel-4FS_TuneCP5_13p6TeV_amcatnlo-pythia8": ["-v2"],
    "TbarBtoLminusNuB-s-channel-4FS_TuneCP5_13p6TeV_amcatnlo-pythia8": ["-v2"],
    "TWminus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8": ["-v2"],
    "TbarWplus_DR_AtLeastOneLepton_TuneCP5_13p6TeV_powheg-pythia8": ["-v2"],
}


def das_files(dataset):
    out = subprocess.run([DAS, f"-query=file dataset={dataset} | grep file.name, file.nevents", "-json"],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for rec in json.loads(out):
        for f in rec["file"]:
            if "nevents" in f:
                rows.append((f["name"], f["nevents"]))
    return sorted(rows)


fs, nev = {}, {}
if FULL:
    OUT = "metadata/Zb_Zc_ratio_run3_Summer22_newbkg_full.json"
    SAMPLES.pop("TTto4Q_TuneCP5_13p6TeV_powheg-pythia8")
for proc, parts in SAMPLES.items():
    per = NFILES // len(parts)
    picked = []
    for part in parts:
        ds = f"/{proc}/{TAG}{part}/NANOAODSIM"
        rows = das_files(ds)
        if FULL:
            sel = rows
        else:
            step = len(rows) / per
            sel = [rows[int(i * step)] for i in range(per)]
        picked += sel
        print(f"{ds}: {len(rows)} files, picked {len(sel)} ({sum(n for _, n in sel)} events)")
    fs[proc] = [XRD + name for name, _ in picked]
    nev[proc] = sum(n for _, n in picked)

json.dump(fs, open(OUT, "w"), indent=1)
json.dump(nev, open(OUT.replace(".json", "_nevents.json"), "w"), indent=1)
print(f"{sum(len(v) for v in fs.values())} files in {len(fs)} datasets -> {OUT}")
