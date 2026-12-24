#!/bin/bash
# x17b (read-only): evidence for mdp_drm_crtc.c:956 (`type != A || type != B || type != C`, always true):
#  1 every use of the three property constants in mdp_drm_mtk; 2 the same condition in the other chip dirs; 3 p4 annotate + CL description
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; W=$(ls -1d $ROOT/gbs/s104-* | tail -1); M=$W/src/mdp_drm_mtk; P="p4 -c DEV-Toolchain-Tizen_Lite"
DP='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_drm_mtk'
echo "== 1 uses of the three constants (X24UL)"; grep -rn -E 'MDP_CRTC_PROP_(DP_ORDER|DP_POST_PATTERN|CVBS_DPMS)\b' $M/X24UL --include=*.[ch] | sed "s|$M/||" | cut -c1-200 | head -25 | sed 's/^/   /'
echo "== 2 the condition in every chip dir"; grep -rn -E 'type != MDP_CRTC_PROP_DP_ORDER|MDP_CRTC_PROP_CVBS_DPMS\)\)' $M --include=*.c | sed "s|$M/||" | cut -c1-220 | sed 's/^/   /'
for f in $(grep -rl -E 'type != MDP_CRTC_PROP_DP_ORDER' $M --include=*.c); do d=${f#$M/}; [ "${d%%/*}" = X24UL ] && continue
  echo "   -- $d"; cmp -s $f $M/X24UL/mdp_drm_crtc.c && echo "      identical to X24UL" || echo "      differs from X24UL: $(diff $f $M/X24UL/mdp_drm_crtc.c | grep -c '^[<>]') lines"; done
echo "== 3 p4 annotate X24UL/mdp_drm_crtc.c line 956 (@14568321)"
$P annotate -c -q "$DP/X24UL/mdp_drm_crtc.c@14568321" 2>/dev/null | sed -n '950,962p' | cut -c1-200 | sed 's/^/   /'
cl=$($P annotate -c -q "$DP/X24UL/mdp_drm_crtc.c@14568321" 2>/dev/null | sed -n '956p' | cut -d: -f1 | tr -dc 0-9)
[ -n "$cl" ] && { echo "   -- CL $cl"; $P describe -s $cl 2>/dev/null | sed -n '1,12p' | cut -c1-200 | sed 's/^/   | /'; }
$P filelog -m6 "$DP/X24UL/mdp_drm_crtc.c" 2>/dev/null | cut -c1-160 | sed 's/^/   log: /'
echo X17B_DONE
