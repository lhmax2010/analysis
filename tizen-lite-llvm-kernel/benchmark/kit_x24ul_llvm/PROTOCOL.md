# 0015 Part 0 • TEST protocol and rollback

Only .26, SDB serial `192.168.108.26:26101`. Commands below are remote shell unless prefixed by sdb. Run one boot at a time. No Factory calls, installs, flashing, unit changes, USB writes or permanent network edits. A sample is timed by board uptime at the end of the five-second wait. Store raw captures on the workstation.

## Current instructions after PM Update 2

The [second rehearsal](../DRYRUN2-20261222.3/TEST.md) supersedes the first route procedure. Keep the original routes, developer mode 1 and LAN SDB. Use its temporary OUTPUT rules with the verified SDB peer exception. If filtering is unavailable, use no substitute and coordinate the same online condition across images. Compare package records at G. Use the manager and unit timestamps in update2.py for D. E stays on hold. The collector skips unsigned binaries. For F the PAYLOAD test did not prove playback, so use the remote after launching the application. The tuner prerequisite is on hold until s98 and q103 address vermagic and boot paths. No installation or measurement is authorized by these notes.

## Historical first rehearsal commands and undo (superseded)

* `sdb -s 192.168.108.26:26101 root on` for system reads, reboot, temporary routes, files and cache drops. Undo with `sdb -s 192.168.108.26:26101 root off`, verify UID 5001. Run `/usr/sbin/reboot` once for this boot. No persistent change or inverse. Verify a new boot ID and identical BUILD_ID.
* The workstation IP is 192.168.107.10 (confirmed SDB socket), outside the board's /24. Capture the routes, require the known layout and no pre-existing workstation host route. Run `/sbin/ip route add 192.168.107.10/32 via 192.168.108.1 dev eth0`. Check the path before `/sbin/ip route del default via 192.168.108.1 dev eth0`. Verify default absence during A–E. Leave existing specific routes alone, including 221.131.143.69. This tests default-route removal and does not guarantee complete isolation. For F or on abort restore the missing default with `/sbin/ip route add default via 192.168.108.1 dev eth0`, verify, then undo only the added route with `/sbin/ip route del 192.168.107.10/32 via 192.168.108.1 dev eth0`. Reapply the rule after F for G, then restore the exact initial table before handoff. Never duplicate a restored route.
* Before every memory capture run `echo 3 > /proc/sys/vm/drop_caches && sleep 5`. No persistent setting to undo. Caches repopulate on access. The 600 s C and B captures share a drop.
* `mkdir -m 700 /tmp/lite0015` must succeed exclusively. For the full scan use `(for p in /proc/[0-9]*; do echo "$p"; cat "$p/smaps"; done) | gzip -1 > /tmp/lite0015/smaps.gz`, pull and verify, then `rm -f /tmp/lite0015/smaps.gz`. Keep the full file local. For each NAME in coremark dhry whet micro, run `sdb -s 192.168.108.26:26101 push .0015/bin/NAME /tmp/lite0015/NAME`, verify SHA-256 and `chmod 700 /tmp/lite0015/NAME`. From that directory run `./coremark`, `echo 100000000 | ./dhry`, `./whet 200000` three times each and `./micro` five times. Micro creates cache.test exclusively and unlinks it immediately. Undo in the owned directory with `rm -f coremark dhry whet micro cache.test smaps.gz` then `rmdir /tmp/lite0015` from /tmp. No recursive deletion.
* For F only, as owner use `app_launcher -s com.samsung.tv.cobalt-yt` after verifying it is not running. Undo with `app_launcher -t com.samsung.tv.cobalt-yt` for this launch. No login or account changes. Only count the selected content with actual decoder evidence. No other app launches.

## Frozen inputs

Workstation worktree .0015/ contains source/, cache/, toolchain/ and bin/. Extract the Ubuntu Noble packages in toolchain.sha256 under toolchain/ with dpkg-deb -x. Use a clean [EEMBC CoreMark checkout](https://github.com/eembc/coremark/tree/96a71e474305e2ba177bcc5427a46f5429582bc8) in source/coremark and the Netlib [Dhrystone archive](https://www.netlib.org/benchmark/dhry-c) and [Whetstone source](https://www.netlib.org/benchmark/whetstone.c) under their original names in source/. From repo root, `python3 -B tizen-lite-llvm-kernel/benchmark/kit/build.py .0015` refuses an existing bin/. Use the existing binaries for every image. See build.txt for compiler binary and executable hashes. No target compiler.

CoreMark uses the POSIX performance port with iteration auto-calibration. Require successful validation. Netlib Dhrystone 2.1 uses separate translation units, standard declarations and explicit main return. Original scanf emits an unchecked-result warning. Input is fixed. Its printed rate assumes 100 Hz. Scale by measured AT_CLKTCK / 100 before aggregation (250 on this board, confirmed with getconf and auxv). Netlib double Whetstone uses a monotonic fractional timer and a volatile module endpoint instead of printing inside the timed loop. Treat as internal comparisons only.

Micro uses a forced getpid syscall, half the elapsed round trip of two processes pinned to the first available CPU (includes pipe overhead), fork with _exit and waitpid, minor faults from getrusage over a 64 MiB mapping with one write per page, and eight sequential passes after one warm pass over a 64 MiB tmpfs file. Throughput is decimal MB/s. No disk-throughput inference.

## Workstation operation

Run only after authorization for the specific boot and image. The launcher is a one-boot collector. The output directory must be new. The rehearsal was started with the following command. Do not repeat it as part of this delivery.

```
python3 -B -u tizen-lite-llvm-kernel/benchmark/kit/collect.py --build T-KSU2EJAKUC-0101-PERF-202612220925 --out .0015/run/dry1 --dryrun --youtube rehearse
```

For future real runs wait for the user's ready signal and the revised tuner prerequisite after s98 and q103. This kit does not install an RPM. Verify the correct image, kernel-specific fixed tuner, frontend, player count and absence of PipelineTV abort before authorizing measurement. Use a distinct output directory per boot, supply the verified BUILD_ID, omit --dryrun and set --youtube remote. The second rehearsal validated eth0 filtering with the default route kept in place. The current-image rehearsal continued online after the initial cleanup, under the same boot ID.

### Playback cue

The installed manifest names com.samsung.tv.cobalt-yt. The installed app_launcher lists -s for application IDs and no video argument. Wait for F online. Use the remote to select [COSTA RICA IN 4K 60fps HDR](https://www.youtube.com/watch?v=LXb3EKWsInQ), signed out if possible. Skip ads, set quality to 2160p and restart the selected content from the beginning. At the first content frame, the workstation operator runs

```
python3 -B tizen-lite-llvm-kernel/benchmark/kit/mark.py BOOT_DIRECTORY LXb3EKWsInQ
```

Capture player/decoder dlog lines after start and around each memory sample. Compare with the pre-launch log. Require a new decoded video size of 3840×2160 tied to this playback, a continuing player session and no downshift, ad, pause, seek or buffering interruption. UI dimensions, requested quality and a 4K video title are insufficient. A manual review is mandatory. If blocked by consent, sign-in, region or connectivity, record the gate and stop scoring F. No credentials in evidence. In rehearsal-only mode the clock starts after the launch attempt and the three samples exercise collection only.

## Export

Use `python3.10 -B tizen-lite-llvm-kernel/benchmark/kit/render.py INPUT_DIRECTORY OUTPUT_DIRECTORY` on the workstation. CSV memory values are KiB unless the field explicitly specifies bytes. The verbose TOTAL row splits code and data into shared and private fields. Default TOTAL combines each pair. NA means unavailable. vd_memps supplies VmallocUsed, which /proc/meminfo omits on this image. VmallocUsedVirt and ModulesUsedVirt come independently from /proc/vmallocinfo. Top lists average only nonmissing rollups for a PID and comm, with an observation count. Review for PID reuse. The raw SHA-256 ledger hashes the local originals, before per-file compression for Git. Full smaps stays local. Check timing, route logs, boot identity, launch outcome and G manually. No automatism authorizes an image run or promotes a rehearsal to a report.

## What the rehearsal established

Unsigned binaries are unusable on this image. The 14 denied attempts and dmesg are kept for review. Stop after the first denial on future boots. Use the project's authorized signing service and freeze the approved result before scheduling comparisons. If signing changes the files, review and pin the new hashes explicitly. Do not disable signature checks.

All four original binaries completed under qemu-arm-static on the workstation with the same inputs as E. CoreMark validated, Dhrystone and Whetstone produced their result lines, and the micro test produced all five metrics. The parser read all outputs. Emulated timings are intentionally excluded. Run `python3.10 -B tizen-lite-llvm-kernel/benchmark/kit/test_kit.py` for local regression checks.

In the recorded rehearsal, A was resumed at identity() after the board restored its default route. The A–D code in 7cb4d5b then collected the same boot. A separate read of the first three /proc/vmallocinfo lines was triggered at each B clock receipt. The current code includes these reads, the fallback manager timestamps, a single-process rollup and explicit error handling. These changes have not had a second board rehearsal.
