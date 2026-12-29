[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x58 (read-only, ~2 min): which product snapshot is HQ QB b957 (38398116, bm 19779957) based on? release manifest of its artifacts vs 1223.7 / 1229.5
import re, urllib.request
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read().decode('utf-8', 'replace')
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/'
def mani(t):
    d = {}
    for m in re.finditer(r'<project\s+([^>]*)>', t):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); n = a.get('name', '?'); d[n.split('[INT]/')[-1] if '[INT]/' in n else n] = a.get('revision', '?')
    return d
ref = {r: mani(g(P % r + 'builddata/manifest/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s_armv7l.xml' % r)) for r in ('20261223.7', '20261229.5')}
B = None
for h in ('168.219.246.157:81', '168.219.236.29:81', '168.219.245.220:81', '168.219.244.109:81'):
    u = 'http://repos.vd.sec.samsung.net/priv/%s/PRV/builds/b957/19779957/artifacts/' % h
    try: idx = g(u); B = u; print('b957 artifacts: %s -> %s' % (u, sorted(set(re.findall(r'href="([^"?/][^"]*/)"', idx)))[:6])); break
    except Exception as e: print('   %s: %s' % (h, str(e)[:60]))
if not B: print('b957 artifacts not found on the tried hosts -> need the b957 artifacts URL'); raise SystemExit
for top in sorted(set(re.findall(r'href="(TIZEN[^"/]*/)"', g(B)))):
    bd = B + top + 'builddata/'
    try: subs = sorted(set(re.findall(r'href="([^"?/][^"]*/)"', g(bd))))
    except Exception as e: print('%s builddata: %s' % (top, e)); continue
    print('%s builddata dirs: %s' % (top, subs[:12]))
    for sd in [s for s in subs if 'manifest' in s]:
        for f in sorted(set(re.findall(r'href="([^"]+_armv7l\.xml)"', g(bd + sd)))):
            if 'packages_vcs' in f: continue
            m = mani(g(bd + sd + f)); print('-- %s%s: %d projects; SSC-service: %s; vdlinux: %s' % (sd, f, len(m), m.get('PLATFORM/CONNECTIVITY/ExternalSpeaker/SSC-service', 'NOT LISTED'), m.get('PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux', '?')))
            for r, R in ref.items():
                diff = sorted(k for k in set(m) | set(R) if m.get(k) != R.get(k)); print('   vs %s: %d projects differ %s' % (r, len(diff), diff[:8]))
print('X58_DONE')
PY
