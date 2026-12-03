# 0013an · Evening PM review, 2 December

## Native commands for PM review

Run from an attended native terminal. Each command stages its files under vd-tree and verifies the launcher and its dependencies. Commit `25b26485be7fd22e3abc8bce180b8338c7e2f9af` contains the native scripts and the three original operator transcripts.

### 1. Issue the A32 receipt from jIM2Eg

No rebuild. Both K1 measurements, effective argv and RPM-to-zImage qualification are read again. Allow several minutes, one CPU, tens of MiB scratch plus memory to read the two ELFs. The kernel locks and sudo keepalive are retained.

```bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013an-get.XXXXXX")
p=25b26485be7fd22e3abc8bce180b8338c7e2f9af
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/'
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ae/run.sh.txt" -o "$d/run"
printf '%s  %s\n' d13518adb5a0b12aa452f9735c6953c880fc40520b21549aa60b4a93c120708d "$d/run" | sha256sum -c -
bash "$d/run" "$p" receipt
)
```

Success prints `A32_RECEIPT <identity.json> <sha256>`. Keep the line for step 2. The files beside it include both original measurement digests and the section-by-section evidence.

### 2. Build K4 followed by K5 using that receipt

Allow hours. Six pinned cores maximum, one GBS job at a time, 105 GiB free disk and 32 GiB available RAM checked at admission for each lane. This uses the same Official Base, Product override, generated config checks, local repo policy, sudo keepalive, locks, static checks and attended terminal as the existing Thumb build. K4 has MLGO and K5 adds the outliner.

```bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013an-get.XXXXXX")
p=25b26485be7fd22e3abc8bce180b8338c7e2f9af
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/'
read -r -p 'Paste the complete A32_RECEIPT line from step 1: ' tag receipt digest
[[ $tag == A32_RECEIPT && $digest =~ ^[0-9a-f]{64}$ && $receipt == "$PWD"/pm0013ae-receipt.*/identity.json ]]
printf '%s  %s\n' "$digest" "$receipt" | sha256sum -c -
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ae/run.sh.txt" -o "$d/run"
printf '%s  %s\n' d13518adb5a0b12aa452f9735c6953c880fc40520b21549aa60b4a93c120708d "$d/run" | sha256sum -c -
bash "$d/run" "$p" thumb "$receipt"
)
```

### 3. Exercise both installed LLVMgold plugins

Run after the pkg worker releases its lock. The fixture runs as abuild in the completed Official jEMVH7 armv7l GBS root. Allow roughly 5–20 minutes, one low-priority CPU and tens of MiB for small native outputs. The stage downloads scripts only. Each plugin gets 24 cells. Each policy and output kind qualifies its own PIC control with an executable test and an IR-only selector symbol.

```bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013an-get.XXXXXX")
p=25b26485be7fd22e3abc8bce180b8338c7e2f9af
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ac/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 471510732ea2cbb472a5b0f08c3a88b547014b40194ce7fa76201127e94e39d7 "$d/run" | sha256sum -c -
bash "$d/run" "$p" fixture
)
```

The parser also runs the shipped-image relocation checker over every successful output. A CLI exit code alone cannot certify the IR path. The fixture saves the compiler's implicit BFD argv, each plugin's owner/version/SHA, and a loader trace of the original no-plugin BFD/native PIC link. A loaded DSO and a plugin claiming the fat input are two distinct observations. An unavailable loader trace gets its own result. `RESULTS` and `PAGE_COMMAND` return all matrix rows and stderr.

### 4. Read the retained PIE files, kernel source, package canary and corrected HQ owner tables

Independent of steps 1–3 and of the pkg lock. No GBS or board activity. Allow 5–30 minutes of idle-priority reads of the four already-extracted platform/prd trees. It writes diagnostic text, owner evidence and the two review tables in a new temp directory. If the offline GCC owner join does not reproduce the original fixed-27 counts, it verifies the read-only GCC snapshot filelists against repomd. sudo is used to read the existing restricted jEMVH7 fixture as abuild, including a print-only driver invocation.

```bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013an-get.XXXXXX")
p=9aa13a4270de4c23f15e833346e6b0150c5d7027
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013an/read.sh" -o "$d/run"
printf '%s  %s\n' e80cf108aab7ac6ffedc558f9027baa2e79f105419b11e15164445c10ec899fa "$d/run" | sha256sum -c -
bash "$d/run" "$p"
)
```

The earlier command 4 at 25b2648 produces the same ELF bytes, owner joins and tables. Its changelog rounded the historical soc-ir-interface increase to 145.16%. The corrected readback computes 145.15% from the measured byte counts. Either returned packet can be reviewed.

## A32 control

**PM accepted the A32 control.** The original program rejected a whole-object SHA difference in entry-armv.o. Both complete builds passed effective argv and their eight entry, four traps and one backtrace executable sections agree. Both measured 8,214,312 B kernel .text, 10,996,388 B Image, 5,449,304 B zImage and 20,324 helpers. The configuration in both was `2a31652557d89d100d3c1bc6b0116556e32a56f03b0145eba12af425c75379f3`.

Among 32 allocated kernel sections, the retained comparison found four differing bytes in each UTS time field and 19 differing bytes in the 20-byte GNU build ID. Only .debug_info differed among the unallocated sections. The verifier locates each timestamp inside its own ELF symbol (linux_banner, init_uts_ns), verifies the field and timestamp structure, and requires both clocks within each ELF to agree. It parses the typed GNU build-ID descriptor, compares the normalized hashes and checks every allocated section's address, size, type and flags. It retains the original whole-object, ELF, Image and zImage hashes. K4/K5 read their K1 reference numbers from the verified measurement receipt, including the eight-byte correction to the old zImage reference. No KBUILD_BUILD_TIMESTAMP override was introduced. [Original control](../../artifacts/evidence/native-run-r0013ae-control-jIM2Eg-20261202.txt) · [Byte locations and timestamps](../../artifacts/evidence/native-run-r0013am-a32bytes-fixture-pages-a6InTO-20261202.txt)

## Native links

The a6InTO matrix has 96 cells. In the table, each cell represents default / strict (`-z text`). “Clean” means that the fixture linked without an observed TEXTREL. “Reject” means the link failed in a route whose PIC control had passed. Only the PIC controls were executed.

| Route, output | PIC | ABS32 in code | ABS32 writable | External REL32 | Absolute MOVW/T | Local TLS LE32 |
|---|---|---|---|---|---|---|
| BFD native, DSO | clean / clean | TEXTREL / reject | clean / clean | reject / reject | reject / reject | reject / reject |
| BFD native, PIE | clean / clean | TEXTREL / reject | clean / clean | reject / reject | reject / reject | clean / clean |
| GCC driver, DSO | clean / clean | TEXTREL / reject | clean / clean | reject / reject | reject / reject | reject / reject |
| GCC driver, PIE | clean / clean | TEXTREL / reject | clean / clean | reject / reject | reject / reject | clean / clean |
| lld native, DSO | clean / clean | reject / reject | clean / clean | reject / reject | reject / reject | reject / reject |
| lld native, PIE | clean / clean | clean / clean | clean / clean | clean / clean | clean / clean | clean / clean |
| LLVM plugin, both outputs | control unavailable | — | — | — | — | — |

Four default GNU textrels became strict link failures. Of 14 input/output/route combinations rejected under both policies, ten belong to GNU links and four to lld shared, including ABS32. BFD reports unresolved external REL32, rejects absolute MOVW/MOVT addressing to the external data symbol and forbids local-exec TLS in a shared library. A PIE can use local-exec TLS for its own definition. [96 cell receipts](../../artifacts/evidence/0013an-a6InTO/phase2.tsv) · [Effective commands and diagnostics](../../artifacts/evidence/0013an-a6InTO/link-diagnostics.summary)

**lld PIE.** The runnable PIC control now qualifies this lane. All twelve links under the two policies selected native code and the scan reported no textrel issue. The fixture provider defines `int pm_data`, an object. A copy relocation into writable storage would explain multiple successful links. Distinguish a dynamic COPY of pm_data from a direct binding, TLS resolution or a PLT entry in the actual outputs. Command 4 compares retained readelf listings byte-for-byte against fresh listings, prints pm_data/pm_tls symbols and dynamic relocations for each input, and checks all dynamic targets against the ELF load segments. [Fixture result](../../artifacts/evidence/0013an-a6InTO/fixture.summary)

**Potential LLVM packaging defect.** On the Official armv7l BFD route the implicit driver requested `/usr/bin/../lib64/LLVMgold.so` and failed to load it, including for a PIC control. The two discovered files were `/usr/lib/LLVMgold.so` (0bc66d4d…) and `/usr/lib/bfd-plugins/LLVMgold.so` (da0361e4…). In a6InTO the attempted explicit plugin fixes still selected `-fuse-ld=gold`, which the driver rejected before linking. The new run explicitly selects BFD for **both** installed paths. For packaging review, use the matching armv7l driver/toolchain library directory, check the plugin's host ABI and dependencies, then repeat the unmodified `-flto -fuse-ld=bfd` control. BFD utilities such as nm may discover plugins in bfd-plugins. The native link's symbol receipt proves native selection. The explicit link argv and dynamic-loader trace test whether that BFD process actually opened LLVMgold. [Native diagnostic archive](../../artifacts/evidence/0013an-a6InTO/link-diagnostics.summary) · [GNU nm plugin search rules](https://sourceware.org/binutils/docs/binutils/nm.html)

**Phase 3 trial.** After `PKG_CANARY PASS` and its manifest receipt, stage paired copies of published armv7l LLVM build.conf 98690f23… under the trial workspace. Keep sources, Base, linker and all compile flags fixed. Add `-Wl,-z,text` only to the treatment shared/PIE driver link flags, and the equivalent `-z text` to direct linker calls. The five Product entries are nnstreamer-devel-static, nnstreamer-single-devel-static, tensorflow2-lite-devel, ci-data-devel and vd-tpk-backend-smoke-tomato. The three Base entries are compiler-rt, glibc-devel and gcc. Add gst-ffmpeg’s retained build inputs and capi-base-common-devel-static. Qualify each through the consuming final DSO/PIE link. Record a startup-only object or a prebuilt without an identified consumer as an intended-use or unresolved row. Record the effective final linker argv and output kind, identify any subsequent permissive override, and retain a member-selecting link map. A successful treatment must have enforcement delivered, both TEXTREL tags absent, and zero dynamic targets in RO/RX segments. A strict rejection must name the input object or archive member, relocation, segment, link diagnostic and producer flags. A missed flag is a delivery gap. Track COPY/TLS, ABI and runtime separately. Production files receive no edits. For the pre-existing bt-service case, retain the next bluetooth-frwk-service link map, resolve the 26 sites to input members, correct their addressing and verify a clean strict relink. [Trial scope](../claude_to_codex/0013ac_codex_lto_native_path_start.md) · [Current package-owner evidence](0013ak_phase1_result.md)

## Package canary

Pin `8837c21` is PM-approved. oZ4HNi stopped at the P4 ticket check. puqOnk then started with an 11 h 59 min ticket. Its returned terminal transcript ends at the sudo prompt. Neither the staged manifest hash and excluded CL nor a canary outcome appears in that return. Keep Phase 3 waiting for the emitted `SHELVES_VERIFIED`, the matching manifest receipt, and the org.tizen.webserver `PKG_CANARY PASS` line. Command 4 reads the existing job in place. [Operator transcript](../../artifacts/evidence/native-run-r0013am-fixture-a6InTO-a32diff-pkg-puqOnk-20261202.txt)

## HQ 06 and 07

Rev3 is retained. Its Doc 06 has 20 of 27 packages with zero matched paths, **18** with positive GCC-only counts, and zero Official-only paths in every row. Three rows already have NO_ELF_OR_ABSENT. Rev3 Doc 07 has 382 unknown owners among the 480 ARM-predominant files. The 5hZvTL owner readback returned 18 earlier-census assignments, 369 digest matches, 4,167 unique published-path assignments, 225 misses and three ambiguities among 4,782 eligible Official ELFs. Its workstation export names the hit paths only. [Owner readback](../../artifacts/evidence/native-run-r0013ak-readback-5hZvTL-20261202.txt) The new renderer reuses the full PQnb3T owner map, checks image path/SHA coverage, distinguishes payload digest, census and unique published-path associations, and emits the revised Markdown, change in each of the 27 rows, the Doc 07 unknown-owner delta and owner-evidence.tsv.

The original soc-ir-interface pair is exactly `/prd/usr/lib/libir.so` and `/prd/usr/lib/libir.so.1`. They have distinct file hashes within each image, so counting both paths did not duplicate one bit-identical artifact. The paired total grew **38,344 B** (26,416 → 64,760 B, +145.15%). The renderer pins the four file hashes, checks these two .text totals, and emits individual GCC and Official sizes for both paths. Actual per-file .text sizes must come from the retained ELF section headers. [Baseline table](../../reports/weekly/2026-11-27/06_HQ_Table_GCC_Gpp_rev3.md) · [Owner qualification](0013ak_phase1_result.md)

## Native evidence and local validation

| Returned original | SHA-256 |
|---|---|
| [native-run-r0013ae-control-jIM2Eg-20261202.txt](../../artifacts/evidence/native-run-r0013ae-control-jIM2Eg-20261202.txt) | `efc2e406e1631523ce7a6b8084709ee1a9a2248c98673ed6831e08f882980456` |
| [native-run-r0013am-a32bytes-fixture-pages-a6InTO-20261202.txt](../../artifacts/evidence/native-run-r0013am-a32bytes-fixture-pages-a6InTO-20261202.txt) | `52eb6366b14e0aa674e2027ea350295b3f176c6935eac79d19b5de585a585067` |
| [native-run-r0013am-fixture-a6InTO-a32diff-pkg-puqOnk-20261202.txt](../../artifacts/evidence/native-run-r0013am-fixture-a6InTO-a32diff-pkg-puqOnk-20261202.txt) | `b786f72feb2e75ef53fdf912fdf50b8898697554f25100a424fbcbad65311576` |


Both returned packet parts and the reassembled archive passed SHA-256. Original tar SHA-256 `c2a5e32879fccc5159ad0e1d279e128cf7cf9ddb3deb4e072babb49534b68c31`. The five decoded members are retained beside it. Local verification used Python 3.10.12 to test symbol-bounded UTS masking and typed build-ID selection on ARM ELF32 fixtures. A one-byte instruction or unrelated rodata change failed the comparison. The real bash 3.2.57 drove 120 mocked linker cells, including separate argv for the two BFD plugin paths. Actual IR selection is determined in GBS. [Decoded archive](../../artifacts/evidence/0013an-a6InTO/)

## Image A · Official 37864535

The five additional soft reboots were dedicated L1 attempts. The previously qualified HDMI-disconnected timing and idle-memory cohorts remain the A baseline. Boot times are kernel start to systemd completion. Values in parentheses are IQR.

| Metric | Accepted / attempted | A result |
|---|---:|---:|
| Cold boot, s | 5 / 5 | 113.372 (0.779) |
| Warm boot, s | 5 / 5 | 113.000 (2.085) |
| MemAvailable, KiB, at 360 / 420 / 480 s | 5 per point | 1,109,572 (5,688) / 1,100,056 (3,532) / 1,104,372 (3,508) |
| gzip / xz / file I/O, s | 5 each | 0.42 (0.01) / 0.92 (0) / 0.31 (0.01) |
| One-byte reads / pipe, s | 5 each | 0.95 (0.01) / 1.70 (0.04) |
| L1, TV Viewer first launch after boot | 0 / 5 | No qualifying latency |
| L2, relaunch with prelaunched process, s | 5 / 5 primary | 1.412 (0.090) |
| 4K playback functional | 1 required | PASS, hardware STREAMON to video-sink EOS 630.361 s |
| Whole-board CPU busy during playback | 1 playback | 18.36% |
| Player video drop count | — | Unavailable |

All four images use `app_launcher -s org.tizen.tv-viewer` and the launcher’s hwclock APP_START to the same PID’s ui_app_resume. Five additional A reboots provided one attempt each after the 480 s memory sample. Each row has its identity, three idle observations, screen/source capture, unit/activation logs, zram report, launch state and timestamped SDB commands in the boot directory.

| A L1 attempt | Boot ID | Prior process / status | Verdict |
|---:|---|---|---|
| 1 | [37141c6e](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/37141c6e-65ad-4364-9836-9e55c5b3f79f/l1-launch.txt) | 438 / result: running | EXCLUDED_EXISTING_PROCESS |
| 2 | [64fa53e0](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/64fa53e0-efca-4049-8fa9-9158270fe0d2/l1-launch.txt) | 467 / result: running | EXCLUDED_EXISTING_PROCESS |
| 3 | [8f4b4d75](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/8f4b4d75-4989-41aa-a095-f61805fb4327/l1-launch.txt) | 332 / result: running | EXCLUDED_EXISTING_PROCESS |
| 4 | [69532a47](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/69532a47-6503-41e4-bf66-3dfccf21c8e2/l1-launch.txt) | 498 / result: running | EXCLUDED_EXISTING_PROCESS |
| 5 | [7b740a62](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/7b740a62-1dc1-48a5-a6a9-2168cec43f07/l1-launch.txt) | 395 / result: running | EXCLUDED_EXISTING_PROCESS |

L2 uses the first five chronological traces. The sixth is reported separately. Each counted trace shows graceful termination, exit of the old PID, exactly one AMD prelaunch in that cycle, a signal naming the replacement PID before APP_START and that PID’s own resume.

| L2 trial | Old → new PID | Request to resume, s |
|---:|---|---:|
| 1 | 1554 → 2062 | 1.393758 |
| 2 | 2062 → 3701 | 1.399512 |
| 3 | 3701 → 3795 | 1.536227 |
| 4 | 3795 → 3884 | 1.412124 |
| 5 | 3884 → 3985 | 1.489738 |
| 6 (extra) | 3985 → 4067 | 1.395991 |

The previous A playback also qualifies functionally (630.34 s). The replay used the same clip and standard player. Decoder PID 3808 logged STREAMON at 560.065694866 and video-sink EOS at 1190.426727633 on the same hwclock. The accepted window was 567–693 s for the 630 s clip. Focus returned to Home. CPU busy is the time-weighted aggregate over the first eight /proc/stat counters with idle and iowait excluded from busy. 60 complete interior intervals were used from uptime 577.10 to 1177.11 s, drawn from 65 reads. Interval range was 9.95–10.05 s. Guest time is already included in user/nice. A single playback supplies this workload observation. [Raw CPU reads](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/7b740a62-1dc1-48a5-a6a9-2168cec43f07/an-play-cpu.txt) · [Decoder](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/7b740a62-1dc1-48a5-a6a9-2168cec43f07/an-play-decoder.txt) · [EOS](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/7b740a62-1dc1-48a5-a6a9-2168cec43f07/an-play-eos.txt) · [Return focus](../../artifacts/evidence/board/0013aj-hdmi-out/37864535/7b740a62-1dc1-48a5-a6a9-2168cec43f07/an-play-home.txt)

**S13.** The four QB perf-devel configurations have identical SHA `2a316525…` and CONFIG_KALLSYMS disabled. A’s active usbcore exposed no module section base even to root. Upstream v6.12 puts the section group in the CONFIG_KALLSYMS branch and compiles add_sect_attrs to a return-zero stub in the other branch. S13 could not be measured on A. To close the vendor-source explanation, command 4 prints the guard, stub, creation and call site from the same vdlinux revision and the matched effective config. [QB configuration receipts](../../artifacts/evidence/native-run-r0013ag-s12-tLfDLX-20261201.txt) · [Linux v6.12 source](https://github.com/torvalds/linux/blob/v6.12/kernel/module/sysfs.c#L216-L227)

**Morning operator queue.** A remains at Home with SDB root off. Keep HDMI disconnected, antenna unchanged, Wi-Fi off and USB in its current port. Finish A's attended CIFS, safe module lifecycle and suspend/resume pass. Once A is signed off, flash B (37864724) once and verify identity/module roster. Request B’s five physical cold boots individually and collect L1 after each 480 s sample. B/D have three side-effect passes and one 24 h soak each. Complete A/B before C/D. [Per-boot results and launch evidence digests](../../artifacts/evidence/board/0013an-summary.json)
