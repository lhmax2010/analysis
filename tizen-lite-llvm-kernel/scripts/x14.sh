#!/bin/bash
# x14 (sudo; changes only the failed s102c build root): find ALL kernel compile errors at once.
# In the build root kept by the failed s102c, run the same in-tree kernel make (LLVM=1 LLVM_IAS=1, .config of X24UL debug already there)
# with -k as the build user (numeric uid:gid from the root's passwd), and list every error (file:line + message) and the error count per file. Output stays on the server.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel
W=$(ls -1d $ROOT/gbs/s102c-* | tail -1); R=$W/T/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; K=/home/abuild/rpmbuild/BUILD/tztv-kernel-1/linux-6.12
sudo test -f $R$K/.config || { echo "STOP: no configured kernel tree in $R$K"; exit 1; }
echo "W $W  config: $(sudo grep -E '^CONFIG_(CC_VERSION_TEXT|MLGO)=' $R$K/.config | tr '\n' ' ')"
for m in proc sys dev dev/pts; do mountpoint -q $R/$m || sudo mount --bind /$m $R/$m; done
T0=$(date +%s)
UG=$(sudo awk -F: '$1=="abuild"{print $3":"$4}' $R/etc/passwd); [ -n "$UG" ] || UG=0:0; echo "   build user uid:gid $UG"
sudo chroot --userspec=$UG $R /bin/bash -c "export HOME=/home/abuild; cd $K && env LLVM=1 LLVM_IAS=1 make -k -j$(nproc) > /tmp/x14_make.log 2>&1; echo \$? > /tmp/x14_rc"
for m in dev/pts dev sys proc; do mountpoint -q $R/$m && sudo umount $R/$m; done
L=$R/tmp/x14_make.log; echo "make -k exit $(sudo cat $R/tmp/x14_rc)  minutes $(( ($(date +%s)-T0)/60 ))  log $L"
echo "== errors per file"
sudo grep -E '^[^ ]+:[0-9]+:[0-9]+: error:' $L | cut -d: -f1 | sort | uniq -c | sort -rn | head -40
echo "== error lines (unique, first 80)"
sudo grep -E '^[^ ]+:[0-9]+:[0-9]+: error:' $L | awk '!s[$0]++' | head -80 | cut -c1-230
echo "== other fatal lines (linker / make) first 20"
sudo grep -E 'ld.lld: error|undefined symbol|\*\*\* \[' $L | awk '!s[$0]++' | head -20 | cut -c1-230
echo X14_DONE
