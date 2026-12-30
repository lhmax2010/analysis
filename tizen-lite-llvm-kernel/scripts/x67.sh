[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x67.sh <<'EOS'
#!/bin/bash
# x67 (read-only, ~3 min): the prebuilt objects are added only if kernel_build_mode (grep debug/perf/release in $(KDIR)/include/linux/
# vdlp_version.h) matches, no close_src dir exists, and $(LKM2K_PREBUILT)/<mode>/*.o_shipped exist. (1) vdlp_version.h in the kernel-devel
# of A (LLVM) vs MODS (GCC); (2) where LKM2K_PREBUILT / KNL_VERSION / KDIR / PROJ / close_src are defined; (3) how the spec calls make.
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X67_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
T=$(mktemp -d /tmp/x67.XXXX)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" <<'PY'
import gzip, os, re, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'A_LLVM': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_GCC': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-kernel-devel'][0]
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/kd.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio kd.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    fs = sorted(subprocess.run('cd %s && find . -name vdlp_version.h' % d, shell=True, capture_output=True, text=True).stdout.split())
    print('== 1 %s kernel-devel: vdlp_version.h files: %s' % (tag, fs))
    for f in fs:
        t = open(os.path.join(d, f), errors='replace').read().split('\n')
        print('   -- %s (%d lines); lines matching debug|perf|release:' % (f, len(t)))
        for l in [l for l in t if re.search(r'debug|perf|release', l)][:8]: print('      %s' % l[:170])
        print('      first lines: %s' % [l[:120] for l in t[:6]])
    for v in ('perf', 'release', 'debug'):
        a = os.path.join(d, 'usr/include/kernel_header/%s/include/config/auto.conf' % v)
        if os.path.exists(a): print('   %s auto.conf: %s' % (v, [l.strip() for l in open(a) if re.match(r'CONFIG_(CC_IS_CLANG|CC_IS_GCC|KASAN|LOCALVERSION|CC_VERSION_TEXT)', l)]))
PY
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
echo "== 2 definitions of LKM2K_PREBUILT / KNL_VERSION / KDIR / PROJ / close_src / VERIFIER_ENABLE / KASAN_ENABLE in mdp_core_mtk build files"
for f in $($P files "$MC/...@14573863" 2>/dev/null | sed 's/#.*//' | grep -E '/(Makefile[^/]*|Kbuild[^/]*|[^/]*\.mk|[^/]*\.spec|[^/]*\.sh)$' | grep -v prebuilt_obj | head -400); do
  t=$($P print -q "$f@=14601030" 2>/dev/null || $P print -q "$f@14573863"); h=$(echo "$t" | grep -n -E '(LKM2K_PREBUILT|KNL_VERSION|^ *KDIR|[^_]KDIR *[:?+]?=|^ *PROJ *[:?]?=|close_src|VERIFIER_ENABLE *[:?]?=|KASAN_ENABLE *[:?]?=|vdlp_version)' | head -12)
  [ -n "$h" ] && { echo "---- ${f#"$MC/"}"; echo "$h" | cut -c1-180 | sed 's/^/   /'; }; done
echo "== 3 spec build lines"
for s in $($P files "$MC/packaging/...@14573863" 2>/dev/null | sed 's/#.*//' | grep '\.spec$'); do echo "---- ${s#"$MC/"}"; $P print -q "$s@14573863" | grep -n -E 'make|KDIR|KERNEL|kernel_header|LLVM|CC=|clang|export|%build|%install|cp .*\.ko' | head -40 | cut -c1-180 | sed 's/^/   /'; done
echo X67_DONE
EOS
chmod +x /tmp/x67.sh && bash /tmp/x67.sh
