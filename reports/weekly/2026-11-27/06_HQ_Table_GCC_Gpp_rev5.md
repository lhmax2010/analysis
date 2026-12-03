# HQ Table — Packages Built with GCC / G++ in the LLVM Image

PM review · 2 Dec 2026 · rev5

## Per-package list

| # | Package | GCC image → LLVM (.text) | Build / runtime |
|--:|---|---|---|
| 1 | boot-sound | 1 matched paths, 3,328 → 2,668 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 2 | libtv-player | 2 matched paths, 586,820 → 516,894 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 3 | ppi-display-control | 1 matched paths, 4,312 → 3,428 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 4 | request-support | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 5 | remote-management | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 6 | smarthub-connection-test | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 7 | display-control-impl-sec | 1 matched paths, 1,424 → 964 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 8 | org.tizen.UsbSyncDisplay | 9 matched paths, 1,126,840 → 1,072,676 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 9 | capi-mva-contextfw | 1 matched paths, 13,032 → 10,972 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 10 | capi-stt-wrapper-tv | 1 matched paths, 6,672 → 7,400 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 11 | capi-va-policy-tv | 1 matched paths, 39,932 → 39,012 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 12 | capi-voice-source-manager-tv | 1 matched paths, 15,284 → 17,156 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 13 | SZDrv_tools | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 14 | nvt-pba-interface | 1 matched paths, 78,724 → 78,168 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 15 | vdlinux-usb-modules | 1 matched paths, 392 → 596 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 16 | streaming-accelerator | 3 matched paths, 537,636 → 528,380 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 17 | feature-config-daemon | 2 matched paths, 108,624 → 141,464 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 18 | mdnsresponder | 3 matched paths, 202,700 → 259,982 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 19 | libav-common | 2 matched paths, 5,595,544 → 5,555,552 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 20 | gst-plugins-httpdemux | 2 matched paths, 368,588 → 350,900 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 21 | luabind | 1 matched paths, 137,772 → 121,216 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 22 | soc-ir-interface | 2 matched paths, 26,416 → 64,760 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 23 | lib-ndp-pq-interface-tv | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | COVERAGE_GAP; runtime pending board |
| 24 | soc_vendor-user-bins | 7 matched paths, 150,392 → 131,214 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 25 | gst-plugins-dash | 4 matched paths, 1,953,072 → 1,799,124 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 26 | iotivity | 8 matched paths, 1,203,068 → 968,620 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 27 | org.tizen.webserver | 3 matched paths, 1,624,416 → 1,627,140 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |

| | **Total across 22 measured packages** | **57 matched paths, 13,784,988 → 13,298,286 B** | **−486,702 B (−3.53%)** |

In the 27-package cohort, 22 packages have at least one comparable installed ELF path. Across those paths, the Official LLVM image ships 475.29 KiB less .text than the GCC reference. Seven package totals grow. Five packages have no comparable path. The table measures installed bytes across two image snapshots. Effective compiler flags, source revisions and ISA mode must be checked per file before attributing the change to a compiler.

### Growth evidence and hypotheses for review

| Package | Change | Evidence and explanation to test |
|---|---:|---|
| soc-ir-interface | +38,344 B (+145.15%) | Two distinct installed regular files. Each grows from 13,208 to 32,380 B. The census estimates 31,788 B of A32 on each Official path. Test a change in instruction mode together with growth in matched or newly present functions. |
| feature-config-daemon | +32,840 B (+30.2%) | Two matched binaries include the daemon and gRPC wrapper. Test whether A32 code or larger generated functions concentrate the growth in one binary. |
| mdnsresponder | +57,282 B (+28.3%) | Three matched paths. The A32 census includes dns-sd. Compare dns-sd, mdnsd and the library separately before assigning the package delta to ISA. |
| capi-voice-source-manager-tv | +1,872 B (+12.2%) | One matched DSO. Compare the functions present in both snapshots and the exports present in only one to distinguish code generation from API changes. |
| capi-stt-wrapper-tv | +728 B (+10.9%) | One wrapper DSO. Larger existing wrappers or additional functions would explain a change of this size. Their symbol sizes distinguish the two. |
| vdlinux-usb-modules | +204 B (+52.0%) | The matched user executable is usb_gpio_toggle (392 → 596 B). Its small baseline magnifies a potential mode or instruction-selection difference. |
| org.tizen.webserver | +2,724 B (+0.17%) | Three matched files include lighttpd. Test which executable accounts for the net growth before connecting it to the webserver build flags. |

The two libir paths have different full-file SHA-256 values within each retained snapshot. GCC hash prefixes are 6681d02d and 41270b5d. Official prefixes are 5a372a66 and fbcffd02. The image reader excludes symlinks. These are distinct file contents under both paths, so both enter the installed-path total. The companion native readback measures per-section equality, actual inode and link count, function coverage, ISA and any recoverable compile flags.

## Changelog

37564293 → 37777148, identical source-package name and ELF path intersection. Sizes use section bytes. Set differences refer to assigned paths. Unknown ownership limits completeness. Published producer evidence and installed size coverage are separate.

Payload reconciliation True; GCC filelists available True.

NO_ELF_OR_ABSENT: remote-management, request-support, smarthub-connection-test

COVERAGE_GAP: lib-ndp-pq-interface-tv

[Owner evidence](../../../artifacts/evidence/0013an-rev4/owner-evidence.tsv) · [Revision history](06-07-rev5-changelog.md)
