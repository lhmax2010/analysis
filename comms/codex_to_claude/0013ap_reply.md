# 0013ap · Consolidated PM review packet · 3 December

## 1. Package canary

Attended native terminal, one low-priority package worker with its existing 60 GiB free-space floor and per-lane RAM admission. The canary runs first. The complete roster takes hours. Traffic is limited to pinned script downloads, P4 and package repositories. An exported fresh Official PRODUCT_URL overrides the previous publication. product.py checks the published Product ID, Official Base 20261113.1 and Clang build configuration. A 404 stops the run.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ap-get.XXXXXX")
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
p=b138ce6a630c711c445a4d9b7fc5def227d5c7a4
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f "$d/run" | sha256sum -c -
bash "$d/run" "$p" e53ecc33c7ba2e87333cafcd1c8309ebe7e4a0b932acb789ea6aabdb09b0eb71 pkg
)
~~~

bt6nUP built zero packages. Its shelf manifest passed (c89e2317…), excluding the final libdeflate CL 14337558. The 104-entry plan selected org.tizen.webserver at CL 14131900 with two files overlaid from shelf 14452802. Eight source repository layouts returned 404. The armv7l and x86_64 binary repositories lacked the source RPM. Phase 3 remains behind PKG_CANARY PASS.

The replacement reads fstat metadata at the pinned depot revision and each @=CL, overlays shelf deletes, moves, adds and edits, and decodes %40, %23, %2A and %25 once. Every local name, byte size, MD5, symlink target content and executable classification must match. Full differences and the independent depot manifest are saved in p4-source-proof.json and exported in tables.tar. The small regression rejected a literal %40 filename, passed the corrected @, and rejected changed symlink contents and execute permissions. P4 ticket, manifest receipt, sudo keepalive, separate pkg lock and direct-vs-wrapper probe are preserved. [Perforce fstat](https://help.perforce.com/helix-core/server-apps/cmdref/2024.2/Content/CmdRef/p4_fstat.html)

**Correction to the hash label.** The stager prints the selected binary RPM checksum (21e93b9f… for this canary) beside the source RPM name. There is no separately authenticated SRPM checksum in that printout. A retained archive is eligible when its digest matches the supplied pin or a separately recorded Official source checksum in workspace/qb-evidence/source-rpm-sha256.tsv (source filename, tab, SHA-256). Its source-package marker, source identity and source payload are then checked independently. Product builds without this optional archive use a source archive from the P4-verified tree. Base-only source packages keep their existing SRPM route. The native canary result awaits execution.

## 2. Compile gate, fresh A32 receipt and K4/K5

One attended native terminal. Use the same validated Official dependency Product for all four builds. Allow several hours, up to six cores, and 105 GiB free plus 32 GiB available RAM at each full lane’s admission. Disk use accumulates across lanes. The command reads retained source and roots, builds under workspace/temp and performs no P4 shelf or OBS operation.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ap-get.XXXXXX")
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
p=b138ce6a630c711c445a4d9b7fc5def227d5c7a4
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ap/kernel.sh" -o "$d/run"
printf '%s  %s\n' b88c7aad45c470b55381ee0c020e08f1edd5ab989b59b3714c89e6587d58de3a "$d/run" | sha256sum -c -
bash "$d/run" "$p"
)
~~~

K4 Ac1V3d reached a genuine C compiler error. asm/traps.h:59 declared void and the Thumb definition returned a pointer. K5 did not start. The previous control’s receipt 07c25ab3… binds its previous patch generator and runner. It remains a historical result. Its .text was 8,214,312 B with 20,324 helpers.

Both declaration and definition now return the mapped base on successful Thumb stack extension and NULL if die() returns. The earlier panic() call remains a terminating path. The Thumb caller checks r0 before any address arithmetic. For an aligned saved SP at an offset from 16 through PAGE_SIZE inclusive, the three 4-byte words at [SP−12,SP) lie in the mapped page above the page’s first word. They hold the LR, PC and saved status used by the Thumb return sequence. NULL, misalignment and either out-of-range condition take an explicit bx to the aligned A32 island, restore SPSR including CPSR.T, and return from the saved IRQ-stack frame. No writes below the interrupted SP occur on that branch.

Review the **six paths** in the diff. The two assembly files, traps.c and the defconfig are joined by asm/traps.h and a new Thumb-only assembler include that preserves A32 source-line positions. The source spec for the prospective shelf has no change. The mixed-state scratch and restore code, complete target compile and full control must pass before any use on a board. [Review diff](../../artifacts/patches/kernel/thumb-small-stack-r0013ap.patch)

The first stage runs as abuild in a private copy within the retained Ac1V3d root before GBS. It checks the clang RPM and the SHA-256 of each effective config. It replays actual logged compiler argv per translation unit (K4 for Thumb and K1 for A32), compares unfiltered A32 preprocessing including line markers and compares all three objects' executable sections with jIM2Eg. It requires six PREBUILD_OBJECT PASS records and PREBUILD_GATE PASS. Then it builds K1 unpatched and patched, issues a new A32_RECEIPT and only then builds K4 and K5. The six-object target result and K4/K5 deltas require the native return. The workstation passed raw A32 preprocessing of archived source fragments and assembled the mixed Thumb/A32 return. [Test output](../../artifacts/evidence/0013ap/workstation-checks.txt)

## 3. GNU BFD plugin fixture

For review before a rerun. Prefer reading the earlier terminal-1 fixture first. Allow 5–25 minutes, one low-priority CPU and tens of MiB in the retained Official GBS root, with the pkg lock free. Network is for scripts only.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ap-get.XXXXXX")
p=b138ce6a630c711c445a4d9b7fc5def227d5c7a4
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ac/run.sh.txt" -o "$d/run"
printf '%s  %s\n' e4e0d40f6e37da0b092751610ec4c59b5e337c5c999a9b8ef998286584321223 "$d/run" | sha256sum -c -
bash "$d/run" "$p" fixture
)
~~~

The matrix has seven routes and 168 cells, including skipped cells after an unqualified control. The stock clang -flto -fuse-ld=bfd route records the implicit linker argument. A second route removes the linker’s plugin and plugin-option arguments, records the before/after argv and permits BFD’s own selection. The two explicit-path controls remain. A linked/runnable PIC control, clean relocation audit and an IR-only marker are required to establish LLVM execution. A native marker documents fallback even if the link succeeds. Matrix results from terminal 1 at 1b5dd4c are still outstanding.

**Measured lld PIE matrix**, default and -z text on both columns of policy. Each of the 12 outputs was ET_DYN and passed the relocation audit.

| Input | Default | Strict |
|---|---|---|
| abs, rel, mov | R_ARM_COPY of pm_data in executable .bss (section 28) | Same |
| writable | R_ARM_ABS32 in writable data | Same |
| tls | pm_tls defined locally | Same |
| pic | No provider relocation | Same |

The problematic abs/rel/mov shared links were rejected. For Phase 3, -z text checks read-only targets. A copy relocation in writable PIE .bss survives this setting. Track R_ARM_COPY separately and test -z nocopyreloc as a distinct experiment if requested.

**OBS packaging.** The accelerator’s postinstall creates /usr/lib/bfd-plugins/LLVMgold.so as a symlink to /emul/usr/lib64/LLVMgold.so. Its preuninstall removes that symlink. The unowned link is 27 B with inode 12894887. Its x86-64 referent is 103,416 B, da0361e4…. The separate ARM plugin /usr/lib/LLVMgold.so is 79,220 B, 0bc66d4d…, and belongs to llvm-devel-22.1.8-9.1.armv7l. qemu-accel writes CLANG_NO_LIBDIR_SUFFIX=1 to /etc/profile. The retained driver invokes a missing /usr/bin/../lib64/LLVMgold.so. The effective rpmbuild environment remains unproven. [Scriptlets, mtimes and ELF classes](../../artifacts/evidence/native-run-r0013ao-read-KsTmvk-20261203.txt)

**Driver fix proposal.** The explicit-LTO branch calls addLTOOptions directly. The vendor default branch first tests a driver-relative path, then calls the same routine. Put plugin selection in their common argument-generation path. Resolve the plugin for the linker process architecture, using the accelerator-provided link for the x86-64 BFD and the owned ARM DSO for native ARM BFD. Verify the chosen ELF class/machine against the actual linker and retain LTO optimization options. Test explicit LTO, implicit FatLTO, opt-out, partial links, lld and gold in native and accelerated roots. Suppressing explicit selection for BFD is viable only if the autoload PIC test actually selects IR and forwards the required options. A profile suffix tweak alone cannot select the correct plugin for both machines. [Shipped driver patch](../../artifacts/patches/driver-pass-llvmgold-to-gnu-ld-by-default.patch.txt)

## 4. HQ 06/07 and the board

PM accepted rev5 content at 22/27 packages, 57 files and −486,702 B. Both libir paths ship the same .text in distinct files in each image. Both switch Thumb → A32 and grow 19,172 B each. Their full files have different SHA-256s. The gRPC wrapper and usb_gpio_toggle also switch ISA. mdnsd, fconfigd and the two CAPI libraries remain Thumb under both compilers. Per-package flag origins require build argv. [HQ 06 evidence notes](../../reports/weekly/2026-11-27/06-rev5-followup-0013ap.md)

Independent libir readback, under a minute, one CPU, negligible disk and only a script download. It reports whole-file sizes and all differing section descriptors/content hashes for each pair. The five DETAILS pages also contain the full sizes.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ap-get.XXXXXX")
p=b138ce6a630c711c445a4d9b7fc5def227d5c7a4
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ap/libir.py" -o "$d/run"
printf '%s  %s\n' 0554dd2d06aeec550043a7fc7c9c44856b27501dce8070186d6ff65c2a5fd1ed "$d/run" | sha256sum -c -
python3 -B "$d/run"
)
~~~

A remains at Home with SDB root off per the last verified session. A’s cold/warm medians were 113.372/113.000 s (n=5 each), L2 was 1.412 s (IQR 0.090), and 4K playback ran for 630.361 s on a 630 s clip at 18.36% CPU busy. A’s attended CIFS, safe module lifecycle and suspend/resume pass is outstanding. B (37864724) follows A, starting with verified flash, identity, modules and five individual cold boots. No new B, C or D measurement was reported. Board work retains the four archived QBs.

## 5. Base provenance and evidence

The operator’s proposed OBS llvm update rebuilds the XLA AOT runtime on armv7l, aarch64 and x86_64. The model member comparisons covered 12,782 entries per architecture. Changes concern the runtime objects, prebuilt runtime archive and generated manifests. The verifier updates its three runtime-tree digests. This week’s Official dependency Base remains 20261113.1. Before any QB adopts the new publication, pin both real compiler lanes and compare fixed kernel TUs and the probe inside matched GBS roots under both release advisors, each advisor alone, and default heuristics. Require byte-identical corresponding objects per mode, deterministic paths, identical inputs/config and logged effective flags. Any difference holds adoption. The new Base publication and this experiment have no returned measurements.

| Archived terminal original | Verified SHA-256 |
|---|---|
| [native-run-r0013an-mlgo-diff-k4-traps-20261203.txt](../../artifacts/evidence/native-run-r0013an-mlgo-diff-k4-traps-20261203.txt) | 32091389563936266cfaf37f1f56dfda935153c84a9261bd9f506d1cf00ef3be |
| [native-run-r0013an-obs-llvm-review-k4-fail-20261203.txt](../../artifacts/evidence/native-run-r0013an-obs-llvm-review-k4-fail-20261203.txt) | dff660eb2f907691735cd14b1bedf999165561f6a75ed62f847ba0c5c61a5bbe |
| [native-run-r0013ao-pkg-bt6nUP-20261203.txt](../../artifacts/evidence/native-run-r0013ao-pkg-bt6nUP-20261203.txt) | ec2e76f99cd9f885950b309ce64d5b4c32c26108086524e3e7aa22e033cff888 |
| [native-run-r0013ao-read-KsTmvk-20261203.txt](../../artifacts/evidence/native-run-r0013ao-read-KsTmvk-20261203.txt) | 9759b0956dcc6a729f4faff96c414c8a05d5999cff56b001134a67518b6c9a10 |

The single bt6nUP packet decoded to [tables.tar](../../artifacts/evidence/0013ap/bt6nUP-tables.tar), SHA-256 08217b70933ed737eccdc379e436fcee278807591dce49ab277a52a60e7ca1c7. The older failed fixture archive is 126e9f5783f685c0b06ed72b4d2d6703442986214ecd60a21ddff811d75cb58a. The missing exports are the terminal-1 fixture result and five KsTmvk DETAILS pages, SHA-256 d159edf449e91ea82f732ce3ca07a332f8eca8d01b938803fc0c27e573af1c5b.
