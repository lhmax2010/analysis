#!/bin/bash
# x12 (read-only): the 2 merge conflicts of s103. For each file: our KantSU2e change (base -> ours), the X24UL change (base -> X24UL),
# and the conflict regions of git merge-file (diff3 style), so the PM can resolve them by hand.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
P="p4 -c DEV-Toolchain-Tizen_Lite"; T=$(mktemp -d); trap 'rm -rf "${T:?}"' EXIT
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; exit 1; }
show() { # $1 KantSU2e shelve  $2 package dir name  $3 relative file  $4 X24UL depot dir  $5 X24UL CL
  local kf rev
  read kf rev < <($P describe -s -S $1 | sed -n "s|^\.\.\. \(//[^#]*/$2/$3\)#\([0-9]*\) .*|\1 \2|p")
  [ -n "$kf" ] || { echo "   STOP: $3 not in shelve $1"; return; }
  $P print -q "$kf#$rev" > $T/b; $P print -q "$kf@=$1" > $T/o; $P print -q "$4/$3@$5" > $T/t
  echo "==== $2/$3   KantSU2e base $kf#$rev, shelve $1, X24UL @$5"
  echo "-- ours (KantSU2e base -> our fix):"; diff -U2 $T/b $T/o | tail -n +3 | head -80
  echo "-- X24UL (KantSU2e base -> X24UL @$5), hunks overlapping ours only shown by the merge below; total changed lines: $(diff $T/b $T/t | grep -c '^[<>]')"
  echo "-- merge conflicts (<<<<<<< ours ||||||| base ======= X24UL >>>>>>>), with 3 lines before each:"
  git merge-file -p --diff3 -L ours -L base -L X24UL $T/o $T/b $T/t | awk '/^<<<<<<< /{s=1; for(i=NR-3;i<NR;i++) if(i>0) print b[i%4]} s{print} /^>>>>>>> /{s=0; print "   ..."} {b[NR%4]=$0}' | head -150
}
show 14585293 sim-module src/SIM_CA/SIM_Module/sim_module.c '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SECURITY/Security/sim-module' 14577135
show 14585299 tztv-ethernet-switch drivers/rtl8304mb/SDK/rtl8309n_asicdrv.c '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-ethernet-switch' 14488042
echo X12_DONE
