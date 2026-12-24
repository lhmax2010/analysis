#!/bin/bash
# x17 (read-only; sudo only for chroot into a kept s104 build root): last inputs for the s108 fix round. Output stays on the server.
#  A core-tv: real failing step   B demod: GCC branch + users of HAL_EXTERN_*, CONFIG_MSTAR_CHIP, RIU_WRITE_BYTE users, X26UD macros
#  C misc: whole Kbuild flag line; GCC default for -mvectorize-with-neon-quad (gcc -Q + asm with/without the flag, in a build root)
#  D vd_memps: what 14600291 changes, newer CLs, bpftool/libbpf/libLLVM.so.19 providers in base+product repos, product vd_memps files
#  E kernel defaults for unused-but-set-variable / cast-function-type(-strict)   F x17.py: per-site context for every other fix
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; W=$(ls -1d $ROOT/gbs/s104-* | tail -1); LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs; S=$W/src
P="p4 -c DEV-Toolchain-Tizen_Lite"; strip() { sed -E 's/^\[ *[0-9.]+s\] ?//'; }; echo "W $W"
echo "== A core-tv"; lf=$(ls $LG/fail/tztv-media-mtk-core-tv-*/log.txt | head -1)
strip < $lf | grep -nE ' error: |Error [0-9]+|\*\*\* \[' | grep -v '(ignored)' | awk '!s[$0]++' | head -15 | cut -c1-220 | sed 's/^/   /'
echo "   -- last 30 lines before 'RPM build errors'"; n=$(strip < $lf | grep -n -m1 'RPM build errors' | cut -d: -f1); strip < $lf | sed -n "$((n-30)),$((n-1))p" | cut -c1-220 | sed 's/^/   | /'
echo "== B demod"; D=$S/mdp_demod_mtk/X24UL
K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
echo "   kernel perf: $(grep -E '^CONFIG_(MSTAR_CHIP|MTK|ARCH_MEDIATEK|MSTAR)[A-Z_]*=' $K/usr/include/kernel_header/perf/include/config/auto.conf | head -5 | tr '\n' ' ')"
grep -n -E 'define[[:space:]]+(MSOS_TYPE_LINUX_KERNEL|DMD_ATSC_UTOPIA2?_EN)|MSOS_TYPE_LINUX_KERNEL|ccflags|EXTRA_CFLAGS' $D/Kbuild | head -6 | sed 's/^/   Kbuild: /'
echo "   -- drvDMD_ATSC.c 146-176"; sed -n '146,176p' $D/drvDMD_ATSC.c | cut -c1-190 | sed 's/^/   | /'
echo "   -- uses of HAL_EXTERN_ATSC_IOCTL_CMD / HAL_INTERN_ATSC_IOCTL_CMD / _DEFAULT_IOCTL_CMD in ATSC"; grep -n -E 'HAL_(EX|IN)TERN_ATSC_IOCTL_CMD|_DEFAULT_IOCTL_CMD' $D/drvDMD_ATSC.c | cut -c1-190 | sed 's/^/   /'
echo "   -- where HAL_EXTERN_* / HAL_INTERN_* are defined in the package"; grep -rn -E '^(MS_BOOL|static MS_BOOL)[[:space:]]+HAL_(EX|IN)TERN_(ATSC|DTMB|ISDBT)_IOCTL_CMD' $S/mdp_demod_mtk --include=*.c | sed "s|$S/||" | cut -c1-170 | head -8 | sed 's/^/   /'
grep -n -E 'drvDMD_|hal|HAL|Extern|EXTERN' $D/Kbuild | head -10 | sed 's/^/   Kbuild: /'
echo "   -- DTMB 60-70"; sed -n '60,70p' $D/drvDMD_DTMB.c | cut -c1-190 | sed 's/^/   | /'
echo "   -- RIU_WRITE_BYTE / RIU_READ_BYTE users in X22/demod_common.c (non-define)"; grep -n -E 'RIU_(WRITE|READ)_?BYTE|RIU_WRITE_BIT|RIU_WRITE_BYTE_MASK' $D/X22/demod_common.c | grep -v '#define' | cut -c1-150 | sed 's/^/   /' | head -30
echo "   -- X26UD demod_common.c 10-30"; sed -n '10,30p' $S/mdp_demod_mtk/X26UD/X22/demod_common.c | cut -c1-160 | sed 's/^/   | /'
echo "   -- dvbc prototypes"; grep -rn -E 'dmd_drv_dvbc_get_(freq_offset|sqi|agc)' $S/mdp_demod_mtk/X24UL | sed "s|$S/||" | cut -c1-160 | head -10 | sed 's/^/   /'
echo "== C misc"; sed -n '12,24p' $S/mdp_misc_mtk/X24UL/Kbuild | sed 's/^/   Kbuild| /'
R=""; for r in $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*; do sudo test -x $r/usr/bin/gcc && { R=$r; break; }; done; echo "   build root with gcc: ${R:-none}"
if [ -n "$R" ]; then sudo chroot $R /usr/bin/gcc --version 2>&1 | head -1 | sed 's/^/   /'
  sudo chroot $R /usr/bin/gcc -Q --help=target -march=armv7-a -marm -mfloat-abi=softfp -mfpu=neon 2>&1 | grep -E 'vectorize-with-neon' | sed 's/^/   gcc -Q: /'
  printf 'void f(unsigned char *restrict d, const unsigned char *restrict a, const unsigned char *restrict b, int n){for(int i=0;i<n;i++) d[i]=(a[i]*3+b[i]*5)>>3;}\nvoid g(int *restrict d, const int *restrict a, int n){for(int i=0;i<n;i++) d[i]=a[i]*7+1;}\n' | sudo tee $R/tmp/x17v.c >/dev/null
  for o in -O2 -Os; do for q in "" -mvectorize-with-neon-quad; do sudo chroot $R /usr/bin/gcc $o -march=armv7-a -marm -mfloat-abi=softfp -mfpu=neon $q -ffreestanding -S -o /tmp/x17v$o$q.s /tmp/x17v.c 2>&1 | head -2; done
    echo "   gcc $o asm with vs without -mvectorize-with-neon-quad: $(sudo cmp -s $R/tmp/x17v$o.s $R/tmp/x17v$o-mvectorize-with-neon-quad.s && echo IDENTICAL || echo DIFFERENT) (q-regs used: $(sudo grep -c 'q[0-9]' $R/tmp/x17v$o.s))"; done
  sudo rm -f $R/tmp/x17v*; fi
echo "== D vd_memps"; VD='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/CSP/vd_memps'
$P changes -m4 "$VD/...@>14488042" 2>&1 | cut -c1-150 | sed 's/^/   newer: /'
$P describe -du -S 14600291 2>&1 | sed -n '/^==== /,$p' | head -40 | cut -c1-170 | sed 's/^/   d| /'
NP="--noproxy *"; BU=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l
PU=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l
for u in $BU $PU; do pm=$(curl -s $NP $u/repodata/repomd.xml | grep -oE 'href="[^"]*primary.xml[^"]*"' | head -1 | sed 's/href="//;s/"$//'); [ -n "$pm" ] || { echo "   no repodata at $u"; continue; }
  curl -s $NP $u/$pm | { case $pm in *.gz) gunzip;; *.zst) zstd -dc;; *) cat;; esac; } > /tmp/x17p.xml
  echo "   $(basename $(dirname $u)) $(echo $u | grep -oE '20261223\.[0-9]'): bpftool pkgs: $(grep -oE '<name>[^<]*bpftool[^<]*</name>' /tmp/x17p.xml | sort -u | tr '\n' ' ') | libbpf: $(grep -oE '<name>[^<]*libbpf[^<]*</name>|rpm:entry name="libbpf\.so[^"]*"' /tmp/x17p.xml | sort -u | head -3 | tr '\n' ' ') | libLLVM.so.19 provided: $(grep -c 'name="libLLVM.so.19' /tmp/x17p.xml) | /usr/bin/bpftool files: $(grep -c '/usr/s\?bin/bpftool' /tmp/x17p.xml)"
  awk '/<name>vd_memps<\/name>/{f=1} f&&/<version /{print "   vd_memps in repo: "$0; exit}' /tmp/x17p.xml | cut -c1-160
  h=$(awk '/<name>vd_memps<\/name>/{f=1} f&&/<location href=/{print; exit}' /tmp/x17p.xml | grep -oE 'href="[^"]+"' | sed 's/href="//;s/"$//'); [ -n "$h" ] && rpm -qlp "$u/$h" 2>/dev/null | grep -E 'irq_storm|bpftool|bpftrace|libLLVM' | head -8 | sed 's/^/      /'; done
rm -f /tmp/x17p.xml
echo "== E kernel defaults"; KK=$K/usr/include/kernel_header/perf; grep -n -E 'unused-but-set-variable|cast-function-type|W=1|KBUILD_EXTRA_WARN' $KK/scripts/Makefile.extrawarn $KK/Makefile | head -12 | sed "s|$KK/||;s/^/   /"
rm -rf "${K:?}"
echo "== F per-site context"; python3 $ROOT/bin/x17.py
echo X17_DONE
