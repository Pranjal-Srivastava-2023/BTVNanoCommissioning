#!/bin/bash
# Launch the chunked condor run (zbzc_condor_chunks.py run ...) detached, inside the
# repo's Apptainer container (dask/lpc needs its htcondor bindings), like launch_era_run.sh.
# usage: ./launch_zbzc_full.sh <args for "zbzc_condor_chunks.py run">, e.g.
#        ./launch_zbzc_full.sh --run zbzc_run3_full --lanes 3
# driver log: logs_zbzc_full_driver_<host>_<time>.log (chunk logs + summary under logs_<run>/)
cd "$(dirname "$0")"
export X509_USER_PROXY=/uscms/home/psrivast/x509up_u10024
export COFFEA_IMAGE_FULL=$(realpath /cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-base-almalinux8:0.7.30-py3.10)
export APPTAINER_BINDPATH=/uscmst1b_scratch,/cvmfs,/cvmfs/grid.cern.ch/etc/grid-security:/etc/grid-security,/etc/condor/config.d/01_cmslpc_interactive,/usr/local/bin/cmslpc-local-conf.py:/usr/local/bin/cmslpc-local-conf.py.orig,.cmslpc-local-conf:/usr/local/bin/cmslpc-local-conf.py
LOG=logs_zbzc_full_driver_$(hostname -s)_$(date +%Y%m%d_%H%M).log
setsid nohup apptainer exec -B ${PWD}:/srv -B /uscms/home/psrivast:/uscms/home/psrivast --pwd /srv $COFFEA_IMAGE_FULL /bin/bash -c "
source /srv/.bashrc >/dev/null 2>&1
export X509_USER_PROXY=$X509_USER_PROXY
python -c 'import htcondor, BTVNanoCommissioning.workflows as w; print(\"env ok\", \"Zb_Zc_ratio_full\" in w.workflows)'
python -u zbzc_condor_chunks.py run $*
" > $LOG 2>&1 < /dev/null &
echo "$(date +%T) $(hostname -s) launched pid $! log $LOG"
