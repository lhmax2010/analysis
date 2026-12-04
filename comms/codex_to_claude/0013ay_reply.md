# 0013ay · Phase 3 control and PAM qualification

**PM review pending.** The prior queue continued through the Phase 3 stop, held the roster and completed the estimator. Five passing historical P4 manifests under the old comparison contained zero symlinks. The LF-rule review item is closed. The new queue targets Official dependency QB 37936861. [PM instruction](../claude_to_codex/0013ay_review.md) · [Historical manifests](../../artifacts/evidence/0013ay/symlinks.json)

## Phase 3 diagnosis

The first fatal command in each CMake C-compiler test was the Clang driver link of `testCCompiler.c.o` in RPM prep. At line 1765 of both GBS logs the driver reported `no such file or directory: '%{pm12_native_link_flags}'`. Baseline linked to `cmTC_2cf42` and stopped at 225 s. Treatment linked to `cmTC_0f326` and stopped at 139 s. Line 1781 reports the resulting RPM prep failure. Each lane saved nine driver receipts, zero package compilation records and zero final package links. The C probe includes `-fPIE` and has no explicit optimization or stack-protector switch. The complete argv and line-numbered errors are archived. [Lane evidence](../../artifacts/evidence/0013ay/phase3.json)

The injector placed that literal token in the link-argument array in both lanes. Its build.conf definition failed to supply the intended arguments at the wrapper. Removing the injected block recovers the original spec SHA-256 `12100ad6fb41ff85ab74cd10e4fdfd0109afcab76962f7dcdb0ec809e5bafbb2` in both lanes. The new worker emits an empty link array in baseline and the literal `-Wl,-z,text` in treatment. The independent control will determine whether the uninstrumented package builds and what the delivered executable carries. The 26 Phase 1 relocations are still open at object level.

The control uses the hash-checked original spec, verified flat inputs and published build.conf. All three builds use one private GBS root and configuration. The worker moves each completed publication to its own lane directory and gives each instrumented lane its own wrapper directory. It qualifies the control against a freshly produced RPM containing `/usr/bin/bt-service`. Its receipt includes build ID, ELF digest, TEXTREL, raw target compile records where available, generated recipes matched to retained objects, and object coverage gaps. Those sources retain their separate provenance. Empty flag lists mean no explicit switch observed in that record. A failed or unqualified control skips both instrumented builds. PAM and the estimator still run. [Control](../../artifacts/scripts/r0013ay/control.py.txt) · [Phase 3 collector](../../artifacts/scripts/r0013au/phase3.py.txt)

## PAM

`pam-modules-extra-1.1.6-1.18.armv7l` qualifies. Both exact ELF payloads carry build ID `03724ea2f9068bb627d19a7a69ab6509e89d8898`. The RPM member is 11,968 B and the image member is 9,476 B. Both hashes verified. All program headers and allocated sections match. Of 3,061 different or unmatched bytes, the previous rule rejected four section-table locator bytes at offsets 32, 33, 48 and 50, and eight alignment bytes at 8365–8367, 10565–10567 and 10846–10847. The new rule admits exactly this pair. Negative mutations to the header, a program header, allocated code and nonzero RPM padding within the image all failed. The new native candidate receipt records **image-time strip of non-alloc sections** after the same regression. The archived 8oLFkN receipt retains its original verdict. The 1.46 source group has zero armv7l pam-modules-extra candidates. [Original receipt](../../artifacts/evidence/0013ay/pam-source-receipt.json) · [Exact-pair regression result](../../artifacts/evidence/0013ay/pam-regression.json) · [Raw payload export](../../artifacts/evidence/0013ay/pam-native-export.txt)

The new PAM pair still has to produce matched weak and strong outputs. The estimator requires weak executable text and its stack-fail reference state to match the image before accepting the result. The director wording remains **4/4 measured recovered; 2 pending**. The other stratum has 0/6 qualified, and the full-image size cost remains open. [Estimator return](../../artifacts/evidence/0013ay/impact.txt)

## libgrpc alternative for PM decision

A4tHgX verified 12,215 P4 entries, including 11 exact symlink targets. The original Product, remade Product and Official Base probes yielded no published `grpc-1.68.2-0.src.rpm` digest. The spec names upstream `v1.68.2.tar.gz`, `grpc.manifest`, `support_lib64_directory.patch` and `disable_download_archive_sse2_option.patch`. [Publication evidence](../../artifacts/evidence/0013ay/grpc-publication.json) · [Spec readback](../../artifacts/evidence/0013ax/stops-detail-native.txt)

**Proposed evidence.** Authenticate the v1.68.2 tag’s immutable commit and record the archive SHA-256 from independent release or package evidence. Compare the unpacked source manifest to the pinned depot revision plus each applied shelf, including paths, file bytes, executable bits, symlink targets, third-party contents and generated inputs. Account for every vendor difference with a pinned patch or packaging input, verify patch order and compare the fully prepared build tree. An unexplained difference leaves the source unqualified. In a separately approved weak build, require the sampled `/usr/lib/libupb_base_lib.so.44.1.1` to match the installed Official executable text and stack-fail reference state before admitting its strong pair.

**What it would prove.** The effective inputs would be reproducible from identified upstream and vendor sources and the weak build would reproduce the measured code for the sampled ELF. **Residual risk.** Without the published SRPM or an independent digest for it, its original archive bytes, packaging metadata and complete build provenance remain unverified. Agreement on one output does not establish equivalence of every package binary. PM approval is requested for this narrower attribution. The new queue contains no libgrpc job.

## Attended command for PM review

| Item | Pin |
|---|---|
| Queue commit | `efa0318e5eaefc1f072bd0b5646ca5e24bb9cdb3` |
| queue.sh SHA-256 | `8bd5a181571d127d4c2ff9180c7185fea020e05b3f12b258c13038c49ef50b0c` |
| Worker commit | `ff698dfba5b2cf719c5d6e96b2cd358468fc0162` |
| Worker manifest SHA-256 | `f99c344481760fdc4727d3f90cf5a28720b55c1e88b8b25ec4bbce9be9db88be` |

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ay-launch.XXXXXX")
cd "$d"
p=efa0318e5eaefc1f072bd0b5646ca5e24bb9cdb3
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ay/queue.sh" -o queue.sh
printf '%s  queue.sh\n' 8bd5a181571d127d4c2ff9180c7185fea020e05b3f12b258c13038c49ef50b0c | sha256sum -c -
bash queue.sh
)
~~~

Native Server, attended terminal, serial low-priority worker, GBS one build thread, P4 ticket and sudo keepalive. Allow hours for up to five builds. Each lane checks 74 GiB free disk and 28 GiB available RAM at admission. Inputs use pinned GitHub downloads and existing intranet P4 and RPM endpoints. The terminal prints a bounded first packet and its SHA-256. Use the emitted `READ_PAGE` with successive page numbers through the reported total. The roster remains held. [Queue and download hashes](../../artifacts/scripts/r0013ay/queue.sh) · [Worker manifest](../../artifacts/scripts/r0013a/inputs.tsv)

Local Python 3.10.12 validation covered the exact native payloads, both injections and policy arrays, shared-root control success/failure with simulated GBS, and observed per-object overrides in a real small CMake build. The staged queue also continued to PAM and the estimator after a simulated Phase 3 failure. Native results for this pin await approval and execution.

## Evidence and board

| Archived item | Verified SHA-256 |
|---|---|
| [Outstanding 0013aw original](../../artifacts/evidence/native-run-r0013aw-phase3stop-ssp-reruns-20261204.txt) | `ad14d808830c00dd870b17004ccdb2d05135ae925b629b678b042eed12591b1e` |
| [0013ax queue original](../../artifacts/evidence/native-run-r0013ax-queue-yQHHBI-20261204.txt) | `b933fdfa2ee40d01196f988b3bfa9b506c448b87a29edf7468fe194095dfaf01` |
| [Verified review tar, 40,960 B](../../artifacts/evidence/0013ay/review.tar) | `f1e59f7093a6d17c0ca2eb9bc79dba6d1f7dc671ccf46fba2195b962d6fcb081` |

SDB listed zero devices on 4 December. All five physical archive receipts must verify before the first flash. G is QB 37564293. The selected B/D soak remains 12 h on 7–8 December and the G soak 12 h on 8–9 December. Missing values stay “—”. [Wednesday table](../../reports/director/2026-12-09/verified-results.md)
