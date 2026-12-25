#!/bin/bash
# s112 (overnight chain, one paste): s108d core-tv round 3 (clang) -> c2 cleanup -> s111 GCC A/B for every changed package incl. core-tv
# -> s109d (core-tv TEST-ONLY shelve + y7 command) only if both gates pass. Each step stops the chain on failure.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
B=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/bin; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
sudo -v || exit 1; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
# s108d up to 6 times: after a failed run s113 records MECHANICAL fixes only (prototypes, extra parentheses, self-assign) and rebuilds;
# any other error stops the chain for the PM.
for it in 1 2 3 4 5 6; do
  echo "== s108d run $it (core-tv, clang)  $(date)"; bash $B/s108d.sh > /tmp/s108d.out 2>&1; grep -E '^(GBS_EXIT|   success|   GATE|STOP|OK   )' /tmp/s108d.out
  D=$(ls -1d $G/s108d-* | tail -1); [ -f $D/GATE_OK ] && break
  grep -q '^STOP' /tmp/s108d.out && { tail -n 40 /tmp/s108d.out; echo "S112_STOP at s108d (patch)"; exit 1; }
  python3 $B/s113_autofix.py; rc=$?
  [ $rc = 0 ] || { echo "-- s108d tail"; tail -n 70 /tmp/s108d.out; echo "S112_STOP at s108d run $it (s113 rc $rc: 2 = errors that need the PM, 3 = nothing mechanical)"; exit 1; }
done
[ -f $D/GATE_OK ] || { echo "S112_STOP: 6 runs without GATE_OK"; exit 1; }
echo "   auto edits recorded: $(cat $B/s108d_auto.jsonl 2>/dev/null | wc -l)"
echo "== c2 cleanup  $(date)"; bash $B/c2.sh > /tmp/c2.out 2>&1; grep -E 'free (before|after)' /tmp/c2.out
echo "== s111 (GCC A/B)  $(date)"; bash $B/s111.sh > /tmp/s111.out 2>&1; sed -n '/^== 1 sources/,$p' /tmp/s111.out | head -c 20000
S=$(ls -1d $G/s111-* | tail -1); [ -f $S/GCC_OK ] || { echo "S112_STOP at s111"; exit 1; }
echo "== s109d (shelve core-tv)  $(date)"; python3 $B/s109d.py 2>&1 | tee /tmp/s109d.out
echo "S112_DONE  $(date)"
