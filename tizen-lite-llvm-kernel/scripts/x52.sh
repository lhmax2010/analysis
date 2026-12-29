[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; false; }; } && cat > /tmp/x52.sh <<'EOF'
#!/bin/bash
# x52 (read-only, ~3 min): which file puts ssc-service into the .ks, and was SSC-service dropped from the X24UL product on purpose?
#  1 built rpms of product 1223.7 (package-groups, meta-tv, meta-generic, image-configurations): grep ssc in their files
#  2 the P4 sources of those packages (printed locally, no p4 grep limits): grep ssc
#  3 the release manifests in builddata of product 1218.8 / 1223.7 / 1229.5: is SSC-service listed?
set -u; P="p4 -c DEV-Toolchain-Tizen_Lite"; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
T=$(mktemp -d $G/x52-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x52.txt) 2>&1; cd $T
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T <<'PY'
import gzip, os, re, sys, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u, t=600: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
R = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/'
print('== 1 built rpms in product 1223.7: ssc in package-groups / meta-* / image-configurations')
b = R % '20261223.7' + 'repos/product/armv7l/packages/'
h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
raw = g(b + h); root = ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw)
want = [p for p in root.findall(C + 'package') if re.match(r'^(package-groups|meta-tv|meta-generic|meta-tv-tizenfx|image-configurations|version-tv)$', p.find(C + 'name').text)]
for p in want:
    n = p.find(C + 'name').text; u = p.find(C + 'location').get('href'); d = '%s/rpm_%s' % (T, n); os.makedirs(d, exist_ok=True)
    open(d + '.rpm', 'wb').write(g(b + u)); subprocess.run('cd %s && rpm2cpio ../%s | cpio -idmu --quiet 2>/dev/null' % (d, os.path.basename(d) + '.rpm'), shell=True)
    hits = subprocess.run('grep -rIn -i "ssc" %s | head -8' % d, shell=True, capture_output=True, text=True).stdout.strip()
    print('-- %s (%s): %s' % (n, os.path.basename(u), ('\n   ' + hits.replace(d + '/', '').replace('\n', '\n   ')) if hits else 'no ssc'))
    if n == 'package-groups' and hits:
        for f in sorted(set(x.split(':')[0] for x in hits.split('\n'))):
            t = open(f, errors='replace').read(); i = t.lower().find('ssc-service')
            if i >= 0:
                s = t.rfind('<group', 0, i); e = t.find('</id>', s) if s >= 0 else -1
                print('   group containing ssc-service in %s: %s' % (f.replace(d + '/', ''), re.sub(r'\s+', ' ', t[s:e + 5])[:200] if s >= 0 else '?'))
print('== 3 release manifests (builddata): is SSC-service listed?')
for r in ('20261218.8', '20261223.7', '20261229.5'):
    base = R % r
    try:
        idx = g(base + 'builddata/').decode('utf-8', 'replace'); subs = sorted(set(re.findall(r'href="([^"?/][^"]*/)"', idx)))
        found = []
        for sd in [s for s in subs if re.search(r'manifest|build', s)][:4]:
            try:
                li = g(base + 'builddata/' + sd).decode('utf-8', 'replace')
                for f in sorted(set(re.findall(r'href="([^"]+\.(?:xml|txt))"', li)))[:6]:
                    t = g(base + 'builddata/' + sd + f).decode('utf-8', 'replace')
                    ls = [l.strip()[:170] for l in t.split('\n') if 'SSC-service' in l and 'SSC-service-api' not in l]
                    found.append('%s%s: %s' % (sd, f, ls[:2] or 'not listed'))
            except Exception as e: found.append('%s: %s' % (sd, e))
        print('-- %s builddata dirs %s' % (r, subs[:10])); [print('   ' + x) for x in found]
    except Exception as e: print('-- %s: %s' % (r, e))
PY
echo "== 2 P4 sources: ssc in package-groups / meta-tv / meta-generic / image-configurations"
for p in 'PRODUCT_2027/SYSTEM/Tools/package-groups/...@14488042' 'PRODUCT_2027/SYSTEM/Tools/meta-tv/...@14523849' 'PLATFORM/COMMON/Profile/platform/upstream/meta-generic/...@14488020' 'PRODUCT_2027/SYSTEM/Tools/image-configurations/...@14488042'; do
  dp="//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/$p"; d=$T/src_$(echo "$p" | cut -d/ -f3 | tr -c 'a-z0-9-' _); mkdir -p $d
  n=0; for f in $($P files "$dp" 2>/dev/null | grep -v ' delete ' | sed 's/#.*//'); do o=$d/$(echo "${f##*/}"); $P print -q "$f${dp##*...}" > "$o" 2>/dev/null; n=$((n+1)); done
  h=$(grep -rIn -i 'ssc' $d | sed "s|$d/||" | head -6); echo "-- $p: $n files; ${h:-no ssc}" | sed 's/^/   /'; done
SP='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PLATFORM/CONNECTIVITY/ExternalSpeaker/SSC-service'
echo "== 4 SSC-service package at head: spec name, and the X24UL-relevant lines"; $P print -q "$SP/packaging/ssc-service.spec#head" 2>/dev/null | grep -n -E '^(Name|Version|Release|ExcludeArch|ExclusiveArch)|%if|profile|tv_product|1gb|lite' | head -15 | sed 's/^/   /'
echo X52_DONE
EOF
chmod +x /tmp/x52.sh && sha256sum /tmp/x52.sh | cut -c1-12 && bash /tmp/x52.sh
