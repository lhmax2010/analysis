[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; false; }; } && {
# x48 (read-only, ~1 min, can run next to s128): ssc-service root cause = image-configurations history + the .ks of each product snapshot
IC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSTEM/Tools/image-configurations'
echo "== 1 image-configurations: last 10 CLs (newest first)"; $P changes -m 10 -l "$IC/..." 2>&1 | grep -vE '^\s*$' | cut -c1-200 | head -60 | sed 's/^/   /'
echo "== 2 files mentioning ssc, at @14488042 (our manifests) and at #head"
for at in @14488042 '#head'; do echo "-- $at"; $P grep -i -n -e 'ssc' "$IC/...$at" 2>&1 | cut -c1-220 | head -15 | sed 's/^/   /'; done
echo "== 3 CLs after 14488042 that touch a file mentioning ssc-service"
for f in $($P grep -i -l -e 'ssc-service' "$IC/...@14488042" 2>/dev/null | sed 's/#.*//' | sort -u); do echo "-- ${f#"$IC/"}"; $P changes -m 6 "$f" 2>&1 | cut -c1-160 | sed 's/^/   /'; done
echo "== 4 product snapshots: image-configurations rpm, ssc lines in the PERF .ks, package-list diff vs the b665 (our manifest) .ks"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
import re, urllib.request
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read().decode('utf-8', 'replace')
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/'
B665 = 'http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'
def ks(base):
    k = sorted(set(re.findall(r'href="(T-X24ULJAKUC-0101-PERF\.ks)"', g(base + 'builddata/image-configs/'))))
    return g(base + 'builddata/image-configs/' + k[0]).split('\n') if k else []
def pkgs(lines):
    out, on = set(), False
    for l in lines:
        s = l.strip()
        if s.startswith('%packages'): on = True; continue
        if s.startswith('%end'): on = False; continue
        if on and s and not s.startswith('#'): out.add(s)
    return out
try: ref = ks(B665); rp = pkgs(ref); print('   b665 (image-configurations@14488042): PERF.ks %d lines, %d package lines, ssc: %s' % (len(ref), len(rp), [l.strip() for l in ref if 'ssc' in l.lower()]))
except Exception as e: ref, rp = [], set(); print('   b665 ks not readable: %s' % e)
rel = sorted(set(re.findall(r'TIZEN-26-Tizen-Lite-X24UL-RELEASE_(\d{8}\.\d+)/', g(P))))
for r in rel[-6:]:
    b = P + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/' % r
    try: ic = sorted(set(re.findall(r'(image-configurations-[^"<>/]*?\.rpm)', g(b + 'repos/product/armv7l/packages/noarch/'))))
    except Exception as e: ic = ['noarch: %s' % e]
    try:
        t = ks(b); p = pkgs(t)
        print('   %s: %s; PERF.ks ssc: %s; packages only here %s; only in b665 %s' % (r, ic, [l.strip() for l in t if 'ssc' in l.lower()] or 'none',
              sorted(p - rp)[:8], sorted(rp - p)[:8]))
    except Exception as e: print('   %s: %s; ks: %s' % (r, ic, e))
PY
echo X48_DONE; }
