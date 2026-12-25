#!/bin/bash
# x26 (read-only, sudo for chroot objdump): drm under GCC - our source diff, the full REAL function list, and A/B disassembly of
# crtc_set_prop and mdp_drm_crtc_attach_property (addresses/offsets stripped), from the s111 RPMs.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; S=$(ls -1d $ROOT/gbs/s111-* | tail -1); W8=$(ls -1d $ROOT/gbs/s108-* | tail -1)
echo "== drm source diff (pristine root -> ours)"; T=$W8/src/mdp_drm_mtk; git -C $T diff -U1 $(git -C $T rev-list --max-parents=0 HEAD | head -1) HEAD | cut -c1-170
X=$S/tmp/x26; rm -rf "${X:?}"; mkdir -p $X/a $X/b
for v in a b; do r=$(ls $S/$v/GBS-ROOT/local/repos/lite/armv7l/RPMS/tztv-media-mtk-drm-tv-[0-9]*.armv7l.rpm | head -1); (cd $X/$v && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
KA=$(find $X/a -name mdp_drm.ko | head -1); KB=$(find $X/b -name mdp_drm.ko | head -1)
echo "== full REAL list (debug variant)"; python3 $ROOT/bin/x20_fn.py $KA $KB | grep -E 'REAL|differing'
R=$(ls -1d $S/b/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.* | head -1)
sudo cp $KA $R/tmp/x26_a.ko && sudo cp $KB $R/tmp/x26_b.ko || { echo "no build root"; exit 1; }
for f in crtc_set_prop mdp_drm_crtc_attach_property mdp_crtc_flip; do echo "== $f: disassembly A vs B (addresses stripped)"
  for v in a b; do sudo chroot $R /usr/bin/objdump -dr --no-show-raw-insn --disassemble=$f /tmp/x26_$v.ko 2>/dev/null | sed -n '/^[0-9a-f]* <'$f'>:/,/^$/p' \
    | sed -E 's/^ *[0-9a-f]+:\s*//; s/\b[0-9a-f]{3,8} <([^>+]+)(\+0x[0-9a-f]+)?>/<\1>/g; s/#-?[0-9]+\s*;\s*0x[0-9a-f]+/#imm/' > $X/$f.$v; done
  echo "   lines A $(wc -l < $X/$f.a)  B $(wc -l < $X/$f.b)"; diff $X/$f.a $X/$f.b | head -60 | sed 's/^/   /'; done
sudo rm -f $R/tmp/x26_a.ko $R/tmp/x26_b.ko; echo X26_DONE
