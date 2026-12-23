# 03 · Fixes and unresolved causes

Read-only diagnostics use the SDB test account mode. Exact command and undo

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
```

The evidence is bound to boot 3. The account mode is verified before collection and after restoration.

## KZRAM guard test

The fixture uses a private transient runtime unit. The test substitutes a no-op for the packaged action and exercises exactly the missing-device condition. The original `kzram.service` remains available for before/after readings. The undo stops and removes the fixture unit and reloads systemd.

```sh
set -eu
unit=pm0014-kzram-guard.service
p=/run/systemd/system/$unit
test ! -e "$p"
test ! -L "$p"
test "$(systemctl show --value -p LoadState "$unit")" = not-found
test ! -e /sys/block/kzram0
test ! -e /dev/kzram0
cat /proc/sys/kernel/random/boot_id /proc/swaps
systemctl show -p ActiveState -p Result -p ExecMainStatus kzram.service
(
    set -C
    printf '[Unit]\nDescription=0014 kzram capability test\nConditionPathExists=/sys/block/kzram0\n[Service]\nType=oneshot\nExecStart=/usr/bin/true\n' > "$p"
)
undo() {
    systemctl stop "$unit" 2>/dev/null || :
    rm -f -- "$p"
    systemctl daemon-reload
}
trap undo EXIT
systemctl daemon-reload
systemctl start "$unit"
systemctl show -p LoadState -p ActiveState -p ConditionResult -p ExecMainStartTimestampMonotonic "$unit"
systemctl show -p ActiveState -p Result -p ExecMainStatus kzram.service
cat /proc/swaps
undo
trap - EXIT
systemctl show -p LoadState "$unit"
test ! -e "$p"

```

**Result.** The installed `kzram.service` still had status 255 before and after. The fixture returned `ConditionResult=no` and `ExecMainStartTimestampMonotonic=0`. The normal zram swap device remained active. After undo the fixture reported `LoadState=not-found` and its path was absent. SDK owner mode was restored. This validates the skip condition on this board. KZRAM functionality still requires a driver compatible with 6.12. [Guard receipt](03_live_diagnostics.txt)

## Package changes and validation

| Finding | Evidence and owner | Fix or next test |
| --- | --- | --- |
| KZRAM | `kzram-perf-1-2.1` ships `/usr/bin/kzram.sh` and its service. The script needs `/sys/block/kzram0` and `/dev/kzram0`. Both are absent. Normal `zram0` works. The reference fails with the same exit status. Product kernel and package owners. | In `kzram-perf`'s `kzram.service`, add `ConditionPathExists=/sys/block/kzram0` in `[Unit]` for the unsupported-kernel path. Test the packaged unit both with the device present after normal module initialization and with it absent. If Lite requires KZRAM, port and qualify the driver separately before advertising its service. |
| bpftool / IRQ storm | `vd_memps-0.3.5-1`, `/usr/bin/irq_storm`, exits 1 on both images. The prior LLVM probe recorded `ENOSYS` at BPF load. Live `/sys/kernel/btf` is absent. The shipped file named `vmlinux` parses as a raw BTF header and is not a symbol-bearing kernel ELF. Product kernel config and vd_memps owners. | In vd_memps's `irq_storm` entry point, handle `-ENOSYS` returned by the BPF skeleton load by reporting that the kernel capability is unavailable, destroying the skeleton and returning a dedicated unsupported status such as 77. Declare `SuccessExitStatus=77` in `bpftool.service`. Keep other failures surfaced. The source file name and exact branch need confirmation from the owner. Test the skip on PERF and a successful attach/cleanup on BPF-enabled debug. If PERF requires monitoring, qualify `CONFIG_BPF_SYSCALL=y` and the matching BTF input there. |
| AIFW data manager | Live `aifw-data-manager-1.0.1-0` records `/usr/bin/aifw-data-managerd` in the installed RPM database. The path does not resolve and the unit fails with 203. GCC also records 203. Product image assembly/package owner. | Compare the exact RPM file entry and installed `platform`/`prd` placement with the image build's file filters. Restore the executable with its RPM metadata if AIFW ships on this SKU. If the SKU excludes the daemon, remove the matching service enablement in the same product manifest decision. Verify executable presence and a clean service start in the coherent variant. The failed packaging or image-build stage is unverified. |
| Buds connection manager | `buds-conn-manager-1.0-0` exits 1 on both images. No same-boot first error was retained. App/product owner. | Capture stderr at `/usr/apps/buds-conn-manager/bin/buds-conn-manager` startup and the model capability it checks. The failing function and patch are unverified. |
| Engineering Mode daemon | `EngineeringMode-1.0-1`. `security-emdaemon.service` reports `Result=exit-code` while its main `sleep` exits 0. GCC records `EMdaemon` in `ExecStartPost` exiting 23. The live child exit and reason remain unverified. TrustZone engineering-mode package owner. | Obtain the precise child exit and secured service startup log from the boot console or owner. Validate the existing expected mode or provisioning before proposing a code change. |
| SES USB installer | `ses-common-4.0.26-1`, `ses-usb-installer@sda1.service`, exit 81 on both. The USB contains crash logs and stayed mounted through all windows. SES product package owner. | Resolve status 81 in `/usr/bin/ses-usb-installer.sh` and compare the expected fixture contents. The reason and fix are unverified. |
| VDCA update | `ca-manager-1.0.4-0`, `update_emp_vdca.sh`, exit 1 on both. CA product owner. | Trace the exact nonzero branch of `/usr/apps/ca-manager/update_emp_vdca.sh` with the owner and its signed input metadata. The reason and fix are unverified. |
| Previously failed units | `media-analytics-service` and `svc_db_backup` appeared in historical captures and were absent from this series' failed-unit snapshots. | Obtain a same-boot failure receipt before changes. |
| High load / reported slowness | Both images show D-state driver threads and high load averages. Current LLVM 5-minute pressure and CPU samples do not isolate a delay. | Compare equal-uptime PSI, runnable work, swap rates and app timing on the same-Base pair while recording the D-state driver cohort. A change to scheduling or memory policy is unverified. |

## App and kernel crash follow-up

- **Wizard.** The current CSSP preload caller and FLUX runtime DLL both lack the `FocusedStateBGResourceFolder` identifier in the extracted strings. The previous CSSP app contained it and the previous runtime lacked it. This supports the historical version mismatch. The live caller is 181,760 bytes and the previously logged updated caller was 205,824 bytes. All current target apps already report preload and update=false. The product app/catalog owner should pin the CSSP update compatibility rule to the installed FLUX API or ship a matching app/runtime pair and repeat the original wizard flow. A forced reinstall and an offline reboot would not supply the missing GCC version comparison. [Version comparison](02_gcc_diff.md#app-version-and-install-time-comparison-before-network-changes)
- **home-mainhub.** Live `sscservice-api-0.1.2-1.armv7l` has GNU build ID `a70ae18fe4216bb9f9c3c49409edd27b8bf6f535`. The sized Thumb symbol for `SSCServiceAPI::parseAudioEffectMaskElement` covers 0x9720–0x9aef. The saved PC 0x9976 is inside that symbol, and the pulled code agrees with the retained instruction sequence around the PC. The instructions follow a node link, compute a bucket index and rewrite links before the back edge. A repeated link or concurrent mutation is plausible. The truncated historical core cannot establish which, and all three current boots lack the fault. The owner should inspect that function's shared hash-table rebuild and get a per-thread stack and node sequence on recurrence before changing synchronization or ownership. Debug packages and build IDs are in the handoff.
- **Native Home / team-launcher.** The live `/usr/bin/team-launcher` belongs to `team-application-1.3.8-1.armv7l` with build ID `ee455d68ccc5b33ebe3ead58b31a2377dc42f5e8`. Healthy instances were observed polling descriptors, and some TVS API worker threads emitted watchdog notifications. The original sleeping thread's polling predicate and missing app heartbeat remain unverified. Get the build-ID-matched team-application and native Home debug payloads, then bind a failing thread stack and its IPC peer to the next timeout. Product app owner, with TVS owner if the wait crosses that IPC path.
- **W taint.** All three boots recorded early fastinit warnings at the same kernel module-loader site and PC. `tztv_audio_amp(O+)` appears in the early module list. Its appearance near the warning does not prove that it triggered the predicate. The kernel GNU build ID from live notes is `210da0e9f889b7d967f6bd006642d9c2b8cf5816`. The exact function and failing condition require matching symbols and vendor source. Upstream stable 6.12.60 has a different line-1247 statement, so that source cannot name the vendor predicate. Owner is vdlinux/fastinit pending symbolization. [Boot captures](01_reproduction.md) · [Upstream source for comparison](https://github.com/gregkh/linux/blob/v6.12.60/kernel/module/main.c#L1247)
- **PipelineTV.** The boot-3 USB archive matches the fresh tvs-daemon PID 568, thread 2066, SIGABRT and the same boot's 38.388 s fault marker. The retained GCC dlog names the assertion in `libtv-player/src/player/tvp_common_stream.cpp:303` via `TCPipelineATV::m_ActiveSeperatePipeline`. The LLVM archive contains the crash metadata and system state. It lacks that assertion text or a matching symbolic call stack. Shared symptom verified. Exact LLVM failure point is unverified. The product TVS/libtv-player owners need the matched LLVM core/debug artifacts and the source branch's input/state at the failure site. Any patch must fix the failed precondition or return a handled error from the actual branch, preserving the diagnostic.

[Live diagnostics and binary metadata](03_live_diagnostics.txt) · [GCC comparison](02_gcc_diff.md)
