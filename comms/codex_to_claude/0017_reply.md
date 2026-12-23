# 0017 · Package owners on board .26

Image 20261222.3, boot 39fec379, s99 tuner verified by both installed module hashes. Ownership comes from the installed RPM database. I queried every executable in the unit's Exec directives, including reload, and followed symlinks where the owners differ. The [raw capture](../../tizen-lite-llvm-kernel/board/20261222.3/0017/read-only.txt) records the exact paths and queries, including checks for missing payloads.

| Unit | Owning RPM for unit and executable(s) | VCS revision suffix | Failing file or condition | Expected provider |
|---|---|---|---|---|
| `kzram` | `kzram-perf 1-2.1`, unit and `kzram.sh` | 13223260 | Script targets absent `/sys/block/kzram0` and `/dev/kzram0`. Exits 255. | unknown |
| `bpftool` | `vd_memps 0.3.5-1`, unit and `irq_storm` | 14391292 | `irq_storm` exits 1. `/sys/kernel/btf/vmlinux` and `/sys/fs/bpf` absent. The failing call is unverified. | unknown |
| `buds-conn-manager` | `buds-conn-manager 1.0-0`, unit and daemon | 14400631 | Daemon exits 1. Bluetooth was inactive in 0016. The causal link is unverified. | unknown |
| `ses-usb-installer@sda1` | `ses-common 4.0.26-1`, unit template and script | 13629422 | USB lacks `ses_tpk`. Script exits 81. | unknown. The script expects a directory staged on the USB. |
| `aifw-data-manager` | `aifw-data-manager 1.0.1-0`, unit and declared daemon | 14250485 | `/usr/bin/aifw-data-managerd` absent, `.bak` present. Exit 203/EXEC. | `aifw-data-manager 1.0.1-0`, 14250485. The installed manifest lists the exact missing binary. |
| `vdca-update` | `ca-manager 1.0.4-0`, unit and `update_emp_vdca.sh` | 13414964 | `/opt/usr/apps/appbinarymanager/default/empVDCA.img` absent. Script exits 1. | unknown. `appbinary-manager` owns the parent directory. No installed manifest lists the image. |
| `security-emdaemon` | `EngineeringMode 1.0-1` owns unit and `EMdaemon`. `kmod-compat 34-2.3` owns `/sbin/insmod`, target `kmod 34-2.3`. `coreutils 6.9-15.3` owns `sleep`. | 14322155; both helper packages' base revision 13584803 | Preload and sleep succeeded. `EMdaemon` post command exits 23. | unknown |
| `app2sd-server` | `app2usb-plugin-tv 1.6.1-1`, unit and daemon. Both preload commands use `kmod-compat 34-2.3` → `kmod 34-2.3`. | 13441569; kmod base revision 13584803 | Prior boot records a self-directed SIGKILL. Trigger unverified. The optional `dm-mod.ko` file is absent because `dm_mod` is built in. The service is inactive and successful on this boot. | No separate `dm-mod.ko` is expected on this image. `tztv-kernel-perf 1-1` (14565580) supplies the kernel and the staged `dm-crypt.ko`. |
| `com.samsung.tv.context-aware-service` | `com.samsung.tv.context-aware-service 2.6.012-1` owns unit and preloaded TPK. `aul 0.83.34-1` owns `app_launcher`. | 14386684; aul 14572352 | Launcher exits 255 and retries. 0016 logged APP_WAKE/START timeouts while the target process was present. | unknown |
| `sshd` | `openssh 9.9p1-0` owns unit, key-generation wrapper and daemon. `coreutils 6.9-15.3` owns reload's `kill`. | 12537549; coreutils 13584803 | First process exited 255 before the conflicting socket closed. The second start succeeded. Bind conflict remains unverified. | unknown |

## HID load order

The kernel starts `/sbin/iniz` at 0.316035 s. Its owner is `sysmount-plt-debug 0-1`. FastInit starts at 1.372517 s and announces `insmod file : /prd/usr/bin/lists/index.json` at 1.373402 s. `/usr/bin/fastinit` is owned by `fastboot 0.2.0-0` at CL **14428679**, and `index.json` by `fastboot-resource 0.1.2-0` at **14332740**.

The `bt.insmod` list includes `hid-samsung.ko` (line 398). The `gamepad.insmod` list begins with `usbhid.ko` (line 410). The optional touch lists also name `usbhid`, with their selector files absent. The actual log records the `hid_samsung` attempt at 4.068596 s, the missing `hid_is_usb` at 4.068810 s, and the `usbhid` attempt at 4.294973 s. The module file declares `usbhid` as a dependency. The FastInit list uses direct `insmod` without dependency resolution. The other script match, `/etc/rc.d/rc.sysinit` from `system-plugin-tv 0.0.1-64` at 14126244, references an absent legacy `/lib/modules/usbhid.ko`. The observed boot order matches the product JSON.

Both deployed HID paths return unowned. The exact staged paths belong to `tztv-kernel-perf 1-1` at **14565580**. Its RPM scriptlet copies the staged tree into the live kernel-module tree and then removes the staging tree. This accounts for the deployed paths missing from the RPM database.

## Exact RPM VCS

The suffixes above are for cross-reference. Full VCS values returned by `/usr/bin/rpm -q --qf` are below. I used the direct executable because the root shell's `/usr/sbin/rpm` wrapper split the format string at spaces. The board capture and all prior failure evidence are read-only. [0016 symptoms](0016_reply.md) · [Raw queries](../../tizen-lite-llvm-kernel/board/20261222.3/0017/read-only.txt) · [File ownership JSON](../../tizen-lite-llvm-kernel/board/20261222.3/0017/owners.json)


```text
EngineeringMode 1.0-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/SECURITY/Security/EngineeringMode#vbs-EngineeringMode-20261007.060922-0-14322155
aifw-data-manager 1.0.1-0 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/MULTIMEDIA/Aifw/aifw-data-manager#14250485
app2usb-plugin-tv 1.6.1-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/APPFW/Appfw/app2usb-plugin-tv#13441569
appbinary-manager 0.0.1-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/WEB/Ws-sef/appbinarymanager#vbs-appbinarymanager-20261024.014147-0-14385475
aul 0.83.34-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/appfw/aul-1#14572352
buds-conn-manager 1.0-0 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/INTERACTION/AISound/buds-conn-manager#vbs-buds-conn-manager-20261028.192235-0-14400631
ca-manager 1.0.4-0 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/SECURITY/Security/ca-manager#13414964
com.samsung.tv.context-aware-service 2.6.012-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/INTERACTION/Context-Aware/context-aware-framework#vbs-context-aware-framework-20261024.194327-0-14386684
coreutils 6.9-15.3 //TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/product/upstream/coreutils#vbs-coreutils-20261214.144817-0-13584803
fastboot 0.2.0-0 //TIZEN/[Pre2026]/[26_Tizen_Lite_Prj]/[DEV]/[TIZENPROD]/1GUHD/PLATFORM/SYSTEM/Bootservice/FastBoot#14428679
fastboot-resource 0.1.2-0 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PRODUCT/SYSTEM/Bootservice/FastBoot-resource#vbs-FastBoot-resource-20261009.083539-0-14332740
kmod 34-2.3 //TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/kmod#vbs-kmod-20261214.144453-0-13584803
kmod-compat 34-2.3 //TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/kmod#vbs-kmod-20261214.144453-0-13584803
kzram-perf 1-2.1 //TIZEN/[MAIN]/[BASE2026_Prj]/[INT]/VD_PKGS/kzram#vbs-kzram-20251017.105456-0-13223260
openssh 9.9p1-0 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/TESTAUTOMATION/Tomato/openssh#12537549
ses-common 4.0.26-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/SERVICE_ENABLER/ses-common#13629422
sysmount-plt-debug 0-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/SYSARCH/Sysarch/bsp/sysmount-plt#vbs-sysmount-plt-20261022.204939-0-14380736
system-plugin-tv 0.0.1-64 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/SYSTEM/System-fw/system-plugin-tv#14126244
tztv-kernel-perf 1-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PRODUCT/SYSARCH/Sysarch/bsp/vdlinux#14565580
vd_memps 0.3.5-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PRODUCT/VDLINUX/CSP/vd_memps#14391292
vdlinux-usb-modules-perf 2.0-1 //TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PRODUCT/SYSARCH/Sysarch/usb/vdlinux-usb-modules#vbs-vdlinux-usb-modules-20261014.184128-0-14350434
```
