"""File list of the full Summer22 run v2 (2026-11-29, workflow Zb_Zc_ratio_full_v2).

= metadata/Zb_Zc_ratio_run3_Summer22_full.json (the first full run), with
  - the 14 files that timed out on root://cmsdcadisk.fnal.gov in the first run read via
    root://cmsxrootd.fnal.gov from the start (hists_zbzc_run3_full/Summer22/rerouted_files.txt);
  - SingleMuon_Run2022C (/SingleMuon/Run2022C-22Sep2023-v1/NANOAOD, runs 355862-356386, ~0.55 /fb):
    the start of 2022C, recorded before the Muon PD existed (Muon_Run2022C starts at run 356426,
    so the two do not overlap); same HLT_IsoMu24 trigger; not on FNAL disk -> cmsxrootd.

Output: metadata/Zb_Zc_ratio_run3_Summer22_full_v2.json
"""
import json
import subprocess

DAS = "/cvmfs/cms.cern.ch/common/dasgoclient"
SRC = "metadata/Zb_Zc_ratio_run3_Summer22_full.json"
OUT = "metadata/Zb_Zc_ratio_run3_Summer22_full_v2.json"
DISK = "root://cmsdcadisk.fnal.gov//dcache/uscmsdisk/store/"
XRD = "root://cmsxrootd.fnal.gov//store/"
SINGLEMU = "/SingleMuon/Run2022C-22Sep2023-v1/NANOAOD"
BAD = ["25afad1e-afaf-4121-ab09-8c9b3bf7ce93", "b8654b9a-c0fb-4118-9068-473d70b54c7b",
       "1a25b3dd-34a9-4437-acd1-0146964b8139", "fb8ca455-6aec-485f-ba37-2ad4c785cfbf",
       "0ce05172-85dd-4f8e-bb1f-f6ccf9c72df1", "19d4cefd-22f6-44eb-a4e4-2f6c82b4cedc",
       "9703a9bc-7fc1-4627-b915-8904a23d5882", "d711d65f-8a48-41bd-8b51-1a297dc71a97",
       "20751553-86ea-4586-b65f-f916a55b63f7", "4218ec24-0dd0-4a7c-b200-b0f9241f1ca2",
       "21045470-94a3-417d-8e4e-483eca3ab939", "4e05992f-fc60-4348-a53d-ba93672d2eaf",
       "5861a96d-29e8-4927-b698-890e5cf1bc02", "b45a8ff9-def1-41e6-975a-98875d0ee52f"]

fs = json.load(open(SRC))
n = 0
for ds, files in fs.items():
    for i, f in enumerate(files):
        if f.startswith(DISK) and any(b in f for b in BAD):
            files[i] = XRD + f[len(DISK):]
            n += 1
assert n == len(BAD), n
sm = sorted(subprocess.run([DAS, f"-query=file dataset={SINGLEMU}"], capture_output=True, text=True,
                           check=True).stdout.split())
fs["SingleMuon_Run2022C"] = ["root://cmsxrootd.fnal.gov/" + f for f in sm]
json.dump(fs, open(OUT, "w"), indent=1)
print(f"{n} files rerouted, SingleMuon_Run2022C {len(sm)} files; {sum(len(v) for v in fs.values())} files in "
      f"{len(fs)} datasets -> {OUT}")
