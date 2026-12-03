# HQ Table — Packages Built with GCC / G++ in the LLVM Image

PM review · changed cells · 2 Dec 2026 · rev4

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

## Changelog

37564293 → 37777148, identical source-package name and ELF path intersection. Sizes use section bytes. Set differences refer to assigned paths. Unknown ownership limits completeness. Published producer evidence and installed size coverage are separate.

Payload reconciliation True; GCC filelists available True.

NO_ELF_OR_ABSENT: remote-management, request-support, smarthub-connection-test

COVERAGE_GAP: lib-ndp-pq-interface-tv

See the companion owner-evidence.tsv and rev3-to-rev4.md.
