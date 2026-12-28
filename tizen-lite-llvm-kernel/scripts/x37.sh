#!/bin/bash
# x37 (read-only, no sudo): where does native-home's 20-minute limit come from? (QB b146: "+ tizen build-native" at 149 s, rpm
# "Bad exit status (%build)" at 1349 s = exactly 1200 s later while make was still running; b344 success: build-native 19:48.846.)
# Looks into the native-home spec (s120 staged tree) and the sdk-core / sdk-rootstraps rpms of the X24UL release repo. Output /tmp/x37.txt
set -u
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; T=$(mktemp -d $ROOT/gbs/x37-XXXX); trap 'rm -rf "${T:?}"' EXIT
exec > >(tee /tmp/x37.txt) 2>&1
SP=$(ls -1 $ROOT/gbs/s120-*/src/native-home/packaging/native-home.spec | tail -1)
echo "== 1 native-home.spec ($SP): build lines"; grep -n -i -E 'build-native|timeout|1200|20m|tizen |%build|sdk-build|watchdog' $SP | cut -c1-200 | head -30
for f in $(dirname $(dirname $SP))/*.sh $(dirname $(dirname $SP))/packaging/*.sh; do [ -f "$f" ] && grep -l -i -E 'build-native|timeout' "$f" >/dev/null && { echo "-- $f"; grep -n -i -E 'build-native|timeout|1200' "$f" | head -10 | cut -c1-200; }; done
python3 - $T <<'PY'
import io, re, os, ssl, sys, gzip, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]; C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context())); g = lambda u: op.open(u, timeout=1800).read()
for base in ('http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/',
             'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/'):
    try:
        h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(base + h))), events=('end',)):
            if el.tag == C + 'package':
                n = el.findtext(C + 'name')
                if n in ('sdk-core', 'sdk-rootstraps') and not os.path.exists('%s/%s.rpm' % (T, n)):
                    open('%s/%s.rpm' % (T, n), 'wb').write(g(base + el.find(C + 'location').get('href'))); print('   got %s from %s' % (os.path.basename(el.find(C + 'location').get('href')), base.split('/')[-6]))
                el.clear()
    except Exception as e: print('   repo error %s' % str(e)[:120])
PY
for n in sdk-core sdk-rootstraps; do [ -f $T/$n.rpm ] || continue; mkdir -p $T/$n; (cd $T/$n && rpm2cpio ../$n.rpm | cpio -idmu --quiet 2>/dev/null)
  echo "== 2 $n: $(find $T/$n -type f | wc -l) files"
  echo "-- the 'tizen' command"; for p in $(find $T/$n -name tizen -o -name 'tizen.sh' -o -name 'tizen-cli*' | head -5); do echo "   ${p#$T/$n}: $(file -b $p | cut -c1-60)"; grep -n -i -E 'timeout|1200|20m|java|exec' $p 2>/dev/null | head -8 | cut -c1-200 | sed 's/^/      /'; done
  echo "-- text files mentioning a timeout (first 25)"; grep -rIl -i -E 'timeout' $T/$n 2>/dev/null | head -25 | sed "s|$T/$n||; s/^/   /"
  echo "-- lines with build-native + timeout or 1200 / 20 min"; grep -rIn -i -E '(build.?native.*time.?out|time.?out.*(1200|20 ?m|20 ?min|1200000))|1200000|TIMEOUT.*=.*(1200|20)' $T/$n 2>/dev/null | head -20 | cut -c1-220 | sed "s|$T/$n||; s/^/   /"
  echo "-- jars: classes/properties mentioning timeout (first 15)"; for j in $(find $T/$n -name '*.jar' | head -200); do unzip -l $j 2>/dev/null | grep -i -E 'timeout|watchdog' | awk -v j=${j#$T/$n} '{print "   " j ": " $4}'; for pf in $(unzip -l $j 2>/dev/null | awk '{print $4}' | grep -E '\.(properties|conf|xml|json)$'); do unzip -p $j $pf 2>/dev/null | grep -n -i -E 'timeout' | head -3 | sed "s|^|   ${j#$T/$n}!$pf: |"; done; done | head -15
  echo "-- class files containing 1200 s / 1200000 ms constants near 'timeout' (strings)"; for j in $(find $T/$n -name '*.jar' | head -200); do mkdir -p $T/j; (cd $T/j && rm -rf ./* && unzip -q -o $j 2>/dev/null); grep -rl -a -i 'build.native\|BuildNative' $T/j 2>/dev/null | head -5 | while read c; do s=$(strings -n 4 $c | grep -i -E 'timeout|1200' | head -5 | tr '\n' '|'); [ -n "$s" ] && echo "   ${j#$T/$n}:${c#$T/j/} -> $s"; done; done | head -20
done
echo X37_DONE
