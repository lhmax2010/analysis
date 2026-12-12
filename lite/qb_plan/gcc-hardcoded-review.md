# Regular GCC-hardcoded packages · Lite review

The HQ cohort contains 27 Product packages whose Makefile, CMakeLists or spec
selected gcc/g++ directly. Their regular-line shelves switch source-built
components to the build environment's CC/CXX. These source edits are outside
the shared LLVM Base. All 27 regular fix CLs are in S18.
[Original HQ table](../../reports/weekly/2026-11-20/06_HQ_Table_GCC_Gpp.md) ·
[Regular rev5 ELF evidence](../../reports/weekly/2026-11-27/06_HQ_Table_GCC_Gpp_rev5.md)

For every row, Lite needs its own head/source check if the product package is
present. A switch already landed at Lite head requires no shelf. If Lite still
hard-codes GCC, check that changing CC/CXX is intended and test both lanes before
reusing or porting the regular fix. This is a compiler-selection check. A package
that successfully compiles with GCC can still miss the Clang coverage sought
for the first LLVM Lite QB. The Native membership receipt will give a class for each CL.

| # | Product package | Regular source CL | Regular shelf CL | Lite handling if present |
|---:|---|---:|---:|---|
| 1 | boot-sound | 14220511 | 14448478 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 2 | libtv-player | 14297443 | 14448588 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 3 | ppi-display-control | 14233516 | 14448500 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 4 | request-support | 14247519 | 14448576 | Verify compiler selection via logs. Regular rev5 has no matched ELF evidence. |
| 5 | remote-management | 14278376 | 14448314 | Verify compiler selection via logs. Regular rev5 has no matched ELF evidence. |
| 6 | smarthub-connection-test | 14291540 | 14448485 | Verify compiler selection via logs. Regular rev5 has no matched ELF evidence. |
| 7 | display-control-impl-sec | 14233516 | 14448571 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 8 | org.tizen.UsbSyncDisplay | 14262074 | 14448681 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 9 | capi-mva-contextfw | 13738558 | 14448652 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 10 | capi-stt-wrapper-tv | 14231451 | 14448672 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 11 | capi-va-policy-tv | 14157547 | 14448655 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 12 | capi-voice-source-manager-tv | 13738558 | 14448674 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 13 | SZDrv_tools | 11438397 | 14448692 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 14 | nvt-pba-interface | 14268942 | 14448696 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 15 | vdlinux-usb-modules | 14267825 | 14448698 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 16 | streaming-accelerator | 13165389 | 14448705 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 17 | feature-config-daemon | 13733507 | 14448709 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 18 | mdnsresponder | 13747715 | 14450591 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 19 | libav-common | 14062264 | 14450650 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 20 | gst-plugins-httpdemux | 14085831 | 14451112 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 21 | luabind | 12912787 | 14452018 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 22 | soc-ir-interface | 13688992 | 14452133 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 23 | lib-ndp-pq-interface-tv | 14258004 | 14452243 | Verify compiler selection and ELF output. Regular rev5 has an ELF coverage gap. |
| 24 | soc_vendor-user-bins | 12927034 | 14452503 | Check the source-built ELF separately from retained GCC vendor binaries. |
| 25 | gst-plugins-dash | 14274649 | 14452597 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 26 | iotivity | 12913071 | 14452627 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
| 27 | org.tizen.webserver | 14131900 | 14452802 | Check the package's own compiler selection and port the CC/CXX fix if it persists. |
