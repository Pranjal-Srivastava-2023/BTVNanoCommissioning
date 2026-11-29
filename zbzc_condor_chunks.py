"""Full-statistics Zb_Zc_ratio run on LPC condor, in independent file chunks.

Same mechanism as the Run 2 QCD_sf eras (submit_qcd_sf_per_dataset.sh: runner.py with
--executor dask/lpc inside the repo's Apptainer container, one independent runner call
per piece), but the pieces are chunks of files instead of whole datasets, so one bad
chunk (stalled dask cluster, unreadable file) costs only that chunk: it is retried, and
if it still fails it is listed and everything else is kept.

Steps (all paths below <run dir> = hists_<run>/<campaign>):
  split  : <run dir>/chunks/<dataset>__cNNN.json, CHUNK files each (one dataset key)
  run    : every chunk without a .done marker, LANES runner calls in parallel, each
           with its own LPCCondorCluster (SCALEOUT workers), a TIMEOUT per try and up
           to TRIES tries. No --skipbadfiles and no structure validation (that one
           silently drops files on an XRootD timeout), so rc 0 = every file read.
           Outputs <run dir>/chunk_out/<chunk>/<chunk>.coffea, logs
           logs_<run>/<campaign>/chunks/<chunk>.try<N>.log, summary
           logs_<run>/<campaign>/chunks/summary.log, markers <run dir>/status/.
  merge  : per dataset, all chunks summed (processor.accumulate) into
           <run dir>/zbzc_run3/zbzc_run3_<dataset>.coffea (the layout of the 20-file
           runs, so the plot / deck scripts work unchanged); refuses a dataset with a
           missing chunk unless --partial. Event check: processed events (cutflow_raw
           "all") vs the DAS event count of the dataset -> <run dir>/event_check.txt.

Usage (run inside the container, see launch_zbzc_full.sh):
  python zbzc_condor_chunks.py split --json metadata/Zb_Zc_ratio_run3_Summer22_full.json
  python zbzc_condor_chunks.py run   [--lanes 3] [--only <dataset prefix> ...]
  python zbzc_condor_chunks.py status
  python zbzc_condor_chunks.py merge [--partial]
Common options: --run zbzc_run3_full --campaign Summer22 --wf Zb_Zc_ratio_full
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

p = argparse.ArgumentParser()
p.add_argument("step", choices=["split", "run", "status", "merge"])
p.add_argument("--run", default="zbzc_run3_full")
p.add_argument("--campaign", default="Summer22")
p.add_argument("--wf", default="Zb_Zc_ratio_full")
p.add_argument("--json", default=None)
p.add_argument("--chunk-files", type=int, default=30)
p.add_argument("--lanes", type=int, default=3)
p.add_argument("--scaleout", type=int, default=12)
p.add_argument("--memory", type=float, default=4.0)
p.add_argument("--timeout", type=int, default=7200)
p.add_argument("--tries", type=int, default=3)
p.add_argument("--only", nargs="*", default=None, help="dataset name prefixes")
p.add_argument("--partial", action="store_true")
args = p.parse_args()

YEAR = {"Summer22": "2022", "Summer22EE": "2022", "Summer23": "2023", "Summer23BPix": "2023"}
RD = f"hists_{args.run}/{args.campaign}"
LD = f"logs_{args.run}/{args.campaign}/chunks"
CH, ST, OUT = f"{RD}/chunks", f"{RD}/status", f"{RD}/chunk_out"
for d in (CH, ST, OUT, LD):
    os.makedirs(d, exist_ok=True)
SUMMARY = f"{LD}/summary.log"


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(SUMMARY, "a") as f:
        f.write(line + "\n")


def chunks():
    names = sorted(os.path.basename(f)[:-5] for f in glob.glob(f"{CH}/*.json"))
    if args.only:
        names = [n for n in names if any(n.startswith(o) for o in args.only)]
    return names


def dataset_of(chunk):
    return chunk.rsplit("__c", 1)[0]


if args.step == "split":
    if not args.json:
        sys.exit("split needs --json")
    if glob.glob(f"{CH}/*.json"):
        sys.exit(f"{CH} already has chunks; remove them first to re-split")
    fs = json.load(open(args.json))
    n = 0
    for ds, files in fs.items():
        for i in range(0, len(files), args.chunk_files):
            name = f"{ds}__c{i // args.chunk_files:03d}"
            json.dump({ds: files[i:i + args.chunk_files]}, open(f"{CH}/{name}.json", "w"), indent=1)
            n += 1
    json.dump({"source": args.json, "chunk_files": args.chunk_files,
               "files": {k: len(v) for k, v in fs.items()}}, open(f"{RD}/split.json", "w"), indent=1)
    log(f"split {args.json}: {sum(len(v) for v in fs.values())} files of {len(fs)} datasets "
        f"-> {n} chunks of <= {args.chunk_files} files in {CH}")

elif args.step == "run":
    todo = [c for c in chunks() if not os.path.exists(f"{ST}/{c}.done")]
    log(f"run: {len(todo)} chunks to do, {args.lanes} lanes, scaleout {args.scaleout}, "
        f"timeout {args.timeout}s, {args.tries} tries, workflow {args.wf}")

    def one(c):
        for t in range(1, args.tries + 1):
            start = time.time()
            logf = f"{LD}/{c}.try{t}.log"
            cmd = ["timeout", "--kill-after=120", str(args.timeout), "python", "-u", "runner.py",
                   "--wf", args.wf, "--json", f"{CH}/{c}.json",
                   "--year", YEAR[args.campaign], "--campaign", args.campaign,
                   "--executor", "dask/lpc", "--scaleout", str(args.scaleout),
                   "--memory", str(args.memory), "--retries", "3",
                   "--skip-structure-validation",
                   "--outputdir", OUT, "--output", f"{c}.coffea", "--overwrite"]
            with open(logf, "w") as lf:
                rc = subprocess.call(cmd, stdout=lf, stderr=subprocess.STDOUT)
            out = f"{OUT}/{c}/{c}.coffea"
            ok = rc == 0 and os.path.exists(out) and os.path.getmtime(out) >= start
            log(f"{c} try {t} rc={rc} {'OK' if ok else 'FAILED'} {int(time.time() - start)}s")
            if ok:
                open(f"{ST}/{c}.done", "w").write(logf + "\n")
                if os.path.exists(f"{ST}/{c}.failed"):
                    os.remove(f"{ST}/{c}.failed")
                return True
        open(f"{ST}/{c}.failed", "w").write(f"{args.tries} tries, last log {logf}\n")
        return False

    with ThreadPoolExecutor(args.lanes) as ex:
        res = list(ex.map(one, todo))
    log(f"run finished: {sum(res)} OK, {len(res) - sum(res)} FAILED of {len(res)}")
    log("ALL DONE")

elif args.step == "status":
    cs = chunks()
    done = [c for c in cs if os.path.exists(f"{ST}/{c}.done")]
    failed = [c for c in cs if os.path.exists(f"{ST}/{c}.failed")]
    print(f"{len(done)}/{len(cs)} done, {len(failed)} failed")
    for c in failed:
        print("  FAILED", c, open(f"{ST}/{c}.failed").read().strip())
    per = {}
    for c in cs:
        d = per.setdefault(dataset_of(c), [0, 0])
        d[1] += 1
        d[0] += c in done
    for d, (a, b) in per.items():
        print(f"  {a:3d}/{b:3d} {d}")



# our EOS copies (make_zbzc_run3_fileset.py EOS_COPIES) -> DAS dataset, files matched by name
EOS_DAS = {
    "/store/user/psrivast/zbzc_inputs/WW_Summer22":
        "/WW_TuneCP5_13p6TeV_pythia8/Run3Summer22NanoAODv12-130X_mcRun3_2022_realistic_v5-v2/NANOAODSIM",
}


def das_nevents(lfns):
    """{lfn: nevents} from DAS, one query per DAS dataset; the dataset name comes from
    the LFN: /store/{mc,data}/<A>/<B>/<TIER>/<VER>/... -> /<B>/<A>-<VER>/<TIER>, or
    from EOS_DAS for our EOS copies (matched by file name)."""
    out, copies = {}, {}
    dsets = set()
    for l in lfns:
        d = l.rsplit("/", 1)[0]
        if d in EOS_DAS:
            copies[l.rsplit("/", 1)[1]] = l
            dsets.add(EOS_DAS[d])
        else:
            dsets.add("/{1}/{0}-{3}/{2}".format(*l.split("/")[3:7]))
    for d in sorted(dsets):
        res = subprocess.run(["/cvmfs/cms.cern.ch/common/dasgoclient",
                              f"-query=file dataset={d} | grep file.name, file.nevents"],
                             capture_output=True, text=True)
        for line in res.stdout.split("\n"):
            w = line.split()
            if len(w) == 2:
                out[w[0]] = int(w[1])
                b = w[0].rsplit("/", 1)[1]
                if b in copies:
                    out[copies[b]] = int(w[1])
    return out


if args.step == "merge":
    from coffea import processor
    from coffea.util import load, save

    os.makedirs(f"{RD}/zbzc_run3", exist_ok=True)
    das_n = {}
    split = json.load(open(f"{RD}/split.json"))
    src = json.load(open(split["source"]))
    by_ds = {}
    for c in chunks():
        by_ds.setdefault(dataset_of(c), []).append(c)
    lines = ["dataset  processed_events  DAS_events  ratio  chunks"]
    for ds, cs in sorted(by_ds.items()):
        done = [c for c in cs if os.path.exists(f"{ST}/{c}.done")]
        if len(done) < len(cs) and not args.partial:
            print(f"SKIP {ds}: {len(done)}/{len(cs)} chunks done (use --partial)")
            continue
        out = processor.accumulate(load(f"{OUT}/{c}/{c}.coffea") for c in done)
        save(out, f"{RD}/zbzc_run3/zbzc_run3_{ds}.coffea")
        nproc = out[ds]["cutflow_raw"]["Zee"]["all"]
        # DAS event count of exactly the files that were merged
        files = [f for c in done for f in json.load(open(f"{CH}/{c}.json"))[ds]]
        lfns = ["/store/" + f.split("/store/", 1)[1] for f in files]
        nev, miss = das_nevents(lfns), 0
        ndas = sum(nev.get(l, 0) for l in lfns)
        miss = sum(l not in nev for l in lfns)
        ratio = nproc / ndas if ndas else float("nan")
        flag = "" if ndas and nproc == ndas and not miss else f"  <-- CHECK ({miss} files not in DAS)"
        lines.append(f"{ds}  {nproc}  {ndas}  {ratio:.6f}  {len(done)}/{len(cs)}{flag}")
        print(lines[-1], flush=True)
    open(f"{RD}/event_check.txt", "w").write("\n".join(lines) + "\n")
    print(f"wrote {RD}/event_check.txt")
