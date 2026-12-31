[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x80 (read-only, ~1 min): why com.samsung.tv.wizard failed in the D2 QB (b828/19799828): error lines + tail of the build log.
import re, urllib.request
U = 'https://vdcosmos-bm.sec.samsung.net/publish/cosmos/Build_Report/bm/RBS/b828/19799828/html/Build_Report_armv7l/logs/fail/com.samsung.tv.wizard-1.0.15-1/log.txt'
import ssl; ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx))
t = op.open(U, timeout=300).read().decode('utf-8', 'replace'); L = [re.sub(r'^\[ *[0-9.]+s\] ?', '', l) for l in t.split('\n')]
print('== log: %d lines' % len(L))
for k in ('installing ', 'clang', 'dotnet', 'msbuild', 'nuget'):
    h = [l for l in L if k in l.lower()]; print('   lines with %-10s %d%s' % (k + ':', len(h), ('  first: ' + h[0][:160]) if h else ''))
print('== error / failure lines (unique, first 40)')
seen = set()
for i, l in enumerate(L):
    if re.search(r'(?i)\berror\b|\bfailed\b|exception|killed|timed? ?out|no space|out of memory|segmentation|core dumped|unable to|cannot ', l) and l.strip() not in seen:
        seen.add(l.strip()); print('   %6d %s' % (i + 1, l[:220]))
        if len(seen) >= 40: break
print('== last 60 lines')
for l in L[-60:]: print('   ' + l[:220])
print('X80_DONE')
PY
