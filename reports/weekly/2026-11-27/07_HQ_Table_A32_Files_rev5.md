# HQ Table — ARM-Generated (A32) Files in the LLVM Image

PM review · 2 Dec 2026 · rev5

## 1. Analysis

480 ARM-predominant loadable files. 177 kernel module paths counted separately. Cause classes carried by path describe the 20 Nov evidence. New compiler-command attribution requires the build log. Unknown owners have their own group.

The join assigns an owner to 449 of 480 files. The remaining 31 all returned NO_MATCH from the eligible ownership evidence. They had no qualifying candidate in that index. No row in this set had conflicting candidates. A filename alone cannot establish which installed RPM supplied it.

| Unmatched path family | Files |
|---|---:|
| Loader and C runtime paths | 12 |
| Application payload and bundled paths | 9 |
| Other standalone executables and libraries | 4 |
| Wireless helper paths | 4 |
| SZDrv filesystem tools | 2 |

Use the installed RPM database and manifest on the matched board for the loader, libraries and tools. For bundled paths also check the containing application package and distinguish bundle ownership from ownership of the extracted member.

## 2. Per-file list

### Assigned owner

| Byte rank | Package | File | Est. A32 B | Est. A32 KiB | Marker | Likely cause | 20 Nov path |
|--:|---|---|--:|--:|---|---|---|
| 92 | glibc | /usr/sbin/glibc_post_upgrade | 277676 | 271.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 111 | glibc | /usr/bin/localedef | 200282 | 195.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 246 | glibc-locale | /usr/lib/gconv/ISO-2022-JP.so | 32478 | 31.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 257 | glibc | /usr/bin/iconv | 30312 | 29.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 261 | glibc-locale | /usr/lib/gconv/ISO-2022-CN-EXT.so | 28861 | 28.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 290 | glibc-locale | /usr/lib/gconv/ISO-2022-CN.so | 20181 | 19.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 291 | glibc-locale | /usr/lib/gconv/ISO-2022-JP-3.so | 20118 | 19.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 318 | glibc | /usr/bin/locale | 13326 | 13.0 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 319 | glibc-locale | /usr/lib/gconv/ISO646.so | 13007 | 12.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 328 | glibc-locale | /usr/lib/gconv/UTF-7.so | 10914 | 10.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 329 | glibc-locale | /usr/lib/gconv/TSCII.so | 10701 | 10.5 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 333 | glibc-locale | /usr/lib/gconv/GBK.so | 10471 | 10.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 339 | glibc | /usr/sbin/iconvconfig | 9647 | 9.4 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 346 | glibc | /usr/bin/gencat | 9170 | 9.0 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 350 | glibc-locale | /usr/lib/gconv/EUC-TW.so | 8606 | 8.4 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 357 | glibc-locale | /usr/lib/gconv/EUC-CN.so | 8002 | 7.8 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 362 | glibc-locale | /usr/lib/gconv/GB18030.so | 7752 | 7.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 363 | glibc | /usr/bin/getent | 7743 | 7.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 368 | glibc-locale | /usr/lib/gconv/JOHAB.so | 7471 | 7.3 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 370 | glibc-locale | /usr/lib/gconv/SHIFT_JISX0213.so | 7367 | 7.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 371 | glibc-locale | /usr/lib/gconv/EUC-JISX0213.so | 7365 | 7.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 374 | glibc-locale | /usr/lib/gconv/EUC-JP-MS.so | 6978 | 6.8 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 375 | glibc-locale | /usr/lib/gconv/BIG5.so | 6895 | 6.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 378 | glibc-locale | /usr/lib/gconv/ISO-2022-KR.so | 6750 | 6.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 381 | glibc-locale | /usr/lib/gconv/CP1255.so | 6440 | 6.3 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 382 | glibc-locale | /usr/lib/gconv/CP1258.so | 6399 | 6.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 384 | glibc-locale | /usr/lib/gconv/UHC.so | 6209 | 6.1 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 385 | glibc-locale | /usr/lib/gconv/BIG5HKSCS.so | 6173 | 6.0 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 386 | glibc-locale | /usr/lib/gconv/CP932.so | 6141 | 6.0 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 387 | glibc-locale | /usr/lib/gconv/EUC-JP.so | 6070 | 5.9 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 388 | glibc-locale | /usr/lib/gconv/IBM930.so | 6032 | 5.9 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 390 | glibc-locale | /usr/lib/gconv/IBM939.so | 5927 | 5.8 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 392 | glibc-locale | /usr/lib/gconv/TCVN5712-1.so | 5853 | 5.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 393 | glibc-locale | /usr/lib/gconv/IBM937.so | 5848 | 5.7 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 394 | glibc-locale | /usr/lib/gconv/IBM935.so | 5768 | 5.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 395 | glibc-locale | /usr/lib/gconv/IBM933.so | 5728 | 5.6 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 398 | glibc-locale | /usr/lib/gconv/ANSI_X3.110.so | 5485 | 5.4 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 400 | glibc-locale | /usr/lib/gconv/IBM1390.so | 5382 | 5.3 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 401 | glibc-locale | /usr/lib/gconv/IBM1399.so | 5382 | 5.3 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 404 | glibc-locale | /usr/lib/gconv/EUC-KR.so | 5291 | 5.2 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 405 | glibc-locale | /usr/lib/gconv/ISO_6937-2.so | 5249 | 5.1 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 406 | glibc-locale | /usr/lib/gconv/ISO_6937.so | 5249 | 5.1 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 407 | glibc-locale | /usr/lib/gconv/SJIS.so | 5233 | 5.1 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 412 | glibc-locale | /usr/lib/gconv/UTF-16.so | 4995 | 4.9 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 457 | glibc | /usr/libexec/getconf/getconf | 1938 | 1.9 | GCC_ONLY | Base GCC build without the wrapper (historical path) | retained |
| 1 | vd_memps | /usr/lib/bpftrace/libLLVM.so.19.1 | 50712229 | 49523.7 | GCC_ONLY | Bundled prebuilt (historical path) | retained |
| 2 | vd_memps | /usr/lib/bpftrace/libclang-cpp.so.19.1 | 49442060 | 48283.3 | GCC_ONLY | Bundled prebuilt (historical path) | retained |
| 3 | vd_memps | /usr/lib/bpftrace/libclang.so.19.1 | 27835343 | 27183.0 | GCC_ONLY | Bundled prebuilt (historical path) | retained |
| 13 | vd_memps | /usr/bin/bpftrace32 | 3961092 | 3868.3 | GCC_ONLY | Bundled prebuilt (historical path) | retained |
| 56 | vd_memps | /usr/lib/bpftrace/libbcc_bpf.so.0 | 533367 | 520.9 | CLANG_LLVM | Bundled prebuilt (historical path) | retained |
| 10 | org.tizen.tv-viewer | /usr/apps/org.tizen.tv-viewer/bin/tv-viewer | 4693514 | 4583.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 109 | org.tizen.tv-viewer | /usr/apps/org.tizen.tv-viewer/bin/tvcontrol-notify-manager | 207663 | 202.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 211 | ep-hotel-menu-provider | /usr/ug/lib/libug-ep-tv-viewer.so.0.1 | 50094 | 48.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 161 | pkgmgr-extension | /etc/pkgmgr-extension/vd_package_manager | 101188 | 98.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 209 | pkgmgr-extension | /etc/pkgmgr-extension/pkg_migration | 50167 | 49.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 262 | pkgmgr-extension | /etc/pkgmgr-extension/pkg_preload | 28754 | 28.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 273 | pkgmgr-extension | /etc/pkgmgr-extension/pkg_clean | 24445 | 23.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 311 | pkgmgr-extension | /usr/bin/appfw_db_recovery | 14826 | 14.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 376 | pkgmgr-extension-lib | /usr/lib/libpkgmgr-extension.so | 6857 | 6.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 248 | soc-ir-interface | /prd/usr/lib/libir.so | 31788 | 31.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 249 | soc-ir-interface | /prd/usr/lib/libir.so.1 | 31788 | 31.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 6 | gst-ffmpeg | /usr/local/lib/libavcodec.so | 7737847 | 7556.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 7 | nnstreamer-tensorflow2-lite | /usr/lib/nnstreamer/filters/libnnstreamer_filter_tensorflow2-lite.so | 5906009 | 5767.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 8 | inference-engine-tflite | /usr/lib/libinference-engine-tflite.so | 5902781 | 5764.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 9 | libav-common | /usr/lib/libavcodec_common.so.55.52.102 | 4844273 | 4730.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 14 | sensor-hal-accelerometer-sensor | /usr/lib/sensor/libsensor-hal-accelerometer-sensor.so | 3509204 | 3427.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 15 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Widgets.so.5.5.1 | 2856722 | 2789.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 17 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Core.so.5.5.1 | 2565323 | 2505.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 18 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Gui.so.5.5.1 | 2540103 | 2480.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 19 | rpm | /usr/lib/librpm.so.3.1.0 | 2393580 | 2337.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 20 | org.tizen.mbr-daemon | /usr/bin/mbr-daemon | 1777388 | 1735.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 22 | org.tizen.webserver | /usr/apps/org.tizen.webserver/bin/liblighttpd.so | 1515604 | 1480.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 23 | sys-tools | /usr/bin/target_view/python3/bin/python3.5m | 1381054 | 1348.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 24 | ncnn | /usr/lib/libncnn.so | 1315769 | 1284.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 27 | playready | /usr/lib/libplayready.so.0.1.0 | 1256847 | 1227.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 28 | vdfs | /prd/usr/bin/mkfs.vdfs | 1157076 | 1130.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 29 | vdfs | /prd/usr/bin/tune.vdfs | 1155242 | 1128.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 30 | vdfs | /prd/usr/bin/fsck.vdfs | 1155216 | 1128.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 31 | vdfs | /prd/usr/bin/unpack.vdfs | 1154906 | 1127.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 34 | webapi-plugins-avplay | /usr/lib/tizen-extensions-crosswalk/libwebapis_avplaystore.so | 1015504 | 991.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 38 | gst-plugins-dash | /usr/lib/libdash.so | 957528 | 935.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 39 | bluetooth-frwk | /usr/lib/libbluetooth-api.so.1.0.0 | 952159 | 929.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 40 | webapi-plugins-avplay | /usr/lib/tizen-extensions-crosswalk/libwebapis_avplay.so | 939668 | 917.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 42 | libpisa-ipc | /usr/lib/libpisa-ipc.so | 830041 | 810.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 43 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_mediacontroller.so | 790220 | 771.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 44 | org.tizen.AVControl | /usr/apps/org.tizen.AVControl/bin/AVControl | 740764 | 723.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 46 | playready | /usr/lib/libplayready3.so.0.1.0 | 649013 | 633.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 47 | org.tizen.pvr-service | /usr/lib/libpvr-service-interface.so | 645117 | 630.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 48 | org.tizen.pvr-service | /usr/bin/pvr-service | 633094 | 618.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 49 | gst-ffmpeg | /usr/local/lib/libavformat.so | 621051 | 606.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 50 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_bluetooth.so | 605497 | 591.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 51 | libgcrypt | /usr/lib/libgcrypt.so.20.5.0 | 594836 | 580.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 52 | gst-ffmpeg-atsc3 | /usr/lib/gstreamer-1.0/libgstffmpegatsc3.so | 565874 | 552.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 54 | deviced | /usr/bin/deviced | 563400 | 550.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 55 | com.samsung.tv.broadcastingmenu | /usr/lib/libbroadcastmenu-csharpGadgetSupport.so | 536441 | 523.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 57 | com.samsung.tv.broadcastingmenu | /usr/apps/com.samsung.tv.broadcastingmenu/bin/broadcastingmenu | 528578 | 516.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 60 | org.tizen.volume-app | /usr/apps/org.tizen.volume-app/bin/volume-app | 506247 | 494.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 61 | aurum-bootstrap | /usr/apps/org.tizen.aurum-bootstrap/bin/aurum-bootstrap | 490824 | 479.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 62 | bluetooth-frwk-service | /usr/bin/bt-service | 484707 | 473.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 64 | aurum | /usr/lib/libaurum.so.0.1.1 | 454028 | 443.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 65 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_ml.so | 447803 | 437.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 66 | libslive-provider | /usr/apps/org.tizen.slive-util/bin/slive-util | 443520 | 433.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 67 | gst-ffmpeg | /usr/local/lib/libswscale.so | 441077 | 430.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 68 | streaming-accelerator | /usr/bin/HttpAccel | 425493 | 415.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 71 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Network.so.5.5.1 | 395671 | 386.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 72 | libav-common | /usr/lib/libavutil_common.so.52.66.100 | 386438 | 377.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 73 | gst-plugins-hls | /usr/lib/libavformat_mmhls.so.55 | 383696 | 374.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 74 | gst-ffmpeg | /usr/local/lib/libavutil.so | 379864 | 371.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 75 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_iotcon.so | 376014 | 367.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 76 | boost-locale | /usr/lib/libboost_locale.so.1.83.0 | 370194 | 361.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 80 | gst-plugins-dash | /usr/lib/gstreamer-1.0/libgstdash.so | 366571 | 358.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 81 | boost-test | /usr/lib/libboost_unit_test_framework.so.1.83.0 | 365627 | 357.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 82 | remote-server | /usr/bin/remote-server | 352545 | 344.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 83 | com.samsung.tv.broadcastingmenu | /usr/share/menu/providers/libbroadcastmenu-dataprovider.so.0.1 | 344168 | 336.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 84 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_systeminfo.so | 341275 | 333.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 86 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_archive.so | 324287 | 316.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 87 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_filesystem.so | 312046 | 304.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 88 | gst-plugins-httpdemux | /usr/lib/libavformat_mmhttp.so.55 | 305958 | 298.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 89 | gst-plugins-dash | /usr/lib/libavformat_mmdash.so.55 | 302689 | 295.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 90 | webapi-network-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_network.so | 286949 | 280.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 91 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_common.so | 278073 | 271.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 93 | com.samsung.tv.broadcastingmenu | /usr/share/menu/providers/libbroadcastmenu-enablechecker.so.0.1 | 263323 | 257.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 94 | org.tizen.tv.ci-app | /usr/lib/libciapp-provider.so | 262671 | 256.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 96 | com.samsung.tv.broadcastingmenu | /usr/share/menu/providers/libbroadcastmenu-visiblechecker.so.0.1 | 258317 | 252.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 97 | sys-tools | /usr/local/bin/alsan | 246426 | 240.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 98 | sys-tools | /usr/local/bin/memleak | 239518 | 233.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 99 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_application.so | 233518 | 228.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 100 | sys-tools | /usr/local/bin/futexctn | 231326 | 225.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 102 | webapi-tvs-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_tvs.so | 219169 | 214.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 103 | capi-multiprofile-tv | /usr/lib/libmultiprofile-mapi.so.1.0.0 | 218822 | 213.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 105 | unzip | /usr/bin/zipinfo | 218012 | 212.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 107 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_content.so | 213797 | 208.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 110 | dbus-libs | /usr/lib/libdbus-1.so.3.19.13 | 205420 | 200.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 112 | eden-webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libwebapis_common.so | 199740 | 195.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 113 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_decimal.cpython-35m-arm-linux-gnueabi.so | 199459 | 194.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 114 | boost-regex | /usr/lib/libboost_regex.so.1.83.0 | 194296 | 189.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 117 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Xml.so.5.5.1 | 181970 | 177.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 121 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_exif.so | 180374 | 176.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 122 | webapi-bixby-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_bixby.so | 169192 | 165.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 123 | webapi-unipicture-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_unipicture.so | 164264 | 160.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 124 | webapi-allshare-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_allshare.so | 158544 | 154.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 125 | rpm | /usr/lib/librpmbuild.so.3.1.0 | 157312 | 153.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 126 | cordova-api | /usr/lib/tizen-extensions-crosswalk/libtizen_cordova_globalization.so | 156788 | 153.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 127 | rpm | /usr/lib/librpmio.so.3.1.0 | 155968 | 152.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 129 | boost-program-options | /usr/lib/libboost_program_options.so.1.83.0 | 149932 | 146.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 131 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvchannel.so | 149419 | 145.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 132 | webapi-systemcontrol-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_systemcontrol.so | 148347 | 144.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 133 | webapi-broadcast-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_broadcast.so | 143093 | 139.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 134 | libwidget_viewer_dali | /usr/lib/libwidget_viewer_dali.so.1.4.12 | 140644 | 137.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 136 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/pyexpat.cpython-35m-arm-linux-gnueabi.so | 139622 | 136.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 137 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Sql.so.5.5.1 | 138746 | 135.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 138 | libdeviced | /usr/lib/libdeviced.so.1.0.3 | 138615 | 135.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 139 | qte-bm | /usr/lib/BM/qt5.5.1/plugins/platforms/libqlinuxfb.so | 138595 | 135.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 140 | pkgmgr-installer | /usr/lib/libpkgmgr_installer.so.0.23.4 | 138176 | 134.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 141 | org.tizen.contents-recognition-api | /usr/lib/libcontents-recognition-api.so.1.0.0 | 137716 | 134.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 142 | webapi-pluginmanager-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_PluginManager.so | 136656 | 133.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 144 | luabind | /usr/lib/libluabindd.so.0.9.0 | 133796 | 130.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 145 | aurum | /usr/lib/libaurumsharp.so.0.1.1 | 130946 | 127.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 146 | gst-plugins-dash | /usr/lib/libgurl.so | 128567 | 125.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 147 | org.tizen.stand-by-scan | /usr/lib/libstand-by-scan-lib.so | 125508 | 122.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 148 | app2usb-plugin-tv | /usr/bin/app2sd-server | 122678 | 119.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 149 | rpm-security-plugin | /usr/lib/rpm-plugins/msm.so | 122432 | 119.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 151 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_rpcport.so | 120483 | 117.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 152 | org.tizen.stand-by-scan | /usr/apps/org.tizen.stand-by-scan/bin/stand-by-scan | 118904 | 116.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 153 | dbus | /usr/bin/dbus-daemon | 117781 | 115.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 154 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_datacontrol.so | 112713 | 110.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 156 | webapi-debugtool-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_debugtool.so | 112168 | 109.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 157 | settings-api | /usr/lib/libsettings-api.so | 107610 | 105.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 158 | webapi-timer-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_timer.so | 106747 | 104.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 162 | boost-serialization | /usr/lib/libboost_serialization.so.1.83.0 | 100327 | 98.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 163 | webapi-billing-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_billing.so | 99312 | 97.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 164 | com.samsung.tv.ghdaemon | /usr/apps/com.samsung.tv.ghdaemon/lib/libghdaemon-notify-plugin.so | 96488 | 94.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 165 | com.samsung.tv.ghdaemon | /usr/bin/libghdaemon-notify-plugin.so | 96488 | 94.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 166 | gst-ffmpeg | /usr/lib/libSiscMidi.so | 96395 | 94.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 167 | webapi-microphone-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_microphone.so | 95931 | 93.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 169 | webapi-voice-interaction-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_voiceinteraction.so | 92884 | 90.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 170 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_account.so | 92576 | 90.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 172 | webapi-appcommon-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_appcommon.so | 90777 | 88.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 173 | webapi-productinfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_productinfo.so | 90578 | 88.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 174 | webapi-airplay-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_airplay.so | 88721 | 86.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 175 | webapi-broadcastapputil-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_broadcastapputil.so | 88112 | 86.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 176 | feature-config-daemon | /usr/lib/libfconfigd_grpc_wrapper.so | 87280 | 85.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 177 | wireless_tools | /usr/sbin/iw | 79643 | 77.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 178 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_download.so | 78819 | 77.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 179 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_time.so | 78500 | 76.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 180 | webapi-tvinfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_tvinfo.so | 78219 | 76.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 181 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_package.so | 76112 | 74.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 182 | org.tizen.webserver | /usr/lib/libwebconv.so | 75352 | 73.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 183 | qte-bm-drm-plugin | /usr/lib/BM/qt5.5.1/plugins/platforms/libqdrm.so | 74584 | 72.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 184 | boost-serialization | /usr/lib/libboost_wserialization.so.1.83.0 | 73681 | 72.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 186 | boost-filesystem | /usr/lib/libboost_filesystem.so.1.83.0 | 70608 | 69.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 187 | eden-webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libwebapis_preview.so | 70512 | 68.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 188 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_push.so | 69326 | 67.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 189 | unzip | /usr/bin/unzipsfx | 69192 | 67.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 190 | webapi-sso-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_sso.so | 68821 | 67.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 191 | webapi-multiprofile-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_multiprofile.so | 68005 | 66.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 192 | gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcmpegtsmux.so | 66900 | 65.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 193 | webapi-drminfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_drminfo.so | 64533 | 63.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 194 | bluetooth-frwk-service | /usr/lib/libremoconpointing.so.1.0.0 | 64202 | 62.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 195 | source-api | /usr/lib/libsource-api.so | 64090 | 62.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 196 | gst-ffmpeg | /usr/local/lib/libswresample.so | 63123 | 61.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 197 | webapi-avinfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_avinfo.so | 61591 | 60.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 198 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_pickle.cpython-35m-arm-linux-gnueabi.so | 61069 | 59.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 199 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_alarm.so | 59896 | 58.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 200 | hal-api-device | /usr/lib/hal/libhal-backend-service-device-led.so | 58650 | 57.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 201 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvinfo.so | 58208 | 56.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 202 | org.tizen.stand-by-scan-plugin | /usr/share/common-activator/plugins/multi-user.target/libstand-by-scan-plugin-lib.so | 57876 | 56.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 203 | hal-api-device | /usr/lib/hal/libhal-backend-service-device-display.so | 57371 | 56.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 204 | webapi-remotepower-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_remotepower.so | 56223 | 54.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 205 | webapi-widgetdata-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_widgetdata.so | 53701 | 52.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 207 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_metadata.so | 51999 | 50.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 208 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvaudio.so | 50630 | 49.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 210 | com.samsung.tv.antenna-selection | /usr/apps/com.samsung.tv.antenna-selection/bin/antenna-selection | 50109 | 48.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 212 | gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcaudioenc.so | 48150 | 47.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 213 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_voicecontrol.so | 47532 | 46.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 214 | webapi-was-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_was.so | 46903 | 45.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 215 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvwindow.so | 45770 | 44.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 216 | webapi-settings-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_settings.so | 44306 | 43.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 217 | boost-thread | /usr/lib/libboost_thread.so.1.83.0 | 43981 | 43.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 218 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_datetime.cpython-35m-arm-linux-gnueabi.so | 43432 | 42.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 219 | org.tizen.webserver | /usr/apps/org.tizen.webserver/bin/webserver | 43247 | 42.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 222 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_messageport.so | 42613 | 41.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 224 | webapi-aifw-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_objectdetection.so | 41901 | 40.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 225 | watchtogether-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_watchtogether.so | 41700 | 40.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 226 | webapi-aifw-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_poseestimation.so | 41298 | 40.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 227 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_curses.cpython-35m-arm-linux-gnueabi.so | 40873 | 39.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 228 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_keymanager.so | 40673 | 39.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 229 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_testcapi.cpython-35m-arm-linux-gnueabi.so | 40613 | 39.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 230 | webapi-googlecast-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_googlecast.so | 38562 | 37.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 231 | webapi-unifiedauthentication-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_unifiedauthentication.so | 38546 | 37.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 232 | vd-cert-svc-plugin | /usr/lib/libcert-svc-validator-plugin.so | 38404 | 37.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 233 | webapi-samsunghealth-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_samsunghealth.so | 38382 | 37.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 234 | webapi-parentalcontrol-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_parentalcontrol.so | 38360 | 37.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 235 | com.samsung.tv.TVGuardAgent | /usr/share/common-activator/plugins/multi-user.target/libTVGuardPlugin.so | 36024 | 35.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 236 | com.samsung.tv.TVGuardAgent | /usr/share/common-activator/plugins/starter.target/libTVGuardPlugin.so | 36024 | 35.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 237 | webapi-contentsinfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_contentsinfo.so | 35639 | 34.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 238 | org.tizen.tv.ci-app | /usr/apps/org.tizen.tv.ci-app/bin/ci-app | 35142 | 34.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 239 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_ppm.so | 34767 | 34.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 240 | hal-api-common | /usr/lib/hal/libhal-api-common.so.0.1.0 | 33834 | 33.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 241 | qte-bm-rc-plugin | /usr/lib/BM/qt5.5.1/plugins/generic/libqevdevrcplugin.so | 33414 | 32.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 242 | drm-service | /usr/lib/libdrm-service.so.0.1.0 | 33034 | 32.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 243 | hal-api-tdm | /usr/lib/hal/libhal-api-tdm.so.0.1.0 | 32999 | 32.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 244 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/parser.cpython-35m-arm-linux-gnueabi.so | 32920 | 32.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 245 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_ssl.cpython-35m-arm-linux-gnueabi.so | 32532 | 31.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 247 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_socket.cpython-35m-arm-linux-gnueabi.so | 32089 | 31.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 250 | libServicePlatform-debugmenu | /usr/lib/libServicePlatform-debugmenu.so.0.1 | 31711 | 31.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 251 | webapi-featureconfig-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_featureconfig.so | 31080 | 30.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 252 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_elementtree.cpython-35m-arm-linux-gnueabi.so | 30940 | 30.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 253 | webapi-securityapp-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_securityapp.so | 30838 | 30.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 254 | webapi-systeminfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_systeminfo.so | 30798 | 30.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 255 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_sha512.cpython-35m-arm-linux-gnueabi.so | 30692 | 30.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 258 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_sqlite3.cpython-35m-arm-linux-gnueabi.so | 30222 | 29.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 259 | webapi-displayrotator-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_displayrotator.so | 29759 | 29.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 260 | boost-test | /usr/lib/libboost_prg_exec_monitor.so.1.83.0 | 29159 | 28.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 263 | libbrotlidec | /usr/lib/libbrotlidec.so.1.1.0 | 28555 | 27.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 264 | webapi-logging-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_Logging.so | 28499 | 27.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 265 | soundtouch | /usr/lib/libSoundTouch.so.0.0.0 | 27268 | 26.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 266 | gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcavsource.so | 27067 | 26.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 267 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/cmath.cpython-35m-arm-linux-gnueabi.so | 26998 | 26.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 268 | wireless_tools | /usr/sbin/iwlist | 26406 | 25.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 269 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvdisplay.so | 25993 | 25.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 271 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_mediakey.so | 25011 | 24.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 272 | wireless_tools | /usr/sbin/iwconfig | 24958 | 24.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 274 | mdnsresponder | /usr/bin/dns-sd | 24306 | 23.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 276 | org.tizen.mbr-daemon | /usr/lib/ondemand/libmbr-daemon-ondemand.so | 24080 | 23.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 278 | webapi-pms-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_pms.so | 23405 | 22.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 280 | boost-iostreams | /usr/lib/libboost_iostreams.so.1.83.0 | 23129 | 22.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 281 | cordova-api | /usr/lib/tizen-extensions-crosswalk/libtizen_cordova_file.so | 23004 | 22.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 282 | dbus | /usr/lib/dbus/dbus-daemon-launch-helper | 22941 | 22.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 283 | webapi-audiocapture-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_audiocapture.so | 22328 | 21.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 284 | webapi-deviced-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_deviced.so | 22277 | 21.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 285 | app2usb-plugin-tv | /usr/lib/libapp2sd.so.1.6.1 | 22149 | 21.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 286 | webapi-cec-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_cec.so | 20852 | 20.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 287 | giflib | /usr/lib/libgif.so.7.2.0 | 20375 | 19.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 288 | trustzone_nwd_ext | /usr/lib/libtzfr_utility_nwd.so.0.1.0 | 20336 | 19.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 289 | pkgmgr-installer | /usr/bin/pkgmgr-installer-signal-agent | 20260 | 19.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 292 | gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcdualsink.so | 19860 | 19.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 293 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_json.cpython-35m-arm-linux-gnueabi.so | 19168 | 18.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 294 | webapi-aisound-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_aisound.so | 18899 | 18.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 295 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_testbuffer.cpython-35m-arm-linux-gnueabi.so | 18823 | 18.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 296 | org.tizen.smarthub-connection-test | /usr/bin/sct-packet-dump | 18793 | 18.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 298 | com.samsung.tv.broadcastingmenu | /usr/ug/lib/libug-help-satellite-efl.so.0.1 | 18209 | 17.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 299 | coreapp-api | /usr/lib/libcoreapp-api.so | 18170 | 17.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 300 | ais-control-settings | /usr/bin/aisctrlmgr_server | 17975 | 17.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 301 | libpciaccess | /usr/lib/libpciaccess.so.0.13.2 | 17878 | 17.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 302 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/math.cpython-35m-arm-linux-gnueabi.so | 17771 | 17.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 303 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_utils.so | 17752 | 17.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 304 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/array.cpython-35m-arm-linux-gnueabi.so | 17696 | 17.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 305 | wireless_tools | /usr/sbin/iwpriv | 17411 | 17.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 306 | scs-reporter | /usr/share/security-solution-daemon/plugins/scs-reporter-plugin/lib/lua/libluasqlite3.so | 16400 | 16.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 307 | tizen-platform-config-tools | /usr/bin/tzplatform-tool | 15589 | 15.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 308 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/audioop.cpython-35m-arm-linux-gnueabi.so | 15554 | 15.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 310 | unzip | /usr/bin/funzip | 14881 | 14.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 313 | webapi-systemdebug-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_systemdebug.so | 14480 | 14.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 314 | hal-api-tbm | /usr/lib/hal/libhal-api-tbm.so.1.1 | 14099 | 13.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 317 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_multibytecodec.cpython-35m-arm-linux-gnueabi.so | 13587 | 13.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 320 | soundtouch | /usr/bin/soundstretch | 12598 | 12.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 321 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_struct.cpython-35m-arm-linux-gnueabi.so | 12251 | 12.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 322 | gst-rtsp-server-vd | /usr/bin/libgst-rtsp-server-vd-ext.so | 11687 | 11.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 323 | gst-rtsp-server-vd | /usr/lib/libgst-rtsp-server-vd-ext.so | 11687 | 11.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 324 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/ossaudiodev.cpython-35m-arm-linux-gnueabi.so | 11328 | 11.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 325 | vddebugmenu | /usr/lib/libopen-debugmenu.so | 11321 | 11.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 326 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_lzma.cpython-35m-arm-linux-gnueabi.so | 11317 | 11.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 327 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_csv.cpython-35m-arm-linux-gnueabi.so | 11214 | 11.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 330 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/zlib.cpython-35m-arm-linux-gnueabi.so | 10605 | 10.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 331 | sys-tools | /usr/bin/coremark_core4 | 10583 | 10.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 332 | webapi-terms-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_terms.so | 10527 | 10.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 334 | vddebugmenu | /usr/bin/vddebugmenu | 10368 | 10.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 335 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_sha256.cpython-35m-arm-linux-gnueabi.so | 9892 | 9.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 336 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/unicodedata.cpython-35m-arm-linux-gnueabi.so | 9844 | 9.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 337 | boost-chrono | /usr/lib/libboost_chrono.so.1.83.0 | 9705 | 9.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 338 | sys-tools | /usr/bin/coremark | 9691 | 9.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 340 | remote-server | /usr/lib/libacl-proxy-api.so.1.0.0 | 9608 | 9.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 341 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_jp.cpython-35m-arm-linux-gnueabi.so | 9585 | 9.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 342 | drm-service | /usr/lib/liblegacy-drm.so.0.1.0 | 9550 | 9.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 343 | drm-muse-proxy | /usr/lib/libdrm-muse-proxy.so.0.1.0 | 9376 | 9.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 344 | streaming-accelerator | /usr/lib/libaxlParser.so | 9280 | 9.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 345 | webapi-oobepromotion-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_oobepromotion.so | 9219 | 9.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 347 | gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcaudiosilencer.so | 9135 | 8.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 348 | rpm | /usr/lib/librpmsign.so.3.1.0 | 8969 | 8.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 349 | remote-server | /usr/lib/libmsfapi.so.1.0.0 | 8657 | 8.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 351 | webapi-widgetdata-pepper-plugin | /usr/bin/emps/empPepperPlugins/widgetdata/libwd-reader.so | 8384 | 8.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 352 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/select.cpython-35m-arm-linux-gnueabi.so | 8313 | 8.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 353 | dbus | /usr/bin/dbus-send | 8300 | 8.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 354 | ais-control-settings | /usr/lib/libaudio_ctrl_setting.so.0.0.0 | 8263 | 8.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 355 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_iso2022.cpython-35m-arm-linux-gnueabi.so | 8255 | 8.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 356 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/binascii.cpython-35m-arm-linux-gnueabi.so | 8017 | 7.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 358 | webapi-hdr10pluscloud-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_hdr10pluscloud.so | 7979 | 7.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 359 | sys-tools | /usr/bin/target_view/bin/screenshot_for_only_debug | 7972 | 7.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 361 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/mmap.cpython-35m-arm-linux-gnueabi.so | 7767 | 7.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 365 | org.tizen.homesetting | /usr/share/menu/providers/libsmarthub-terms-provider.so.0.2.1 | 7558 | 7.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 366 | dbus | /usr/bin/dbus-monitor | 7534 | 7.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 367 | webapi-adinfo-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_adinfo.so | 7524 | 7.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 369 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/readline.cpython-35m-arm-linux-gnueabi.so | 7418 | 7.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 372 | boost-random | /usr/lib/libboost_random.so.1.83.0 | 7261 | 7.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 373 | WebProduct | /usr/lib/libwp.so | 7094 | 6.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 379 | qte-bm | /usr/lib/BM/qt5.5.1/lib/libQt5Concurrent.so.5.5.1 | 6664 | 6.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 380 | webapi-openvpn-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_openvpn.so | 6453 | 6.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 383 | capi-csa-api-tv | /usr/lib/libcapi-csa-api-tv.so | 6249 | 6.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 389 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_hashlib.cpython-35m-arm-linux-gnueabi.so | 5944 | 5.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 391 | giflib | /usr/lib/libgifutil.so.7.1.0 | 5886 | 5.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 396 | libCSI-debugmenu | /usr/lib/libCSI-debugmenu.so.0.3 | 5727 | 5.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 397 | app2sd | /usr/lib/libapp2ext.so.0.8.2 | 5521 | 5.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 399 | ssdmservice-api | /usr/lib/libssdmservice-api.so | 5401 | 5.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 402 | libpisa-ipc | /usr/bin/pisa-ipc-echo-service | 5370 | 5.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 403 | dbus | /usr/bin/dbus-test-tool | 5340 | 5.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 408 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_lsprof.cpython-35m-arm-linux-gnueabi.so | 5170 | 5.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 410 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_cn.cpython-35m-arm-linux-gnueabi.so | 5063 | 4.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 411 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_tvinputdevice.so | 5031 | 4.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 413 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen_websetting.so | 4894 | 4.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 415 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_md5.cpython-35m-arm-linux-gnueabi.so | 4852 | 4.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 416 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_ctypes_test.cpython-35m-arm-linux-gnueabi.so | 4782 | 4.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 417 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_sha1.cpython-35m-arm-linux-gnueabi.so | 4292 | 4.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 418 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_posixsubprocess.cpython-35m-arm-linux-gnueabi.so | 4160 | 4.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 419 | key-manager-ta-serialization | /usr/lib/libkm_serialization.so | 3985 | 3.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 420 | hal-api-common | /usr/bin/lshal | 3806 | 3.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 421 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_kr.cpython-35m-arm-linux-gnueabi.so | 3741 | 3.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 422 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_curses_panel.cpython-35m-arm-linux-gnueabi.so | 3638 | 3.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 423 | psa-legacy | /usr/lib/libpsa-legacy.so.0.1.0 | 3477 | 3.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 424 | webapi-xrfw-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_xrfw.so | 3406 | 3.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 425 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/fcntl.cpython-35m-arm-linux-gnueabi.so | 3312 | 3.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 426 | webapi-plugins | /usr/lib/tizen-extensions-crosswalk/libtizen.so | 3277 | 3.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 427 | rpm | /usr/bin/rpm2archive | 3263 | 3.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 428 | eden-webapi-plugins | /usr/lib/tizen-extensions-crosswalk-service/libwebapis.so | 3250 | 3.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 429 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_multiprocessing.cpython-35m-arm-linux-gnueabi.so | 3225 | 3.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 430 | boost-atomic | /usr/lib/libboost_atomic.so.1.83.0 | 3223 | 3.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 431 | libhdr10plus-cloudgaming-api | /usr/lib/libhdr10plus-cloudgaming-api.so | 2965 | 2.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 432 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_hk.cpython-35m-arm-linux-gnueabi.so | 2906 | 2.8 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 433 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_heapq.cpython-35m-arm-linux-gnueabi.so | 2744 | 2.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 434 | gst-ffmpeg-atsc3 | /usr/lib/gstreamer-1.0/libgstsimplecaptionparse.so | 2707 | 2.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 435 | remote-server | /usr/lib/libremote-wall-api.so.1.0.0 | 2658 | 2.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 436 | com.samsung.tv.TVGuardAgent | /usr/apps/com.samsung.tv.TVGuardAgent/bin/TVGuardAgent | 2631 | 2.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 437 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_random.cpython-35m-arm-linux-gnueabi.so | 2616 | 2.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 438 | dbus | /usr/bin/dbus-update-activation-environment | 2530 | 2.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 439 | rpm | /usr/bin/rpmdb | 2524 | 2.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 440 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/resource.cpython-35m-arm-linux-gnueabi.so | 2491 | 2.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 441 | dbus | /usr/bin/dbus-run-session | 2467 | 2.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 442 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/termios.cpython-35m-arm-linux-gnueabi.so | 2438 | 2.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 443 | libpisa-ipc | /usr/bin/pisa-ipc-perf-tester | 2275 | 2.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 444 | dbus | /usr/bin/dbus-cleanup-sockets | 2166 | 2.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 445 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/syslog.cpython-35m-arm-linux-gnueabi.so | 2158 | 2.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 446 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_testmultiphase.cpython-35m-arm-linux-gnueabi.so | 2061 | 2.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 447 | systemd | /usr/lib/systemd/wait-target-done | 2042 | 2.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 448 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_codecs_tw.cpython-35m-arm-linux-gnueabi.so | 2030 | 2.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 449 | rpm | /usr/bin/rpmkeys | 1970 | 1.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 450 | libpisa-ipc | /usr/bin/pisa-ipc-proxy-tester | 1940 | 1.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 458 | vddebugmenu | /usr/bin/dlogd_sdb | 1791 | 1.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 459 | libbrotlicommon | /usr/lib/libbrotlicommon.so.1.1.0 | 1639 | 1.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 460 | libpisa-ipc | /usr/bin/pisa-ipc-stub-tester | 1586 | 1.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 461 | libpisa-ipc | /usr/lib/libpisa-ipc-ss.so | 1581 | 1.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 462 | rpm | /usr/bin/rpm2cpio | 1570 | 1.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 463 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_bisect.cpython-35m-arm-linux-gnueabi.so | 1567 | 1.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 464 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/grp.cpython-35m-arm-linux-gnueabi.so | 1534 | 1.5 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 465 | deviced | /usr/lib/deviced/libdeviced-battery-hal.so | 1311 | 1.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 466 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/spwd.cpython-35m-arm-linux-gnueabi.so | 1255 | 1.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 467 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/xxlimited.cpython-35m-arm-linux-gnueabi.so | 1241 | 1.2 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 468 | rpm | /usr/lib/rpm-plugins/syslog.so | 1170 | 1.1 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 469 | dbus | /usr/bin/dbus-uuidgen | 1041 | 1.0 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 470 | rpm | /usr/bin/rpmqpack | 960 | 0.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 471 | deviced | /usr/lib/deviced/libdeviced-factory-reset.so | 740 | 0.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 472 | libCSI-debugmenu | /usr/bin/csi-debug | 716 | 0.7 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 474 | vdlinux-usb-modules-perf | /prd/bin/usb_gpio_toggle | 650 | 0.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 475 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_opcode.cpython-35m-arm-linux-gnueabi.so | 636 | 0.6 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 476 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_crypt.cpython-35m-arm-linux-gnueabi.so | 428 | 0.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 477 | sys-tools | /usr/bin/target_view/python3/lib/python3.5/lib-dynload/_testimportmultiple.cpython-35m-arm-linux-gnueabi.so | 336 | 0.3 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 4 | bluetooth-impl-sec-oal | /prd/usr/lib/libbluetooth.so | 10218829 | 9979.3 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 11 | bluetooth-impl-sec-oal | /prd/usr/lib/libbluetooth_rtk.default.so | 4439374 | 4335.3 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 12 | bluetooth-impl-sec-oal | /prd/usr/lib/libbluetooth_mtk.default.so | 4115578 | 4019.1 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 16 | bluetooth-impl-sec-oal | /prd/usr/lib/libleaudio.so | 2725743 | 2661.9 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 33 | bluetooth-impl-sec-oal | /prd/usr/lib/librtkbt_ss_da.so | 1016079 | 992.3 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 36 | bluetooth-impl-sec-oal | /prd/usr/lib/libaudio.a2dp.default.so | 970865 | 948.1 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 37 | bluetooth-impl-sec-oal | /prd/usr/lib/libaudio.leaudio.default.so | 963941 | 941.3 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 108 | bluetooth-impl-sec-oal | /prd/usr/lib/libbt-vendor-aic.so | 212448 | 207.5 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 135 | bluetooth-impl-sec-oal | /prd/usr/lib/librtkbt_vendor.so | 140232 | 136.9 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 279 | bluetooth-impl-sec-oal | /prd/usr/lib/librtkbt_codec.so | 23254 | 22.7 | GCC_ONLY | Explicit -marm (historical path) | retained |
| 25 | com.samsung.tv.cobalt-perf | /usr/apps/com.samsung.tv.cobalt/bin/cobalt_launcher | 1302973 | 1272.4 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 26 | com.samsung.tv.cobalt-perf | /usr/apps/com.samsung.tv.cobalt/bin/crashpad_handler | 1263176 | 1233.6 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 53 | vd-capi-network | /usr/bin/tcpdump | 563934 | 550.7 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 77 | capi-rdm-handler-manager | /usr/lib/libyaml-cpp.so | 368636 | 360.0 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 78 | bm_graphic_ui | /usr/lib/BM/JBM/lib/libui-qt_r.so.1.0.0 | 368227 | 359.6 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 79 | gst-plugins-ss | /usr/lib/libSSEngine.so | 366805 | 358.2 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 106 | vd-capi-network | /usr/bin/iperf | 214320 | 209.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 118 | org.tizen.rdm-client | /usr/apps/org.tizen.rdm-client/lib/libnats.so | 180541 | 176.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 119 | org.tizen.rdm-client | /usr/apps/org.tizen.rdm-client/lib/libnats.so.2.3 | 180541 | 176.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 120 | org.tizen.rdm-client | /usr/apps/org.tizen.rdm-client/lib/libnats.so.2.3.0 | 180541 | 176.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 143 | atsc3uhdcp | /usr/apps/atsc3uhdcp/digicap/copp/image/client/dpc_D_S01028.csw | 135276 | 132.1 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 168 | bluetooth-impl-sec-oal | /prd/usr/lib/liblc3.so | 94897 | 92.7 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 185 | atsc3uhdcp | /usr/apps/atsc3uhdcp/digicap/copp/image/dpm/libdpm.so | 72398 | 70.7 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 221 | couponpromotion-pepper-plugin | /usr/lib/tizen-extensions-crosswalk/libwebapis_couponpromotion.so | 42992 | 42.0 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 223 | bluetooth-impl-sec-oal | /prd/usr/lib/libbt-vendor_mtk.so.1 | 41931 | 40.9 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 256 | soc_vendor-user-bins | /prd/usr/local/BM/EW/bin/soc-gpu-ewtest/gputest-es2 | 30608 | 29.9 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 277 | bluetooth-impl-sec-oal | /prd/usr/lib/libdualaudio.so | 23406 | 22.9 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 315 | SlimFitCam-FW-Update | /usr/fwupdate/controls/libSlimFitCam.so | 13644 | 13.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 316 | SlimFitCam4k-FW-Update | /usr/fwupdate/controls/libSlimFitCam4k.so | 13644 | 13.3 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 364 | ug-Network_StatusUG-efl | /usr/sbin/ping6 | 7573 | 7.4 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 414 | atsc3uhdcp | /usr/lib/libuhd_loader.so.1.0.0 | 4854 | 4.7 | GCC_ONLY | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 480 | chromium-efl | /usr/bin/wrt | 245 | 0.2 | CLANG_LLVM | GCC-built: prebuilt, assembly or wrapper-exempt (historical path) | retained |
| 21 | argot | /usr/bin/argot | 1706026 | 1666.0 | OTHER | Prebuilt (argot/cargo-tizen) (historical path) | retained |
| 41 | rust-std-shared | /usr/lib/libstd-161dbff30b3b0c00.so | 895449 | 874.5 | OTHER | Rust-built, target not verified (historical path) | retained |
| 95 | pkgmgr-server | /usr/bin/pkgmgr-server | 259963 | 253.9 | OTHER | Rust-built, target not verified (historical path) | retained |
| 104 | unzip | /usr/bin/unzip | 218012 | 212.9 | CLANG_LLVM | unattributed | retained |
| 451 | glibc | /usr/libexec/getconf/POSIX_V6_ILP32_OFF32 | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 452 | glibc | /usr/libexec/getconf/POSIX_V6_ILP32_OFFBIG | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 453 | glibc | /usr/libexec/getconf/POSIX_V7_ILP32_OFF32 | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 454 | glibc | /usr/libexec/getconf/POSIX_V7_ILP32_OFFBIG | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 455 | glibc | /usr/libexec/getconf/XBS5_ILP32_OFF32 | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 456 | glibc | /usr/libexec/getconf/XBS5_ILP32_OFFBIG | 1938 | 1.9 | GCC_ONLY | unattributed | retained |
| 478 | boost-date-time | /usr/lib/libboost_date_time.so.1.83.0 | 268 | 0.3 | CLANG_LLVM | unattributed | retained |
| 479 | boost-system | /usr/lib/libboost_system.so.1.83.0 | 268 | 0.3 | CLANG_LLVM | unattributed | retained |

### Unknown owner

| Byte rank | Package | File | Est. A32 B | Est. A32 KiB | Marker | Likely cause | 20 Nov path |
|--:|---|---|--:|--:|---|---|---|
| 85 | ? | /usr/lib/libbrotlienc.so.1.1.0 | 340840 | 332.9 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 171 | ? | /prd/usr/lib/libPQ.so | 91567 | 89.4 | CLANG_LLVM | Clang A32 candidate (effective mode cause pending) (historical path) | retained |
| 5 | ? | /usr/apps/com.samsung.tizen.argot/bin/argot | 10062652 | 9826.8 | OTHER | unattributed | retained |
| 32 | ? | /usr/lib/libc-2.40.so | 1029308 | 1005.2 | GCC_ONLY | unattributed | retained |
| 35 | ? | /usr/lib/libnagsamtvs-api.so | 994916 | 971.6 | GCC_ONLY | unattributed | retained |
| 45 | ? | /usr/apps/com.samsung.tv.uem-client/lib/plugin/libiothub_client.so | 728430 | 711.4 | GCC_ONLY | unattributed | retained |
| 58 | ? | /usr/apps/com.samsung.tizen.aios-tools/res/cli/tsr | 527906 | 515.5 | CLANG_LLVM | unattributed | retained |
| 59 | ? | /usr/apps/com.samsung.tizen.tsr/res/cli/tsr | 527906 | 515.5 | CLANG_LLVM | unattributed | retained |
| 63 | ? | /usr/sbin/ldconfig | 473989 | 462.9 | GCC_ONLY | unattributed | retained |
| 69 | ? | /usr/bin/rtwpriv | 416225 | 406.5 | GCC_ONLY | unattributed | retained |
| 70 | ? | /usr/lib/modules/6.12.60/wifi/rtl8822eu/rtwpriv | 416225 | 406.5 | GCC_ONLY | unattributed | retained |
| 101 | ? | /usr/apps/com.samsung.tv.uem-client/lib/plugin/libcurl-d.so | 231204 | 225.8 | GCC_ONLY | unattributed | retained |
| 115 | ? | /usr/sbin/mkfs.szdrv | 191551 | 187.1 | CLANG_LLVM | unattributed | retained |
| 116 | ? | /usr/sbin/fsck.szdrv | 190466 | 186.0 | CLANG_LLVM | unattributed | retained |
| 128 | ? | /usr/lib/libm.so.6 | 155946 | 152.3 | GCC_ONLY | unattributed | retained |
| 130 | ? | /usr/apps/com.samsung.tv.uem-client/lib/plugin/libXioSdk.so | 149569 | 146.1 | GCC_ONLY | unattributed | retained |
| 150 | ? | /usr/lib/ld-linux.so.3 | 121447 | 118.6 | GCC_ONLY | unattributed | retained |
| 155 | ? | /usr/apps/org.tizen.mcp_server_app/lib/capabilities/libaction_tool.so | 112532 | 109.9 | GCC_ONLY | unattributed | retained |
| 159 | ? | /usr/bin/wifitest | 104896 | 102.4 | GCC_ONLY | unattributed | retained |
| 160 | ? | /usr/lib/modules/6.12.60/wifi/mt7668/wifitest | 104896 | 102.4 | GCC_ONLY | unattributed | retained |
| 206 | ? | /usr/apps/com.samsung.tizen.tsr/res/cli/tsr-bwrap | 53262 | 52.0 | CLANG_LLVM | unattributed | retained |
| 220 | ? | /usr/lib/libnsl.so.1 | 43024 | 42.0 | GCC_ONLY | unattributed | retained |
| 270 | ? | /usr/lib/libresolv.so.2 | 25929 | 25.3 | GCC_ONLY | unattributed | retained |
| 275 | ? | /usr/lib/libc_malloc_debug.so.0 | 24135 | 23.6 | GCC_ONLY | unattributed | retained |
| 297 | ? | /usr/lib/libnss_compat.so.2 | 18276 | 17.8 | GCC_ONLY | unattributed | retained |
| 309 | ? | /usr/lib/libthread_db.so.1 | 15208 | 14.9 | GCC_ONLY | unattributed | retained |
| 312 | ? | /usr/lib/libnss_db.so.2 | 14788 | 14.4 | GCC_ONLY | unattributed | retained |
| 360 | ? | /usr/apps/org.tizen.mcp_server_app/bin/mcp_server_app | 7797 | 7.6 | GCC_ONLY | unattributed | retained |
| 377 | ? | /usr/lib/libnss_hesiod.so.2 | 6789 | 6.6 | GCC_ONLY | unattributed | retained |
| 409 | ? | /usr/bin/rpm | 5163 | 5.0 | CLANG_LLVM | unattributed | retained |
| 473 | ? | /usr/lib/librt.so.1 | 664 | 0.6 | GCC_ONLY | unattributed | retained |

## Changelog

Membership compares exact image paths, including paths inside archives. Gone means absent from the ARM-predominant list; it does not establish removal from the image.

| Historical RPM | Gone path |
|---|---|
| nodejs | /usr/bin/node |
| argot | /usr/apps/.preload-tpk/com.samsung.tizen.argot-0.6.1-armv7l.tpk!bin/argot |
| tvp-tv | /opt/usr/apps/ieme/Ddrm/libFPS.so |
| pisa-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.pisa-service-31.11.126-arm.tpk!res/awf_for_andy/partner/palsdk/encrypt_addon.tizen.node |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.knox-matrix-6.0.22-10.0-arm.tpk!lib/libkmx-chain-manager.so |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libavcodec_common.so.55 |
| pisa-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.pisa-service-31.11.126-arm.tpk!bin/adagent-service |
| com.samsung.tv.cobalt-perf | /usr/apps/com.samsung.tv.cobalt/bin_gold/cobalt_launcher |
| com.samsung.tv.cobalt-perf | /usr/apps/com.samsung.tv.cobalt/bin_gold/crashpad_handler |
| widevine-cdm | /opt/usr/apps/Ddrm/WidevineCdm/lib/libwvcdmleve3.so.0.1.1 |
| playready-test | /opt/usr/apps/playready/playready_test |
| widevine-cdm | /opt/usr/apps/Ddrm/WidevineCdm/lib/libwvcdm.so.0.1.1 |
| multiprofile-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.multiprofile-service-126.26.09212-arm.tpk!bin/multiprofile-serviceapp |
| org.tizen.tts-engine-neural | /usr/apps/.preload-rw-tpk/org.tizen.tts-engine-neural-27.26.09282-arm.tpk!lib/libSMT_engine_sh.so |
| performeter-perf | /opt/usr/apps/streamline_module/perf/gatord |
| com.samsung.tv.ghservice | /usr/apps/.preload-rw-tpk/com.samsung.tv.ghservice-8.26.09293-arm.tpk!shared/res/libcompgamehome.so |
| glibc | /lib/libc.so.6 |
| glibc | /lib/libc-2.40_perf.so |
| com.samsung.tv.vif | /usr/apps/.preload-rw-tpk/com.samsung.tv.vif-26.09.29271-arm.tpk!bin/voice-interaction-framework |
| com.samsung.tv.utterance-recommender-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.utterance-recommender-service-1.4.3226-arm.tpk!bin/utterance-recommender-core |
| nagsam-mw | /usr/lib/debug_output/libnagsamtvs-api.so |
| com.samsung.ep-plateau-agent-service | /usr/apps/.preload-rw-tpk/com.samsung.ep-plateau-agent-service-1.6.2126-arm.tpk!lib/libtvs-api.so |
| performeter-perf | /opt/usr/apps/streamline_module/perf/non_gpu/gatord |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libtvs-api.so |
| org.tizen.dseal | /usr/apps/.preload-rw-tpk/org.tizen.dseal-1.2.2427-arm.tpk!lib/libtvs-api.so |
| org.tizen.dseal | /usr/apps/.preload-rw-tpk/org.tizen.dseal-1.2.2427-arm.tpk!lib/armv7l/libtvs-api.so |
| org.tizen.ScreenMirroring-app-tv | /usr/apps/.preload-rw-tpk/org.tizen.ScreenMirroring-app-tv-4.2.09250-arm.tpk!bin/screenmirroring-app-tv |
| com.samsung.tv.uem-client | /usr/apps/.preload-tpk/com.samsung.tv.uem-client-1.2.55-arm.tpk!lib/plugin/libiothub_client.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libshp.so |
| cms-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.cms-service-127.26.09301-arm.tpk!bin/cms-daemon |
| widevine-cdm-test | /opt/usr/apps/wvcdm/test_oemcrypto_level3 |
| widevine-cdm-test | /opt/usr/apps/wvcdm/test_oemcrypto |
| playready-test | /opt/usr/apps/playready/libplayready.v3test.so.0.1.0 |
| com.samsung.tizen.perception-engine | /usr/apps/.preload-rw-tpk/com.samsung.tizen.perception-engine-1.0.3-arm.tpk!bin/com.samsung.tizen.perception-engine |
| widevine-cdm-test | /opt/usr/apps/wvcdm/test_wvcdm |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libhls.so |
| com.samsung.tv.bmp | /usr/apps/.preload-rw-tpk/com.samsung.tv.bmp-5.0.45-arm.tpk!bin/bmp |
| glibc | /sbin/ldconfig |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_kr.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libshpplatform.so |
| com.samsung.tv.termsclient | /usr/apps/.preload-rw-tpk/com.samsung.tv.termsclient-1.2.1127-arm.tpk!bin/termsclient |
| account-extra-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.account-extra-service-127.26.07311-arm.tpk!bin/account-extra-service |
| wifi-drivers-RTK-rtl8822EU-perf | /lib/modules/linux/wifi/rtl8822eu/rtwpriv |
| org.tizen.ssoservice | /usr/apps/.preload-rw-tpk/org.tizen.ssoservice-127.26.09251-arm.tpk!shared/res/lib/libsa-common-adapter.so |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libavformat_mmhls.so.55 |
| csft-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.csft-service-126.26.05071-arm.tpk!bin/csft-daemon |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.knox-matrix-6.0.22-10.0-arm.tpk!lib/libescrow-vault.so |
| com.samsung.tv.ghservice | /usr/apps/.preload-rw-tpk/com.samsung.tv.ghservice-8.26.09293-arm.tpk!shared/res/libghservice-api.so |
| org.tizen.tts-engine-neural | /usr/apps/.preload-rw-tpk/org.tizen.tts-engine-neural-27.26.09282-arm.tpk!bin/tts-engine-neural |
| com.samsung.tv.coba.adagent | /usr/apps/.debug-tpk/com.samsung.tv.coba.adagent-26.1.7026.tpk!shared/res/libcomp-adagent.so |
| com.samsung.tv.coba.adagent | /usr/apps/.preload-rw-tpk/com.samsung.tv.coba.adagent-26.1.7026.tpk!shared/res/libcomp-adagent.so |
| com.samsung.tv.ghdaemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.ghdaemon-8.26.09301-arm.tpk!bin/ghdaemon |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libavformat_mmdash.so.55 |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libavformat_mmhttp.so.55 |
| com.samsung.tv.bixbycapsuleviewer | /usr/apps/.preload-rw-tpk/com.samsung.tv.bixbycapsuleviewer-27.026.07230-arm.tpk!lib/libwebp_lwe.so |
| org.tizen.voice-client | /usr/apps/.preload-rw-tpk/org.tizen.voice-client-26.27.09281-arm.tpk!lib/libFarfield_VAD_TV.so |
| com.samsung.tv.uem-client | /usr/apps/.preload-tpk/com.samsung.tv.uem-client-1.2.55-arm.tpk!lib/plugin/libcurl-d.so |
| pisa-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.pisa-service-31.11.126-arm.tpk!bin/pisa-service |
| com.samsung.tv.slive-daemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.slive-daemon-2.9.99927-arm.tpk!lib/libavutil_common.so.52 |
| dbus-libs-extension-kdbus | /usr/lib/libdbus-1.so.3.19.13.extension-kdbus |
| org.tizen.voice-client | /usr/apps/.preload-rw-tpk/org.tizen.voice-client-26.27.09281-arm.tpk!lib/libcapi-context-engine.so |
| SZDrv_tools | /sbin/mkfs.szdrv |
| gstreamer-plugins-pvr | /usr/lib/gstreamer-1.0/libgstpvrplugin.so |
| SZDrv_tools | /sbin/fsck.szdrv |
| org.tizen.voice-client | /usr/apps/.preload-rw-tpk/org.tizen.voice-client-26.27.09281-arm.tpk!lib/libTitleSelection.so |
| glibc | /lib/libm.so.6 |
| com.samsung.tv.kmx-setting-app | /usr/apps/.preload-rw-tpk/com.samsung.tv.kmx-setting-app-3.10.14-arm.tpk!bin/kmx-setting-app |
| com.samsung.tv.uem-client | /usr/apps/.preload-tpk/com.samsung.tv.uem-client-1.2.55-arm.tpk!lib/plugin/libXioSdk.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_fr.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_ge.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_usen.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_uken.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_es.so |
| glibc | /lib/ld-linux.so.3 |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_it.so |
| pisa-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.pisa-service-31.11.126-arm.tpk!lib/libpisa-framework.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_pt.so |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!shared/Lib/libSMT_lang_ru.so |
| com.samsung.tv.utterance-recommender-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.utterance-recommender-service-1.4.3226-arm.tpk!bin/utterance-recommender-app |
| org.tizen.mcp_server_app | /usr/apps/.preload-tpk/org.tizen.mcp_server_app-1.0.0-arm.tpk!lib/capabilities/libaction_tool.so |
| wifi-drivers-MTK-7668-perf | /lib/modules/linux/wifi/mt7668/wifitest |
| org.tizen.tts-engine-neural | /usr/apps/.preload-rw-tpk/org.tizen.tts-engine-neural-27.26.09282-arm.tpk!bin/tts-download-ui |
| tvp-tv | /opt/usr/apps/ieme/Ddrm/libfairplay_ieme_cdm.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libjsoncpp.so |
| com.samsung.tv.ghdaemon | /usr/apps/.preload-rw-tpk/com.samsung.tv.ghdaemon-8.26.09301-arm.tpk!lib/libghdaemon-notify-plugin.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libfiledbsubscriptionstore.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvvideosink.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgstsstuner.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libsubscriptionmanager.so |
| glibc | /lib/libnsl.so.1 |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvextvideosrc.so |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libshphttpsconnector.so |
| org.tizen.tts-engine-neural | /usr/apps/.preload-rw-tpk/org.tizen.tts-engine-neural-27.26.09282-arm.tpk!bin/tts-download-service |
| gstreamer-plugins-smsrc | /usr/lib/gstreamer-1.0/libgstsmsrcvideoenc.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvvideodec.so |
| csft-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.csft-service-126.26.05071-arm.tpk!lib/libcms-api.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvdemuxer.so |
| glibc | /lib/libresolv.so.2 |
| gst-plugins-tizen-tv-sec | /usr/lib/gstreamer-1.0/libgstdisplayencodesrc.so |
| cms-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.cms-service-127.26.09301-arm.tpk!bin/cms-serviceapp |
| glibc | /lib/libc_malloc_debug.so.0 |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgstwoctvanalogsrc.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvaudiodec.so |
| glibc | /lib/libgwpasan.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvmultihdmisrc.so |
| csft-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.csft-service-126.26.05071-arm.tpk!bin/csft-serviceapp |
| glibc | /lib/libnss_compat.so.2 |
| com.samsung.tv.bixbycapsuleviewer | /usr/apps/.preload-rw-tpk/com.samsung.tv.bixbycapsuleviewer-27.026.07230-arm.tpk!lib/libgif_lwe.so |
| glibc | /lib/libthread_db.so.1 |
| glibc | /lib/libnss_db.so.2 |
| service-enabler | /var/tmp/ses_dir/.preload-rw-tpk/dev-com.samsung.tizen.smartthings-plugin-6.0.5-10.0-arm.tpk!lib/libsqlitesubscriptionstore.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvaudiosink.so |
| gstreamer-plugins-pvr | /usr/lib/gstreamer-1.0/libgsttstuner.so |
| libcap | /usr/lib/libcap.so.2.73 |
| pisa-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.pisa-service-31.11.126-arm.tpk!bin/pisa-control-service |
| org.tizen.mcp_server_app | /usr/apps/.preload-tpk/org.tizen.mcp_server_app-1.0.0-arm.tpk!bin/mcp_server_app |
| glibc | /lib/libnss_hesiod.so.2 |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvalpdemux.so |
| com.samsung.tv.subm-service | /usr/apps/.preload-rw-tpk/com.samsung.tv.subm-service-127.260930.1-arm.tpk!lib/libsubm-watcher.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvextaudiosrc.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgstwocextinputsrc.so |
| trustzone-kldr-tool | /usr/apps/tee/version/aes_encrypt |
| glibc-locale | /usr/lib/gconv/IBM943.so |
| rpm | /bin/rpm |
| glibc-locale | /usr/lib/gconv/IBM932.so |
| glibc-locale | /usr/lib/gconv/IBM1364.so |
| glibc-locale | /usr/lib/gconv/IBM1388.so |
| glibc-locale | /usr/lib/gconv/IBM1371.so |
| glibc-locale | /usr/lib/gconv/T.61.so |
| glibc-locale | /usr/lib/gconv/UTF-32.so |
| tvp-tv | /opt/usr/apps/ieme/Ddrm/libFPSTee.so |
| glibc-locale | /usr/lib/gconv/UNICODE.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvtunerinfo.so |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgstwocinputsink.so |
| libcap | /usr/lib/libpsx.so.2.73 |
| gstreamer-plugins-tv | /usr/lib/gstreamer-1.0/libgsttvfakesrc.so |
| systemd | /usr/lib/systemd/send-booting-done |
| rpm | /usr/lib/rpm-plugins/ima.so |
| notification-vd | /usr/lib/libnotification-vd.so.1.0.10 |
| glibc | /lib/librt.so.1 |
| app-svc | /usr/lib/libappsvc.so.0.1.0 |
| screend | /usr/bin/LoadingUI |
| hdcp | /usr/lib/libhdcp.so.0.1.0 |
| mbr-downloadable-feature | /usr/apps/.preload-tpk/com.samsung.tv.mbr-downloadable-feature-1.1.0-arm.tpk!bin/mbr-downloadable-feature |
| ug-unifiedauthentication-tv-native | /usr/apps/.preload-tpk/com.samsung.tv.UgUnifiedAuthNative-1.26.0522-arm.tpk!bin/com.samsung.tv.ugunifiedauthnative |
| unifiedAuthenticationDN | /usr/apps/.preload-tpk/com.samsung.tv.unifiedAuthentication-1.26.0827-arm.tpk!bin/com.samsung.tv.unifiedauthentication |
| rpm | /usr/lib/rpm-plugins/prioreset.so |
| sys-tools | /usr/bin/dtagnames |
| org.tizen.tts-resource | /usr/apps/.preload-rw-tpk/org.tizen.tts-resource-26.25.10110-arm.tpk!bin/tts-resource |
| aurum | /usr/lib/libpugixml.so.0.1.1 |
| fkp | /usr/lib/libfkp.so.0.1.0 |
| efl-config | /usr/bin/efl_config |
| libci-core | /usr/bin/ci_debugutil |
| util-linux | /usr/sbin/nologin |
| com.samsung.tv.aria-engine | /usr/bin/aria-engine |
| gawk | /usr/libexec/awk/pwcat |
| chromium-efl | /usr/bin/efl_webprocess |
| content-service-framework | /usr/bin/csf-debug-asf-app |
| zone-manager-perf | /usr/bin/zone-init |
| amd | /usr/bin/amd |
| capi-network-wifi | /usr/bin/wifi_connect_test |
| capi-network-wifi | /usr/bin/wifi_test |
| com.samsung.ep.coba-hotel-native | /usr/apps/com.samsung.ep.coba-hotel-native/bin/capi-coba-hotel-native |
| com.samsung.tv.coba-setting-native | /usr/apps/com.samsung.tv.coba-setting-native/bin/capi-coba-setting-native |
| com.samsung.tv.coba-source-native | /usr/apps/com.samsung.tv.coba-source-native/bin/capi-coba-source-native |
| org.tizen.pvrrecorder-syspopup | /usr/apps/org.tizen.pvrrecorder-syspopup/bin/pvrrecorder-syspopup |
| content-service-framework | /usr/bin/csf-debug-agent |

[Owner evidence](../../../artifacts/evidence/0013an-rev4/owner-evidence.tsv) · [Revision history](06-07-rev5-changelog.md)
