# 0015 Update 7 · Procedure and R2 pre-check audit

The [portable procedure](../../tizen-lite-llvm-kernel/benchmark/PROCEDURE.md) records the actual board commands and the fixed-state entry point. It uses one target parameter, the SDB serial, on the reviewed workstation LAN. Update 7 starts on the next authorized boot of each board. It adds P1 twice, P2 twice, the owner-confirmed no-signal input, the 45 min A–E limit, the 60 min F start limit, and the three-valid/five-attempt limit. No Update 7 measurement boot was started for this delivery. The workstation fixture and existing kit tests passed 14 tests. The updated entry point has not run on X24UL.

The last R2 timed boot was already underway when Update 7 arrived. The six retained timed boots have their own [board .25](0015_r2_board25.md) and [board .26](0015_r2_board26.md) receipts. All six restored UID 0 and completed the 14 timed benchmark invocations per boot. The package-change attempts on .26 are excluded. Different app inventories across some retained boots and G service activity are flagged. Keep these R2 numbers descriptive pending Claude’s decision on reruns.

## Collector provenance

The exact workstation R2 snapshot is at `c2046a5`, including the collector used for the final .26 boot. Its `r1.py` SHA-256 is `fff5e81058f51add6afc1d33cd1318c716aec3dc8a4a21cd40d7d67d686a21ae`. The committed Update 7 entry point and CPU checks have these SHA-256 digests.

| File | SHA-256 |
|---|---|
| `collect_u7.py` | `27d5d2e518d27509a050ef639417db442534056f4baa21e0c6820028a0ed396e` |
| `fixed_state.py` | `cccc7a47b8f12229565b9d5eafce02d1896dfb61388add0acbe325b157f2d7ae` |
| `r1.py` | `f1f6bbc8196ffc4149057c168907580291151fdc08f9068900e94c1e213aff18` |
| `r1e.py` | `332dc9368395914a2c489fe74cff63135b11563cb83726784ffed46ae8cfac8c` |
| `attended-f.py` | `70d65be9326551a04d6f88502b34c94ee350b8918ae32d547175347be7cfcb7a` |

The old R2 receipts used 56,000 / 33,190,000 / 144,300. Update 7 uses the specified 55,100 / 34,720,000 / 152,800 for CoreMark, Dhrystone and Whetstone, with identical inputs on the participating boards.

## R2 C snapshots

PSS shows median [min, max] of the per-snapshot sum for the matching process name in KiB. Presence uses the 13 retained `smaps_rollup` `comm` snapshots and known truncated aliases. The 360 s process listing and verbose memory capture corroborate the visible process names. “Absent” means no matching name in those snapshots. A DLL running under a generic host name cannot be ruled out by these historical comm records alone. A missing bt-service counter is neither a P1 pass nor evidence for zero faults. The existence of bms-service alone leaves its CPU and streaming activity unverified.

| Board | R2 capture | C snapshots | netflix-app | UnifiedPlayer.dll / photo-player-type-a | bms-service | primevideo | bt-service restarts | P1/P2 |
|---|---|---:|---|---|---|---|---|---|
| 25 | boot-01 | 13 | Absent | Absent | 13/13, 9186 [9132, 9230] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 25 | boot-02 | 13 | Absent | Absent | 13/13, 10821 [10784, 10852] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 25 | boot-03 | 13 | Absent | Absent | 13/13, 9677 [9637, 9710] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | boot-01 | 13 | Absent | Absent | 13/13, 865 [838, 916] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | boot-02 | 13 | Absent | Absent | 13/13, 9001 [8894, 9113] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | boot-03 | 13 | Absent | Absent | 13/13, 11326 [11187, 11467] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | package-change-attempt-04 | 13 | Absent | Absent | 13/13, 8570 [8220, 8663] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | package-change-attempt-06 | 13 | Absent | Absent | 13/13, 1668 [1632, 1700] KiB | Absent | No bt-service counter entry in G | pre-checks not recorded |
| 26 | reboot-interrupted-attempt-01 | 13 | Absent | Absent | 13/13, 2799 [2745, 10630] KiB | Absent | G unavailable | pre-checks not recorded |

The other reconnect and interrupted attempts stopped before C. There are no process samples for those attempts. The two complete .26 package-change captures and the earlier interrupted .26 capture appear here for context and stay outside the retained timed cohort.

## R2 playback handoff

The third retained boot on each board has attended F samples. Kernel V4L2 and AV1 records place the input at 3840×2160 before the first sample on both. The first sample was 1.92 s late on .25 and 1.31 s late on .26. F was deferred on the first two boots of each board. Cleanup restored both sets of OUTPUT chains. The boards remain on their measured images.
