# 0013al / 0013am · morning handoff, 2 December

## A · Official 37864535

One KantSU2E, HDMI disconnected, antenna unchanged, USB in the same port, Wi-Fi off. Times use seconds. IQR is Q3 minus Q1. Boot is kernel start to systemd FinishTimestamp. The five accepted cold boots have the same failed-unit set and active zram. Each warm memory observation required Home focus, stable app list and the boot's NO_SIGNAL evidence.

| A metric | n | Median | IQR |
|---|---:|---:|---:|
| Cold boot | 5 | 113.372 | 0.779 |
| Warm boot | 5 | 113.000 | 2.085 |
| MemAvailable at 360 s (KiB) | 5 | 1,109,572 | 5,688 |
| MemAvailable at 420 s (KiB) | 5 | 1,100,056 | 3,532 |
| MemAvailable at 480 s (KiB) | 5 | 1,104,372 | 3,508 |
| gzip | 5 | 0.42 | 0.01 |
| xz | 5 | 0.92 | 0 |
| File I/O | 5 | 0.31 | 0.01 |
| One-byte reads | 5 | 0.95 | 0.01 |
| One-byte pipe | 5 | 1.70 | 0.04 |
| TV Viewer cold-process launch | 0 accepted / 6 attempts | — | — |

**Launch protocol.** Use the TV's `vlogutil -v hwclock` timestamps for the launcher AUL `Request cmd(0:APP_START)` and the matching TV Viewer PID's `app_main.cc: OnResume(118) > ui_app_resume`. This measures resume notification. The same two events and cold-process qualification apply on B–D. On A, graceful termination worked. The old process disappeared, and the launcher returned the replacement PID. In all six traces, AMD logged PROC_PRELAUNCH for the replacement **before** the command sent APP_START. Example from attempt 2: prelaunch at 3722.151298112, APP_START at 3722.306748112, PID 3701 resume at 3723.706260112. A 1.400 s request-to-resume interval in that trace includes a process the platform already started. All six are excluded. The shell's /proc/uptime reading and the media logger's hwclock timestamp were not subtracted from each other.

**S13.** Only usbcore among the eligible ranked modules appeared in /proc/modules. It had 13 dependents and no /sys/module/usbcore/sections. Live stack reads produced kernel addresses. There was no ranked frame qualified with same-boot section addresses and the shipped module. Keep S13 open. An operator-assisted CIFS workload still needs section addresses or a separately reviewed symbolization method. cfg80211 remains excluded. No module was cycled.

**4K.** The standard `org.tizen.video-player-tv` received the file URI for /root/pm0013aj-4k.mp4. Player logs identify the file, and the OMX DVDE logs show decoder open, DMA buffer and hardware start. The generic KM mailbox receive-drop counter belongs to a different subsystem. The video sink received EOS at 4503.514355092 on the same boot, about 630.34 seconds after the hardware start. The only decoder “EOS(drop frame)” line came from the **audio** thread. No playback-specific cumulative video drop statistic was obtained. The qualified 600 s CPU/drop pair remains open. The standard player exited and Home PID 468 regained focus. Root-off succeeded; a fresh shell returned UID 5001 and the same boot ID.

### Morning sequence

1. Keep A in the same cabling state. Complete the approved physical A pass with the operator (safe module lifecycle, suspend/resume and the reviewed CIFS workload). Check the player drop instrumentation and S13 symbol availability. Keep cold app launch open unless PM approves a repeatable way to obtain a genuine launcher-initiated cold process. Use the same method on all images.
2. After A readback and review, ask for one verified flash of B, QB 37864724. Check identity and modules before counting trials.
3. Ask for B cold power cycles 1 through 5 individually, capturing each boot before requesting the next. B/D side effects each run three times plus one 24 h soak per candidate. C/D follow the Official pair.

## Native commands for PM review

Both commands run on the native server in an attended terminal. They download pinned files only. No native Git operations.

### 1. Package canary and tier-2 worker

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013am-get.XXXXXX")
p=8837c21ea4d7433601ad0a95a38d9ae5f7be666f
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 92925ba5c8f6722eff6cd28b6526d30fa8b1a5709913f81730f1c971047ba524 "$d/run" | sha256sum -c -
bash "$d/run" "$p" 69b0963070b2556ff78bc7315e6280cd3ecc60882b17c1cb5a48afe762a591ca pkg
)
```

XSfjUS stopped before the canary compiled. Live manifest was 95,521 B, sha db1fc26d…; operator identified the appended Cosmos shelf. Its bytes and P4 file list were not in the attachments. At runtime the worker removes exactly one physical line, checks the remainder against c89e2317…, reads the shelved CL, checks all affected depot paths against the declared scope and the full roster (including unranked rows and aliases), identifies the unrelated source owner, and stages only the verified prefix. A missing or ambiguous ownership proof stops the worker. The shared file is read once. Look for SHELVES_VERIFIED and manifest-receipt.jsonl before counting the canary. P4 ticket, sudo keepalive and pkg lock apply. Tens of minutes to hours per measured pair, single low-priority worker, 74 GiB free and 28 GiB available admission. Network includes P4 and pinned package dependencies. The decoded 833109a3… tar contained the plan, holds, results, table header/status and two prior spec ledgers (easysetup-daemon and iotivity); it supplied no successful new package measurement.

### 2. FatLTO fixture

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013am-get.XXXXXX")
p=8837c21ea4d7433601ad0a95a38d9ae5f7be666f
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ac/run.sh.txt" -o "$d/run"
printf '%s  %s\n' f800493e89f50e1c886e6460b56af11780ace4b778b3482df397e1dfdaa6a945 "$d/run" | sha256sum -c -
bash "$d/run" "$p" fixture
)
```

Run this short fixture **before** the long pkg worker or after it releases its lock. Uses the retained Official jEMVH7 build root, as abuild, at idle I/O priority. Allow several minutes and tens of MiB; network is for scripts. The plugin probe uses gold and proves the embedded definition survives in the linked ELF. It first uses the Clang driver's plugin selection, then tries an explicit installed LLVMgold library if necessary. The original ICpjLa plugin used BFD. The native lld PIE now uses the target Clang driver with -fno-lto and -fuse-ld=lld for CRT, library paths and loader selection. A PIC control must link, select the expected representation, have clean dynamic tags and run successfully for each route/output/policy. Treatment rows with an unavailable control are skipped. The return now includes old and new per-cell linker stderr and the gold probe log in link-diagnostics.summary. On an unchanged retained root these supply the precise old errors. The previous tar carried only the filenames and return codes.

### 3. K4/K5

Release is gated on the paired A32 control's A32_RECEIPT and verified identity.json, including all three object sections, .text 8,214,312 B and 20,324 helpers. No new receipt was supplied. The existing reviewed thumb launcher takes that exact receipt and the same Product used for control. K4/K5 remain staged and unscheduled. Prepared conditional command below. Supply the path and SHA exactly as printed by the control. Run only after PM verifies that receipt.

```bash
(
set -eu
: "${A32_RECEIPT:?supply the returned identity.json path}" "${A32_SHA:?supply its returned SHA-256}" "${PRODUCT_URL:?use the A32 control Product}"
cd /home1/chengkai/vd-tree/workspace/temp
printf '%s  %s\n' "$A32_SHA" "$A32_RECEIPT" | sha256sum -c -
p=2d7039bdd0fedb3b2b5b49cecf9b11ab3f5c402e
d=$(mktemp -d "$PWD/pm0013am-thumb-get.XXXXXX")
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ae/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 25022198e2411d5a6b2fda63f983226fe5930071339acbb81c4655c957c997bb "$d/run" | sha256sum -c -
export PRODUCT_URL
bash "$d/run" "$p" thumb "$A32_RECEIPT"
)
```

Attended native GBS, two serial builds, six cores maximum, 105 GiB free and 32 GiB available admission per lane. Allow hours and dependency downloads. The native receipt gate also verifies the recorded policy and measurement hashes.

## Phase 2 · observed ICpjLa

Each cell shows default / strict (-z text). Clean means linked without TEXTREL; only the PIC controls were executed. X means link rejected under a qualified control; U means that route/output's own PIC control failed, preventing a treatment verdict.

| Route / output | PIC | ABS32 in .text | ABS32 in .data | REL32 | MOVW/MOVT ABS | TLS LE |
|---|---|---|---|---|---|---|
| GNU ld native shared | clean/clean | TEXTREL/X | clean/clean | X/X | X/X | X/X |
| GNU ld native PIE | clean/clean | TEXTREL/X | clean/clean | X/X | X/X | clean/clean |
| GCC driver shared | clean/clean | TEXTREL/X | clean/clean | X/X | X/X | X/X |
| GCC driver PIE | clean/clean | TEXTREL/X | clean/clean | X/X | X/X | clean/clean |
| lld native shared | clean/clean | X/X | clean/clean | X/X | X/X | X/X |
| lld native PIE | U/U | U/U | U/U | U/U | U/U | U/U |
| LLVM plugin shared | U/U | U/U | U/U | U/U | U/U | U/U |
| LLVM plugin PIE | U/U | U/U | U/U | U/U | U/U | U/U |

96 cells = 48 policy pairs. Four default successes added TEXTREL; all four were rejected with strict policy. Fourteen pairs failed both links on a route/output with a passing PIC control. REL32 here targets data in a separate DSO; the load-time external address contributes to a displacement in read-only text. MOVW/MOVT embeds an absolute address in instructions. Their rejections are consistent with these specific non-PIC inputs. TLS LE assumes a fixed executable TLS offset: qualified DSO routes reject it, and both qualified GNU PIE routes link it cleanly. lld shared also rejects ABS32 in text by default. Eighteen policy pairs had unusable controls; the six review entries are the individual failed PIC controls. ICpjLa did not return per-cell stderr, so precise rejecting diagnostics for the fourteen pairs remain subject to readback.

**Decision supported by the measurement.** GNU ld native and the GCC driver silently accepted this non-PIC ABS32 input for shared and PIE outputs. Proceed to the armv7l LLVM build.conf `-Wl,-z,text` package trial after canary qualification. No distribution flag was changed.

## Image tables and bt-service

42/42 individual pages and the full lFqRpQ tar hash passed. Both exact rev3 Markdown members and their changelog are in reports/weekly/2026-11-27. Table 06 has 27 rows. Table 07 has 480 ARM-predominant rows and separately counts 177 modules.

The accepted Phase 1 result holds. bt-service is the sole TEXTREL ELF in both images with 26 R_ARM_RELATIVE targets in R+X. No LLVM-introduced text relocation or DSO local-exec TLS was observed. Both addr2line contexts resolve the same SBC decoder symbols (including Picus_SBC_Decoder_Init, Picus_SBC_Decoder_Decode and SubbandSynthesisLoop4); neither provides source lines. Zero retained maps, zero input-section matches. All 477 enumeration errors were EACCES under retained scratch.armv7l.0 roots: 180 var, 140 opt, 58 root, 58 usr, 41 etc. These were unreadable paths, not 477 rejected bt-service object files. Package-owner proposal: on the next bluetooth-frwk-service GBS build, retain a link map, map the 26 sites to the contributing object(s), correct their PIC addressing and require a clean -Wl,-z,text relink with zero R+X dynamic relocations.


## Evidence and validation

| Original terminal attachment | SHA-256 |
|---|---|
| native-run-r0013ak-pkg-XSfjUS-parts-bt-phase2-ICpjLa-20261202.txt | b84352cf0c37f2f238835cc52fc75152feadd11fd8015dd0bb48a4043e58093e |
| native-run-r0013al-manifest-and-phase2-part-20261202.txt | 4e059dfc7ba95f32976f07bc03aba0eff55818e6e129cff08ea8da716afa677f |

The decoded 96-cell TSV is in `artifacts/pic-audit/0013am/ICpjLa.tsv`. The board timestamp pairs, cold exclusions, playback and privilege receipts are under `artifacts/evidence/board/0013aj-hdmi-out/37864535/b5c1d102-b673-48f8-b594-9df41f3e77df/0013am/`. The workstation used Python 3.10.12 for the manifest and package-index fixtures. A bash 3.2.57 stub-tool test exercised all 96 fixture cells and checked the emitted driver options. Actual acceptance of the two repaired routes requires the next Official GBS-root run. The launchers are pending PM review. LLVM documents gold plugin selection and qualification of the linker path. [LLVM gold plugin](https://www.llvm.org/docs/GoldPlugin.html)


To return the full results from the next fixture, set RUN to the printed NATIVE_RUN directory and FIRST to the first desired page. This reads up to ten verified packet parts per invocation, with no lock or sudo; repeat for the remaining page numbers.

```bash
( set -eu; : "${RUN:?set to the printed fixture directory}"; cd "$RUN"; first=${FIRST:-1}; last=$((($(stat -c %s results.tar.gz)+11999)/12000)); for ((n=first;n<=last && n<first+10;n++)); do python3 -B return.py.txt "$n"; done )
```
