[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && p4 -c DEV-Toolchain-Tizen_Lite login -s >/dev/null 2>&1 || echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; p4 -c DEV-Toolchain-Tizen_Lite login -s >/dev/null 2>&1 && cat > /tmp/x59_shelves.txt <<'SH'
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/...@14600265
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/CSP/vd_memps/...@14600291
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PLATFORM/VDLINUX/CSP/system-resource/...@14599143
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux/...@14607530
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/VDLinux_Module/SZDrv_core/...@14600226
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bt/modules-bt/...@14600228
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSTEM/System-fw/dlog-tv/...@14600227
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SECURITY/Security/sim-module/...@14600278
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/CSP/smart-deadlock-module/...@14600229
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SECURITY/secureos/trustzone-drivers/...@14600230
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-adnc/...@14600231
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-audio-amp/...@14600232
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-ethernet-switch/...@14600279
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-frc-tcon/...@14600233
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-hdmi-sw/...@14600234
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-jackident/...@14600235
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-micom/...@14600237
//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/tztv-tuner/...@14600239
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/wifi/wifi-driver-rtl8852du/...@14600240
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/wifi/wifi-drivers-MTK/...@14600293
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/wifi/wifi-drivers-RTK/...@14600243
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSPLATFORM/Sysplatform/peri-drivers/vd_kernel-interfaces/...@14600290
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_alsa_mtk/...@14600449
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_demod_mtk/...@14600450
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_drm_mtk/...@14600451
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_hdcp_mtk/...@14600452
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_logo_mtk/...@14600453
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_misc_mtk/...@14600454
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_pq_mtk/...@14600455
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_tsd_mtk/...@14600456
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/ms_klog_mtk/...@14600457
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/wifi/wifi-drivers-LIC/...@14600459
//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk/...@14601030
SH
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x59 (read-only, ~3 min): (1) latest X24UL product snapshot and latest bases (neon / tizen-10.1-base / our OBS dev-llvm) with clang;
# (2) for every package shelve (+ vdlinux): package revision in 1223.7 vs the latest product, and whether upstream changed the shelved files
import gzip, re, subprocess, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=300).read()
gs = lambda u: g(u).decode('utf-8', 'replace')
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
P4 = ['p4', '-c', 'DEV-Toolchain-Tizen_Lite']; p4 = lambda *a: subprocess.run(P4 + list(a), capture_output=True, text=True).stdout
X = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/'
key = lambda r: (r.split('.')[0], int(r.split('.')[1]))
rel = sorted(set(re.findall(r'TIZEN-26-Tizen-Lite-X24UL-RELEASE_(\d{8}\.\d+)/', gs(X))), key=key); LAT = rel[-1]
print('== 1 latest X24UL product: %s (last 4: %s)' % (LAT, rel[-4:]))
def clang(base):
    pb = base + 'repos/base/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pb + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(pb + h); root = ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw); out = {}
    for p in root.findall(C + 'package'):
        n = p.find(C + 'name').text
        if n in ('clang', 'llvm', 'lld', 'sdk-core', 'llvm-mlgo-compiler'): v = p.find(C + 'version'); out[n] = '%s-%s' % (v.get('ver'), v.get('rel'))
    return out
for name, idx in (('neon', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/'),
                  ('tizen-10.1-base', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/'),
                  ('OBS dev-llvm', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/')):
    try:
        snaps = sorted(set(re.findall(r'href="(tizen-[^"/]*standard_(\d{8}\.\d+))/"', gs(idx))), key=lambda t: key(t[1]))
        for s, d in snaps[-3:]: 
            try: print('   %-16s %s: %s' % (name, d, clang(idx + s + '/')))
            except Exception as e: print('   %-16s %s: %s' % (name, d, str(e)[:80]))
    except Exception as e: print('   %s: %s' % (name, e))
def mani(r):
    t = gs(X + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/builddata/manifest/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s_armv7l.xml' % (r, r)); d = {}
    for m in re.finditer(r'<project\s+([^>]*)>', t):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); n = a.get('name', '?'); cl = re.findall(r'(\d{7,9})$', a.get('revision', ''))
        d[n.rstrip('/')] = cl[0] if cl else a.get('revision', '?')
    return d
OLD, NEW = mani('20261223.7'), mani(LAT)
def rev(D, path):
    if path in D: return D[path]
    suf = path.split('[INT]/')[-1]; c = [v for k, v in D.items() if k.endswith(suf)]
    return c[0] if len(c) == 1 else ('?%d' % len(c))
print('== 2 shelves vs product 1223.7 -> %s' % LAT)
need = []
for l in open('/tmp/x59_shelves.txt').read().split('\n'):
    if '/...@' not in l: continue
    path, cl = l.split('/...@'); o, n = rev(OLD, path), rev(NEW, path); short = path.split('[INT]/')[-1]
    if o == n: print('   same   %-78s @%s  shelve %s' % (short[-78:], o, cl)); continue
    files = re.findall(r'^\.\.\. (//[^#]+)#', p4('describe', '-s', '-S', cl), re.M); hit = []
    for f in files:
        if not (o.isdigit() and n.isdigit()): hit.append('%s: rev ?' % f.split('/')[-1]); continue
        out = p4('diff2', '-q', '%s@%s' % (f, o), '%s@%s' % (f, n)).strip()
        if out and 'identical' not in out: hit.append(f[len(path) + 1:])
    st = 'CONFLICT' if hit else 'moved'; need.append((short, cl, o, n, hit))
    print('   %-8s %-78s @%s -> @%s  shelve %s (%d files)%s' % (st, short[-78:], o, n, cl, len(files), (': upstream changed ' + ', '.join(hit[:6])) if hit else ': no shelved file changed upstream'))
print('== summary: %d shelves on a changed package; with upstream changes in shelved files: %s' % (len(need), [x[0].split('/')[-1] for x in need if x[4]]))
print('X59_DONE')
PY
