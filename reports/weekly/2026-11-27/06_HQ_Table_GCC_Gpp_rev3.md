# HQ Table — Packages Built with GCC / G++ in the LLVM Image

PM review · changed cells · 27 Nov 2026

## Per-package list

| # | Package | GCC image → LLVM (.text) | Build / runtime |
|--:|---|---|---|
| 1 | boot-sound | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 2 | libtv-player | 0 matched paths, no matched .text measurement; GCC-only 2, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 3 | ppi-display-control | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 4 | request-support | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 5 | remote-management | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 6 | smarthub-connection-test | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | NO_ELF_OR_ABSENT; runtime pending board |
| 7 | display-control-impl-sec | 1 matched paths, 1,424 → 964 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 8 | org.tizen.UsbSyncDisplay | 0 matched paths, no matched .text measurement; GCC-only 9, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 9 | capi-mva-contextfw | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 10 | capi-stt-wrapper-tv | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 11 | capi-va-policy-tv | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 12 | capi-voice-source-manager-tv | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 13 | SZDrv_tools | 0 matched paths, no matched .text measurement; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 14 | nvt-pba-interface | 1 matched paths, 78,724 → 78,168 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 15 | vdlinux-usb-modules | 1 matched paths, 392 → 596 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 16 | streaming-accelerator | 0 matched paths, no matched .text measurement; GCC-only 3, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 17 | feature-config-daemon | 0 matched paths, no matched .text measurement; GCC-only 2, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 18 | mdnsresponder | 1 matched paths, 13,936 → 12,204 B; GCC-only 2, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 19 | libav-common | 0 matched paths, no matched .text measurement; GCC-only 2, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 20 | gst-plugins-httpdemux | 0 matched paths, no matched .text measurement; GCC-only 2, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 21 | luabind | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 22 | soc-ir-interface | 2 matched paths, 26,416 → 64,760 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 23 | lib-ndp-pq-interface-tv | 0 matched paths, no matched .text measurement; GCC-only 1, Official-only 0, .text unavailable 0 | COVERAGE_GAP; runtime pending board |
| 24 | soc_vendor-user-bins | 7 matched paths, 150,392 → 131,214 B; GCC-only 0, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 25 | gst-plugins-dash | 0 matched paths, no matched .text measurement; GCC-only 4, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 26 | iotivity | 0 matched paths, no matched .text measurement; GCC-only 8, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |
| 27 | org.tizen.webserver | 0 matched paths, no matched .text measurement; GCC-only 3, Official-only 0, .text unavailable 0 | CLANG_OBSERVED; runtime pending board |

## Changelog

37564293 → 37777148, identical source-package name and ELF path intersection. Sizes use section bytes. Set differences refer to assigned paths. Unknown ownership limits completeness. Published producer evidence and installed size coverage are separate.

Payload reconciliation True; GCC filelists available True.

NO_ELF_OR_ABSENT: remote-management, request-support, smarthub-connection-test

COVERAGE_GAP: lib-ndp-pq-interface-tv
