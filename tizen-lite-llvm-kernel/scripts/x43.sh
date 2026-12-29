[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY python3 - <<'PY' 2>&1 | tee /tmp/x43.txt
# x43: which image-configurations CL does each X24UL manifest use, and does its .ks need ssc-service? Read-only. Output also /tmp/x43.txt
import glob, hashlib, os, re, urllib.request
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read().decode('utf-8', 'replace')
D = '/home1/chengkai/vd_tree/qb_manifest'
print('== 1 manifests: image-configurations line and every ssc line')
for f in sorted(glob.glob(os.path.join(D, 'X24UL*_QB.txt'))):
    s = open(f).read(); L = s.split('\n')
    ic = [l.strip() for l in L if 'image-configurations/' in l]
    ss = [l.strip() for l in L if re.search(r'ssc', l, re.I)]
    print('-- %s  md5 %s' % (os.path.basename(f), hashlib.md5(s.encode()).hexdigest()))
    for l in ic: print('   ic : ' + l[-110:])
    for l in ss: print('   ssc: ' + l[-140:])
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/'
B665 = 'http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'
print('== 2 the PERF .ks of each snapshot: ssc lines, and the image-configurations rpm it came from')
for name, base in (('product 1218.8', P % '20261218.8'), ('product 1223.7', P % '20261223.7'), ('b665 (O2 QB, OK)', B665)):
    try:
        idx = g(base + 'builddata/image-configs/'); ks = sorted(set(re.findall(r'href="(T-X24ULJAKUC-0101-PERF\.ks)"', idx)))
        if not ks: print('   %-18s no PERF ks in builddata/image-configs/' % name); continue
        t = g(base + 'builddata/image-configs/' + ks[0]).split('\n')
        hit = [l.strip() for l in t if re.search(r'ssc', l, re.I)]
        print('   %-18s %s: %d lines, ssc lines: %s' % (name, ks[0], len(t), hit or 'none'))
    except Exception as e: print('   %-18s not readable: %s' % (name, e))
    try:
        n = g(base + 'repos/product/armv7l/packages/noarch/'); print('   %-18s %s' % ('', sorted(set(re.findall(r'(image-configurations-[^"<>]*?\.rpm)', n)))))
    except Exception as e: print('   %-18s noarch list not readable: %s' % ('', e))
    for m in ('builddata/manifest/', 'builddata/'):
        try:
            t = g(base + m); x = sorted(set(re.findall(r'href="([^"?/][^"]*)"', t))); print('   %-18s %s%s' % ('', m, ' '.join(x[:25]))); break
        except Exception: pass
print('X43_DONE')
PY
