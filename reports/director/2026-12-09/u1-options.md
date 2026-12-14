# U1 options · director decision pending

The standard armv7l optflags in both GCC and LLVM already include `-mthumb`. The operator's baseline reported two Product packages with a different result. **tv-viewer** had 6,602 Thumb functions and one ARM function with GCC, and 7,460 ARM functions with LLVM. **tvcontrol-notify-manager** had 619 Thumb functions with GCC and 606 ARM functions with LLVM. The Product census and installed-image join below rank the candidates for paired GBS measurements. [Reported baseline and census](dec12-native-review.md#u1-product-isa-census)

## 12 December Product census

| Population | Linked ARM ELFs | Classified ARM bytes | Classified Thumb bytes | Unknown executable bytes |
| --- | ---: | ---: | ---: | ---: |
| GCC G 37564293 | 6,391 | 383,038,492 | 698,517,088 | 55,949,702 |
| Official LLVM 38075781 | 6,362 | 417,670,540 | 612,148,934 | 50,101,516 |

The Product repository census reported **108** matches that are mainly Thumb under GCC and mainly ARM under LLVM, plus **175** classified mainly ARM in both. It counted available RPMs. Four RPMs in each lane had partial ELF coverage, and one GCC RPM was held. The Product census uses classified code bytes. The separate installed-image census estimates A32 across platform and prd. [Product top flips](dec12-receipt-u1.md) · [Installed-image census](dec12-receipt-perf.md)

## Installed U1 flips · Official 38075781

The PM accepted the image-side result. The matched paths account for about **96.4%** of the LLVM−G image-wide A32 difference (**+24,873,239 B**). These are installed A32 estimates. Paired builds will measure the savings from changing the compiler mode. The Product RPM scan found 103 paths without identical bytes. The PM attributed the differences to image ELF post-processing with the build ID preserved. Provider tracing is closed. [Exact-byte search](dec14b-receipt-u1-providers.md)

**75 of 108 packages** have image paths. The distinct paths total **111** (104 ARM), **25,346,820 executable bytes** and **23,987,398 B estimated A32**.

| Image ISA mode | Paths | Executable bytes | Estimated A32 bytes |
| --- | --- | --- | --- |
| ARM | 104 | 25,141,756 | 23,967,917 |
| THUMB | 7 | 205,064 | 19,481 |

Package rows are sorted by estimated A32 bytes. A path associated with multiple package names appears in each applicable row and counts once in the totals above.

| Package | Image paths | ARM paths | Executable bytes | Estimated A32 bytes |
| --- | --- | --- | --- | --- |
| qte-bm | 8 | 8 | 9,460,964 | 8,823,794 |
| org.tizen.tv-viewer | 2 | 2 | 5,036,548 | 4,901,177 |
| com.samsung.tv.broadcastingmenu | 6 | 6 | 2,013,936 | 1,949,036 |
| org.tizen.pvr-service | 2 | 2 | 1,385,104 | 1,278,211 |
| libpisa-ipc | 6 | 6 | 916,288 | 842,793 |
| org.tizen.AVControl | 1 | 1 | 740,764 | 740,764 |
| org.tizen.volume-app | 1 | 1 | 518,592 | 506,247 |
| libslive-provider | 3 | 1 | 576,852 | 459,842 |
| bm_graphic_ui | 1 | 1 | 384,396 | 368,227 |
| org.tizen.tv.ci-app | 2 | 2 | 315,828 | 297,813 |
| org.tizen.stand-by-scan | 2 | 2 | 244,412 | 244,412 |
| pkgmgr-extension | 8 | 5 | 226,344 | 219,609 |
| webapi-tvs-plugin | 1 | 1 | 224,324 | 219,169 |
| capi-multiprofile-tv | 1 | 1 | 226,904 | 218,822 |
| webapi-unipicture-plugin | 1 | 1 | 164,264 | 164,264 |
| webapi-allshare-pepper-plugin | 1 | 1 | 161,680 | 158,544 |
| webapi-systemcontrol-pepper-plugin | 1 | 1 | 150,212 | 148,347 |
| webapi-broadcast-pepper-plugin | 1 | 1 | 147,936 | 143,093 |
| org.tizen.contents-recognition-api | 1 | 1 | 137,716 | 137,716 |
| webapi-debugtool-plugin | 1 | 1 | 118,360 | 112,168 |
| settings-api | 1 | 1 | 111,316 | 107,610 |
| webapi-timer-pepper-plugin | 1 | 1 | 108,632 | 106,747 |
| webapi-billing-pepper-plugin | 1 | 1 | 101,252 | 99,312 |
| webapi-appcommon-pepper-plugin | 1 | 1 | 95,612 | 90,777 |
| webapi-productinfo-pepper-plugin | 1 | 1 | 94,116 | 90,578 |
| feature-config-daemon | 2 | 1 | 152,924 | 90,210 |
| webapi-broadcastapputil-plugin | 1 | 1 | 90,608 | 88,112 |
| webapi-aifw-plugin | 2 | 2 | 85,796 | 83,199 |
| webapi-tvinfo-pepper-plugin | 1 | 1 | 81,692 | 78,219 |
| com.samsung.tv.TVGuardAgent | 3 | 3 | 75,028 | 74,679 |
| qte-bm-drm-plugin | 1 | 1 | 79,140 | 74,584 |
| webapi-sso-pepper-plugin | 1 | 1 | 73,000 | 68,821 |
| source-api | 1 | 1 | 66,868 | 64,090 |
| soc-ir-interface | 2 | 2 | 66,256 | 63,576 |
| webapi-widgetdata-pepper-plugin | 2 | 2 | 65,156 | 62,085 |
| webapi-avinfo-pepper-plugin | 1 | 1 | 63,180 | 61,591 |
| org.tizen.stand-by-scan-plugin | 1 | 1 | 57,876 | 57,876 |
| com.samsung.tv.antenna-selection | 1 | 1 | 52,128 | 50,109 |
| webapi-was-pepper-plugin | 1 | 1 | 47,932 | 46,903 |
| watchtogether-pepper-plugin | 1 | 1 | 42,884 | 41,700 |
| webapi-googlecast-plugin | 1 | 1 | 40,088 | 38,562 |
| webapi-unifiedauthentication-pepper-plugin | 1 | 1 | 39,920 | 38,546 |
| webapi-samsunghealth-pepper-plugin | 1 | 1 | 39,088 | 38,382 |
| webapi-contentsinfo-pepper-plugin | 1 | 1 | 36,980 | 35,639 |
| qte-bm-rc-plugin | 1 | 1 | 35,760 | 33,414 |
| webapi-securityapp-pepper-plugin | 1 | 1 | 32,408 | 30,838 |
| webapi-systeminfo-pepper-plugin | 1 | 1 | 31,960 | 30,798 |
| webapi-displayrotator-pepper-plugin | 1 | 1 | 31,244 | 29,759 |
| webapi-logging-pepper-plugin | 1 | 1 | 30,004 | 28,499 |
| vddebugmenu | 3 | 3 | 26,192 | 23,480 |
| webapi-pms-plugin | 1 | 1 | 25,468 | 23,405 |
| webapi-audiocapture-pepper-plugin | 1 | 1 | 23,572 | 22,328 |
| webapi-deviced-pepper-plugin | 1 | 1 | 23,216 | 22,277 |
| webapi-cec-plugin | 1 | 1 | 21,808 | 20,852 |
| webapi-aisound-pepper-plugin | 1 | 1 | 20,216 | 18,899 |
| coreapp-api | 1 | 1 | 18,956 | 18,170 |
| webapi-systemdebug-plugin | 1 | 1 | 15,468 | 14,480 |
| webapi-terms-pepper-plugin | 1 | 1 | 11,208 | 10,527 |
| webapi-oobepromotion-pepper-plugin | 1 | 1 | 9,768 | 9,219 |
| webapi-hdr10pluscloud-plugin | 1 | 1 | 8,556 | 7,979 |
| webapi-adinfo-pepper-plugin | 1 | 1 | 8,108 | 7,524 |
| WebProduct | 1 | 1 | 7,644 | 7,094 |
| pkgmgr-extension-lib | 1 | 1 | 7,452 | 6,857 |
| webapi-openvpn-plugin | 1 | 1 | 6,832 | 6,453 |
| libCSI-debugmenu | 2 | 2 | 7,208 | 6,443 |
| capi-csa-api-tv | 1 | 1 | 6,788 | 6,249 |
| ssdmservice-api | 1 | 1 | 5,884 | 5,401 |
| psa-legacy | 1 | 1 | 3,680 | 3,477 |
| webapi-xrfw-pepper-plugin | 1 | 1 | 3,808 | 3,406 |
| libhdr10plus-cloudgaming-api | 1 | 1 | 3,428 | 2,965 |
| vddebugmenu-perf | 1 | 1 | 2,144 | 1,791 |
| vddebugmenu-release | 1 | 1 | 2,144 | 1,791 |
| vdlinux-usb-modules | 1 | 1 | 780 | 650 |
| vdlinux-usb-modules-perf | 1 | 1 | 780 | 650 |
| com.samsung.tv.aria-engine | 1 | 0 | 508 | 0 |

### Matched build-file evidence for the top 15

Evidence is from the retained local P4 source scan matched by package and Product SRPM. The exact shipped source revision and effective compile argv are unverified.

| Package | Product source RPM | Retained build-file lines |
| --- | --- | --- |
| qte-bm | qte-bm-5.5.1-1.src.rpm | PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:115 — unset CFLAGS CXXFLAGS LDFLAGS<br>PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:121 — export CFLAGS="-O2 -Wall -fno-common -fsigned-char -fno-strict-aliasing -fPIE -pie -Wl,-z,relro,-z,now -fstack-protector-strong -D_FORTIFY_SOURCE=2 -U__ARM_NEON__"<br>PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:122 — export CXXFLAGS="-O2 -Wall -fno-common -fsigned-char -fno-strict-aliasing -fPIE -pie -Wl,-z,relro,-z,now -fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wno-enum-constexpr-conversion -U__ARM_NEON__"<br>PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:125 — echo QMAKE_CXXFLAGS += ${CXXFLAGS} &gt;&gt;./src/qt-everywhere-opensource-src-5.5.1/qtbase/mkspecs/common/g++-base.conf<br>PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:126 — echo QMAKE_CFLAGS += ${CFLAGS} &gt;&gt;./src/qt-everywhere-opensource-src-5.5.1/qtbase/mkspecs/common/g++-base.conf<br>PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm/packaging/qte-bm.spec:226 — Cflags: -I${includedir} @PC_CFLAGS@ |
| org.tizen.tv-viewer | org.tizen.tv-viewer-0.3.8-1.src.rpm | PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:223 — export CFLAGS=" -DEFL_BETA_API_SUPPORT"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:225 — export CFLAGS="-Wl,--as-needed ${CFLAGS}"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:226 — export CXXFLAGS="-Wl,--as-needed ${CXXFLAGS}"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:228 — export CFLAGS="$CFLAGS -DTIZEN_VD_EMULATOR"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:229 — export CXXFLAGS="$CXXFLAGS -DTIZEN_VD_EMULATOR"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:233 — export CFLAGS+=" -fprofile-arcs -ftest-coverage -DGCOV"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:234 — export CXXFLAGS+=" -fprofile-arcs -ftest-coverage -DGCOV"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:283 — export CFLAGS="$CFLAGS %{?__vd_cflags}"<br>PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app/packaging/org.tizen.tv-viewer.spec:284 — export CXXFLAGS="$CXXFLAGS %{?__vd_cxxflags}" |
| com.samsung.tv.broadcastingmenu | com.samsung.tv.broadcastingmenu-0.1-1.src.rpm | PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/packaging/com.samsung.tv.broadcastingmenu.spec:131 — export CFLAGS+=" -DEFL_BETA_API_SUPPORT -D_FORTIFY_SOURCE=2"<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:144 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLGAS} -fPIC")<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:145 — SET(CMAKE_CXX_FLAGS "${CMAKE_C_FLAGS} -fPIE -fPIC")<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:148 — string(REGEX REPLACE "-flto( &#124;$)" "-flto=auto\\1" CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS}")<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:149 — message("CMAKE_CXX_FLAGS after LTO fix: ${CMAKE_CXX_FLAGS}")<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:238 — target_compile_options(${PROJECT_NAME} PRIVATE	$&lt;$&lt;CXX_COMPILER_ID:GNU&gt;:-Wno-psabi&gt;)<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/CMakeLists.txt:256 — target_compile_options(${LIB_CSHARP_NAME} PRIVATE	$&lt;$&lt;CXX_COMPILER_ID:GNU&gt;:-Wno-psabi&gt;)<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/csharpGadgetSupport/CMakeLists.txt:75 — set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fPIE -fvisibility=hidden -fvisibility-inlines-hidden -O2 ${EXTRA_CFLAGS}")<br>PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu/csharpGadgetSupport/CMakeLists.txt:76 — set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17 -Wall -Wextra -Wnon-virtual-dtor -Wno-variadic-macros -Werror") |
| org.tizen.pvr-service | org.tizen.pvr-service-5.18.1-1.src.rpm | PLATFORM/BROADCAST/Broadcast-mw/pvr-service/packaging/org.tizen.pvr-service.spec:113 — export CFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/packaging/org.tizen.pvr-service.spec:114 — export CXXFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:6 — SET(CMAKE_CXX_FLAGS "-std=c++0x")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:231 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLGAS}")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:232 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fno-strict-aliasing")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:234 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fno-strict-aliasing -Wall -fPIE -pie")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:235 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CFLAGS} -fstack-protector-strong -Wl,-z,relro -D_FORTIFY_SOURCE=2 -Os -fPIE -pie -Wno-format-truncation")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:237 — MESSAGE("CMAKE_CXX_FLAGS: ${CMAKE_CXX_FLAGS}")<br>PLATFORM/BROADCAST/Broadcast-mw/pvr-service/CMakeLists.txt:241 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fprofile-arcs -ftest-coverage") |
| libpisa-ipc | libpisa-ipc-2.10.11-1.src.rpm | PLATFORM/SERVICE/PISA/pisa-ipc/packaging/libpisa-ipc.spec:95 — export CFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"<br>PLATFORM/SERVICE/PISA/pisa-ipc/packaging/libpisa-ipc.spec:96 — export CXXFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"<br>PLATFORM/SERVICE/PISA/pisa-ipc/packaging/libpisa-ipc.spec:108 — export CFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/SERVICE/PISA/pisa-ipc/packaging/libpisa-ipc.spec:109 — export CXXFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/SERVICE/PISA/pisa-ipc/CMakeLists.txt:53 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS}")<br>PLATFORM/SERVICE/PISA/pisa-ipc/CMakeLists.txt:54 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CFLAGS}  -std=c++11")<br>PLATFORM/SERVICE/PISA/pisa-ipc/CMakeLists.txt:57 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wno-unused-command-line-argument")<br>PLATFORM/SERVICE/PISA/pisa-ipc/CMakeLists.txt:58 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wno-unused-command-line-argument")<br>PLATFORM/SERVICE/PISA/pisa-ipc/pisa-ipc-echo-service/CMakeLists.txt:40 — SET(CMAKE_C_FLAGS "-w ${CMAKE_C_FLAGS} ${EXTRA_FLAGS} ") |
| org.tizen.AVControl | org.tizen.AVControl-0.2.0-1.src.rpm | PLATFORM/BROADCAST/Core-app/tv-control/avcontrol-app/packaging/org.tizen.AVControl.spec:68 — export CXXFLAGS=" -DEFL_BETA_API_SUPPORT "<br>PLATFORM/BROADCAST/Core-app/tv-control/avcontrol-app/CMakeLists.txt:127 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CXXFLGAS} -std=c++11 -fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wl,-z,relro -fPIE -pie") |
| org.tizen.volume-app | org.tizen.volume-app-0.1.4-1.src.rpm | PLATFORM/BROADCAST/Core-app/tv-control/volume-app/packaging/org.tizen.volume-app.spec:97 — export CFLAGS=" -DEFL_BETA_API_SUPPORT "<br>PLATFORM/BROADCAST/Core-app/tv-control/volume-app/packaging/org.tizen.volume-app.spec:124 — export CFLAGS="$CFLAGS %{?__vd_cflags}"<br>PLATFORM/BROADCAST/Core-app/tv-control/volume-app/packaging/org.tizen.volume-app.spec:125 — export CXXFLAGS="$CXXFLAGS %{?__vd_cxxflags}"<br>PLATFORM/BROADCAST/Core-app/tv-control/volume-app/CMakeLists.txt:135 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS} -Werror=return-type")<br>PLATFORM/BROADCAST/Core-app/tv-control/volume-app/CMakeLists.txt:138 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS} -Werror=return-type  -DVCS=\\\"${_VCS}\\\"")<br>PLATFORM/BROADCAST/Core-app/tv-control/volume-app/CMakeLists.txt:141 — SET(CMAKE_CXX_FLAGS "${CMAKE_C_FLAGS} -fstack-protector-strong -D_FORTIFY_SOURCE=2 -O1 -Wl,-z,relro -fPIE -pie") |
| libslive-provider | libslive-provider-0.2-1.src.rpm | PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/packaging/slive-provider.spec:63 — export CFLAGS="$CFLAGS"<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/packaging/slive-provider.spec:64 — export CXXFLAGS="$CXXFLAGS "<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/CMakeLists.txt:59 — set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CFLGAS} -std=c++0x -fstack-protector-strong -Wl,-z,relro -D_FORTIFY_SOURCE=2 -fPIE -pie")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/CMakeLists.txt:60 — set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CXXFLGAS}")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/CMakeLists.txt:61 — set(CMAKE_CXX_FLAGS_DEBUG "-O0 -g")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/CMakeLists.txt:62 — set(CMAKE_CXX_FLAGS_RELEASE "-O2")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/src/watcher/CMakeLists.txt:18 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${flag}")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/ut/CMakeLists.txt:25 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS}")<br>PLATFORM/HYBRIDSERVICE/TVPlusService/slive-provider/ut/CMakeLists.txt:26 — SET(CMAKE_CXX_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS} -std=c++0x" ) |
| bm_graphic_ui | bm_graphic_ui-5.1-1.src.rpm | PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_ui/CMakeLists.txt:23 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CXXFLAGS}") |
| org.tizen.tv.ci-app | org.tizen.tv.ci-app-4.01-1.src.rpm | PLATFORM/BROADCAST/Broadcast-app/ci-app/packaging/org.tizen.tv.ci-app.spec:97 — export CXXFLAGS+=" -DEFL_BETA_API_SUPPORT "<br>PLATFORM/BROADCAST/Broadcast-app/ci-app/CMakeLists.txt:135 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLAGS} ${GCC_COMPILE_FLAGS}")<br>PLATFORM/BROADCAST/Broadcast-app/ci-app/CMakeLists.txt:136 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${EXTRA_CFLAGS} ${GCC_COMPILE_FLAGS}")<br>PLATFORM/BROADCAST/Broadcast-app/ci-app/CMakeLists.txt:139 — execute_process( COMMAND ${CMAKE_CXX_COMPILER} -dumpversion OUTPUT_VARIABLE GCC_VERSION )<br>PLATFORM/BROADCAST/Broadcast-app/ci-app/CMakeLists.txt:144 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17") |
| org.tizen.stand-by-scan | org.tizen.stand-by-scan-0.3-1.src.rpm | PLATFORM/BROADCAST/Broadcast-app/stand-by-scan/packaging/org.tizen.stand-by-scan.spec:59 — export CFLAGS="-Wl,-z,relro -D_FORTIFY_SOURCE=2"<br>PLATFORM/BROADCAST/Broadcast-app/stand-by-scan/CMakeLists.txt:62 — SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLGAS} -fPIE -pie -Wl,-z,relro -fstack-protector-strong -D_FORTIFY_SOURCE=2")<br>PLATFORM/BROADCAST/Broadcast-app/stand-by-scan/CMakeLists.txt:63 — set(CMAKE_CXX_FLAGS "${CMAKE_C_FLAGS} -std=gnu++14") |
| pkgmgr-extension | pkgmgr-extension-1.13.4-1.src.rpm | PLATFORM/APPFW/Appfw/pkgmgr-extension/packaging/pkgmgr-extension.spec:77 — export CFLAGS="$CFLAGS %{?__vd_cflags}"<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/packaging/pkgmgr-extension.spec:78 — export CXXFLAGS="$CXXFLAGS %{?__vd_cxxflags}"<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/CMakeLists.txt:13 — SET(CMAKE_CXX_FLAGS "-std=c++17 -O2")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/lib/CMakeLists.txt:17 — SET(CMAKE_CXX_FLAGS "-Wall -Werror -fvisibility=hidden -fPIC -fstack-protector-strong -std=c++17 ${CMAKE_CXX_FLAGS} ${EXTRA_CFLAGS}")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/plugin_parser/buildinfo_parser/CMakeLists.txt:19 — SET(CMAKE_C_FLAGS "-Wall -Werror -fvisibility=hidden -fPIC ${CMAKE_C_FLAGS} ${EXTRA_CFLAGS}")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/tools/appfw_db_recovery/CMakeLists.txt:23 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${flag}")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/tools/appfw_db_recovery/CMakeLists.txt:25 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fstack-protector-strong -D_FORTIFY_SOURCE=2 -fPIE")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/tools/pkg_clean/CMakeLists.txt:20 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${flag}")<br>PLATFORM/APPFW/Appfw/pkgmgr-extension/tools/pkg_clean/CMakeLists.txt:22 — SET(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fstack-protector-strong -D_FORTIFY_SOURCE=2 -fPIE") |
| webapi-tvs-plugin | webapi-tvs-plugin-1.5-1.src.rpm | PLATFORM/WEB/Ws-sef/webapi/webapi-tvs-plugin/packaging/webapi-tvs-plugin.spec:59 — export CFLAGS="-Wl,--as-needed $CFLAGS"<br>PLATFORM/WEB/Ws-sef/webapi/webapi-tvs-plugin/packaging/webapi-tvs-plugin.spec:60 — export CXXFLAGS="-Wl,--as-needed $CXXFLAGS" |
| capi-multiprofile-tv | capi-multiprofile-tv-1.4.2-1.src.rpm | PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:90 — export CFLAGS="-Wall -Werror -fPIE -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-Wl,-z,relro"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:91 — export CXXFLAGS="-Wall -Werror -fPIE -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-Wl,-z,relro"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:93 — export CFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:94 — export CXXFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:106 — export CFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/packaging/capi-multiprofile-tv.spec:107 — export CXXFLAGS+=" -fprofile-arcs -ftest-coverage"<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/CMakeLists.txt:85 — target_compile_options(multiprofile-mapi PRIVATE<br>PLATFORM/SERVICE/Multiprofile/capi-multiprofile-service/tc/CMakeLists.txt:90 — target_compile_options(multiprofile_mapi_test PRIVATE |
| webapi-unipicture-plugin | webapi-unipicture-plugin-1.0.0-0.src.rpm | No build-file lines in the returned packet. Native evidence pending. |

The earlier driver probe stopped with `No source package found`. It needs no rerun. The first five packages are staged for paired measurements under the published build.conf, with the current source as control and a package-local `-mthumb` flag-route change as the treatment. [Paired build review](dec14b-u1-thumb-pairs-review.md)

## Options

| | A · Per-package build-option fixes | B · Thumb default in LLVM Base Clang |
| --- | --- | --- |
| Files changed | Each confirmed source package's RPM spec, CMake or Makefile, or package toolchain file at the point where it drops the standard optflags. Record one evidence and control pair per change. | LLVM Base `llvm.spec` adds armv7l `-mthumb` to the generated `clang.cfg`. Installed `clang++.cfg` follows the existing symlink. The existing `clang-force-options` mechanism could deliver the default for an audited set of builds, using its prep/build hooks and exclusions. |
| Packages affected | Selected user-space packages with confirmed missing optflags and ARM output. Test one ISA change at a time where adding the full optflags would also change optimization, hardening, or LTO. | Every armv7l Clang compile that loads the modified default config and leaves its ISA unspecified. That includes possible Base packages, modules, and generated-code tools. Standard-optflags Thumb compiles should retain their mode. Inventory which native and accelerator drivers actually load the config. |
| Explicit ISA settings | Preserve package and source overrides. Put any restored default before explicit `-marm` or `-mthumb` and verify the final compiler arguments. Authored assembly directives retain their semantics. | Clang reads the default config before explicit driver arguments. On the tested driver, explicit `-marm` and `-mthumb` select ARM and Thumb, respectively. Verify this for prefixed and cross drivers, response files, and assembler paths. |
| Risks and open questions | How many packages really drop the flags? Who owns each override? Restoring the whole optflags can change more than the ISA. Multiple package-specific recipes may drift as packages are rebased. | How many Clang invocations inherit the config, including kernel and module builds? Which exclusions depend on a bare driver default? A config-level default reaches more code than the Product flip list. Verify explicit non-armv7l targets, bootstrap compilers, JIT/FFI and accelerator paths. A force-options path additionally needs parity between prep/build hooks, exemptions, and cleanup. |
| Controlled comparison | Pair each changed package against the same shipped source, LLVM Base, toolchain, optimization level, SSP, LTO and MLGO inputs. Recheck its consumers and any overlapping exclusions. | Compare the same Product source set against the same Base build inputs with only the driver default changed. Record Base and Product scope, package argv, build IDs, and image-level ELF, unwind and section-size changes. Recheck every affected package family and the exclusion cohort. |

## C1–C8 verification

| Gate | What to recheck for either option | Scope |
| --- | --- | --- |
| C1 · ARM-only source | Inline and explicit assembly, instruction widths, jump tables, returns and actual per-TU ISA flags. | A · each changed package. B · affected image and Base populations. |
| C2 · Interworking | ARM ↔ Thumb branches, entry state, returns, prepended thunks and prebuilt callers/providers. | A · changed ELF dependencies and consumers. B · full affected cross-ISA boundary set. |
| C3 · ABI | SONAME, imports/exports, symbol versions and binding/types, object/TLS sizes, NEEDED and newly undefined imports. Review function-size changes. | A · matched package and consumers. B · matched installed ELF paths including changed Base libraries. |
| C4 · Frame and unwind | Frame walkers, r11 assumptions, exidx/extab and symbolic unwind coverage. Preserve a candidate for later runtime validation. | A · affected consumers and paths. B · affected image and Base libraries. |
| C5 · Generated code | JIT generators, FFI trampolines, generated flags and callbacks. Check emitted ISA and native boundaries. | A · if a selected package participates. B · audit all participating toolchains. |
| C6 · Exclusions | Kernel, external modules, bootloader, TEE, firmware and explicitly ARM source. Compare build argv, triples, mapping symbols and protected outputs. | A · confirm unchanged inputs and overlapping units. B · verify all known exemptions. |
| C7 · Thumb IT | Count mapped multi-slot IT blocks and 32-bit instructions inside IT. Record unknown coverage and keep the later ITD/board gate. | A · changed ELF paths. B · full affected roster. |
| C8 · Alignment | Screen Thumb LDRD/STRD/LDM/STM sites. Keep the later matched alignment-counter and SIGBUS checks. | A · changed ELF paths. B · full affected roster. |

The AVControl pilot measured **736,944 → 441,362 B** of `.text` (**−40.1%**), with corresponding mapped A32 of **693,820 → 88 B**. Re-run the same matched AVControl comparison if it falls in the treatment. For A, use it as a package comparison if that package qualifies, or check it as an unchanged control. For B, use it as one control for the driver-default policy and measure the change across the installed image. The AVControl result is a file measurement. [Pilot result and C1–C8 plan](../../weekly/2026-11-27/draft-data.md#thumb-2-acceptance-plan--official-qb-37777148)

## TEST-ONLY Base packaging prototype

The diff targets the retained Tizen 10.0 Base Dev LLVM `llvm.spec` with SHA-256 `c3a1f3c4363683f6142678d60d6518c50c69dfc1ecd2a7fc0b4cbf3d708b9378`. It leaves the existing target, resource directory and file-offset defaults in place and appends `-mthumb` only in the armv7l packaging condition. The patch applied in a private copy with `patch --dry-run --batch --fuzz=0 -p1`, then with the same options for the actual test copy. [TEST-ONLY diff](../../../artifacts/patches/0013bh-night/u1-thumb-default-test-only.patch) · [Retained packaging section](../../../artifacts/patches/active-llvm.spec-part-02.txt)

The workstation test used local Clang **18.1.3** with a private `clang.cfg` containing `-target armv7l-tizen-linux-gnueabi` and `-D_FILE_OFFSET_BITS=64`. It compiled `int probe(int x) { return x + 1; }` using `clang -c probe.c`, then repeated it after adding the prototype's `-mthumb` line. The freestanding source required no Tizen sysroot. [Workstation ELF mapping-symbol evidence](../../../artifacts/evidence/0013bh/dec12-14/u1-clang-default.txt)

| Driver invocation | ELF code mapping | Function entry |
| --- | --- | --- |
| Plain `clang -c`, reference config | `$a.0` · ARM | Even |
| Plain `clang -c`, prototype config | `$t.0` · Thumb | Odd |
| Prototype `clang -marm -c` | `$a.0` · ARM | Even |
| Prototype `clang -mthumb -c` | `$t.0` · Thumb | Odd |
| Prototype `clang++ -c`, shared config symlink | `$t.0` · Thumb | Odd |

The production LLVM Base build, driver variants and image-level checks remain for review if the director selects B. Prototype only.
