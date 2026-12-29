[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c $C4 login"; false; }; } && {
W=/tmp/x46; rm -rf "${W:?}"; mkdir -p $W; cd $W
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
echo "== 1 HQ shelve 14607530 vs our Custom MLGO shelve 14604996, file by file"
FL=$( ($P describe -s -S 14607530; $P describe -s -S 14604996) | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p' | sort -u)
nd=0; for dp in $FL; do rel=${dp#"$VX/"}; $P print -q "$dp@=14607530" > a 2>/dev/null; ra=$?; $P print -q "$dp@=14604996" > b 2>/dev/null; rb=$?
  if [ -s a ] && [ -s b ] && cmp -s a b; then continue; fi; nd=$((nd+1))
  echo "-- $rel: HQ $( [ -s a ] && echo "$(wc -l < a) lines" || echo absent), ours $( [ -s b ] && echo "$(wc -l < b) lines" || echo absent)"
  [ -s a ] && [ -s b ] && diff -u b a | sed -n '3,$p' | grep -E '^[-+@]' | head -40 | sed 's/^/     /'; done
echo "   files that differ: $nd of $(echo "$FL" | wc -l)   (diff shown as ours -> HQ)"
echo "== 2 MLGO inliner model: llvm-22@14598561 (HQ base) vs our OBS llvm package"
LP='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22/packaging'
for r in 14598561 14540048; do $P print -q "$LP/mlgo_inliner_armv7l.tar.gz@$r" > m$r.tgz 2>/dev/null; echo "   P4 @$r mlgo_inliner_armv7l.tar.gz md5 $(md5sum < m$r.tgz | cut -c1-32) size $(stat -c %s m$r.tgz)"; tar tzvf m$r.tgz 2>/dev/null | awk '{print "      "$3, $6}' | head -12; done
O() { env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80 "$@"; }
O ls -v Tizen:10.0:Base:Dev:LLVM llvm 2>&1 | grep -E 'mlgo|verify-mlgo' | sed 's/^/   OBS llvm: /'
O cat Tizen:10.0:Base:Dev:LLVM llvm mlgo_inliner_armv7l.tar.gz > obs.tgz 2>/dev/null && { echo "   OBS mlgo_inliner_armv7l.tar.gz md5 $(md5sum < obs.tgz | cut -c1-32) size $(stat -c %s obs.tgz)"; tar tzvf obs.tgz 2>/dev/null | awk '{print "      "$3, $6}' | head -12; }
for f in obs.tgz m14598561.tgz; do mkdir -p x_$f && tar xzf $f -C x_$f 2>/dev/null; done
echo "   model files that differ (OBS vs P4 @14598561):"; diff -rq x_obs.tgz x_m14598561.tgz 2>&1 | head -10 | sed 's/^/      /'; [ -z "$(diff -rq x_obs.tgz x_m14598561.tgz 2>&1)" ] && echo "      none: identical model files"
echo "== 3 clang rpm in the bases (checksum, build time)"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
import gzip, time, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
for name, b in (('HQ neon 20261229.2', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/'),
                ('HQ base 20261229.2', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261229.2/repos/base/armv7l/packages/'),
                ('HQ base 20261223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/')):
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(b + h); raw = gzip.decompress(raw) if h.endswith('.gz') else raw
    for p in ET.fromstring(raw).findall(C + 'package'):
        if p.find(C + 'name').text in ('clang', 'llvm'):
            v = p.find(C + 'version'); t = p.find(C + 'time')
            print('   %-20s %s-%s-%s  sha %s  built %s' % (name, p.find(C + 'name').text, v.get('ver'), v.get('rel'), p.find(C + 'checksum').text[:16], time.strftime('%Y-%m-%d %H:%M', time.gmtime(int(t.get('build'))))))
PY
echo X46_DONE; }
