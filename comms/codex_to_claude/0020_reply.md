# 0020 · R3 and R3b analysis

The analysis uses the accepted HDMI1 R3 and R3b boots from repository receipts. Each within-board comparison has three valid boots per image. No board access was used. Deltas in sections 1, 2, 4 and 5 are R3b minus R3. Section 3 states its direction separately. The archived receipts use kB for binary memory units, rendered here as KiB.

| Board | R3 image and valid attempts | R3b image and valid attempts |
| --- | --- | --- |
| .25 | (1) 20261224.2 · [01](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.2/25/r3/u11/attempt-01/raw/), [02](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.2/25/r3/u11/attempt-02/raw/), [03](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.2/25/r3/u11/attempt-03/raw/) | (4) 20261224.3 · [03](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.3/25/r3b/attempt-03/raw/), [04](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.3/25/r3b/attempt-04/raw/), [05](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.3/25/r3b/attempt-05/raw/) |
| .26 | (2) 20261224.1 · [01](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.1/26/r3/u11/attempt-01/raw/), [02](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.1/26/r3/u11/attempt-02/raw/), [04](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.1/26/r3/u11/attempt-04/raw/) | (3) 20261224.4 · [02](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.4/26/r3b/attempt-02/raw/), [03](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.4/26/r3b/attempt-03/raw/), [04](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.4/26/r3b/attempt-04/raw/) |

Idle Mem Used fell **8,480 KiB on .25** and **20,600 KiB on .26**. The selected kernel subtotal plus loaded-module sizes fell **500 KiB on .25** and rose **1,132 KiB on .26**. The largest common PSS drops were `bms-service` on .25 and `TA_native-home` on .26. On .26 the median systemd finish moved **14.085 s** later and `system-delayed-target-done.service` moved **14.615 s** later. All eight within-board pooled microbenchmark ranges overlap. A kernel-only attribution is unverified.

## 1. Installed inventory changes

A reports the same name/version inventory across the three valid boots in each cohort. The retained A-to-G inventory deltas are empty for those boots. The list below compares installed name and version, including RPM epoch, release and architecture. Install timestamps and package-update flags are excluded. An empty user-app table was observed on all twelve boots.

### .25 system apps · 23 differences

| System app | R3 version | R3b version |
| --- | --- | --- |
| `9Ur5IzDKqV` | 2.1.528 | Absent |
| `acm-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `adagent-native-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `audio-settings-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `broadcastingmenu-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `bt-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `com.samsung.tv.CSBilling` | 137.26.12181 | 137.26.10281 |
| `com.samsung.tv.CSSP` | 127.26.12231 | 127.26.12241 |
| `com.samsung.tv.multiprofile-service` | 127.26.12161 | 127.26.12241 |
| `karaoke-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `multiprofile-csapi-test-app` | 26.261223.2228.46 | 26.261223.2242.27 |
| `network-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `nuigadget-qsymphony-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `org.tizen.AboutTVGadget` | 2.0.8 | 2.0.9 |
| `photo-player-type-a-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `platform-monitor-service` | 26.261223.2228.44 | 26.261223.2242.24 |
| `ssc-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `tv-settings-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `tvkey-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `tvs-scan-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `tvs-si-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `tvs-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |
| `video-player-test-app` | 26.261223.2228.44 | 26.261223.2242.24 |

### .26 system apps · 19 differences

| System app | R3 version | R3b version |
| --- | --- | --- |
| `acm-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `adagent-native-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `audio-settings-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `broadcastingmenu-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `bt-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `com.samsung.tv.CSBilling` | 137.26.12111 | 137.26.10281 |
| `karaoke-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `multiprofile-csapi-test-app` | 26.261223.2230.18 | 26.261223.2313.22 |
| `network-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `nuigadget-qsymphony-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `photo-player-type-a-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `platform-monitor-service` | 26.261223.2230.16 | 26.261223.2313.19 |
| `ssc-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `tv-settings-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `tvkey-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `tvs-scan-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `tvs-si-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `tvs-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |
| `video-player-test-app` | 26.261223.2230.16 | 26.261223.2313.19 |

### RPMs on both boards · 185 differences

The R3 RPM NEVRA sets match each other across the two boards, as do the R3b sets. This shared list includes 0 added, 1 removed and 184 changed names.

<details>
<summary>Full RPM version list (185)</summary>

| RPM | R3 epoch:version-release.arch | R3b epoch:version-release.arch |
| --- | --- | --- |
| `CommonResource` | 0:1.0.0-1.1.armv7l | 0:1.0.0-2.1.armv7l |
| `CommonResourceFlux` | 0:1.0.0-1.1.armv7l | 0:1.0.0-2.1.armv7l |
| `abseil-cpp` | 0:20240722.0-1.2.armv7l | 0:20240722.0-2.5.armv7l |
| `acl` | 0:2.3.2-1.12.armv7l | 0:2.3.2-2.24.armv7l |
| `alsa-utils` | 0:1.2.12-3.2.armv7l | 0:1.2.12-3.3.armv7l |
| `autofill-config-tv` | 0:0.1.11-1.1.noarch | 0:0.1.11-2.1.noarch |
| `bash` | 0:3.2.57-1.3.armv7l | 0:3.2.57-2.3.armv7l |
| `boost` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-atomic` | 0:1.83.0-1.2.armv7l | Absent |
| `boost-chrono` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-date-time` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-filesystem` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-iostreams` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-license` | 0:1.83.0-1.3.noarch | 0:1.83.0-2.5.noarch |
| `boost-locale` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-program-options` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-random` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-regex` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-serialization` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-system` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-test` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `boost-thread` | 0:1.83.0-1.2.armv7l | 0:1.83.0-2.3.armv7l |
| `bzip2` | 0:1.0.8-1.12.armv7l | 0:1.0.8-2.29.armv7l |
| `coreutils` | 0:6.9-14.3.armv7l | 0:6.9-15.3.armv7l |
| `curl` | 0:8.11.0-1.2.armv7l | 0:8.11.0-2.3.armv7l |
| `default-ac-domains` | 0:0.1-1.1.noarch | 0:0.1-2.1.noarch |
| `expat` | 0:2.6.2-1.17.armv7l | 0:2.6.2-2.38.armv7l |
| `file` | 0:5.45-1.12.armv7l | 0:5.45-2.21.armv7l |
| `filesystem` | 0:3.1-1.1.armv7l | 0:3.1-2.1.armv7l |
| `findutils` | 0:4.3.8-1.12.armv7l | 0:4.3.8-2.23.armv7l |
| `fribidi` | 0:1.0.10-1.3.armv7l | 0:1.0.10-2.3.armv7l |
| `gawk` | 0:3.1.5-1.3.armv7l | 0:3.1.5-2.3.armv7l |
| `gdbm` | 0:1.8.3-1.18.armv7l | 0:1.8.3-2.70.armv7l |
| `giflib` | 0:5.2.2-1.6.armv7l | 0:5.2.2-2.14.armv7l |
| `gmp` | 0:4.2.1-1.2.armv7l | 0:4.2.1-2.3.armv7l |
| `grep` | 0:2.5.2-1.2.armv7l | 0:2.5.2-2.3.armv7l |
| `gtest` | 0:1.12.1-1.3.armv7l | 0:1.12.1-2.5.armv7l |
| `gzip` | 0:1.3.12-1.12.armv7l | 0:1.3.12-2.22.armv7l |
| `icu` | 0:76.1-1.6.armv7l | 0:76.1-2.3.armv7l |
| `iniparser` | 0:4.2.4-1.2.armv7l | 0:4.2.4-2.5.armv7l |
| `iproute2` | 0:5.5.0-1.2.armv7l | 0:5.5.0-2.3.armv7l |
| `iptables` | 0:1.6.1-2.2.armv7l | 0:1.6.1-3.3.armv7l |
| `jsoncpp` | 0:1.9.2-1.16.armv7l | 0:1.9.2-3.4.armv7l |
| `keyutils` | 0:1.6.3-1.2.armv7l | 0:1.6.3-2.3.armv7l |
| `kmod` | 0:34-1.2.armv7l | 0:34-2.3.armv7l |
| `kmod-compat` | 0:34-1.2.armv7l | 0:34-2.3.armv7l |
| `krb5` | 0:1.22.1-1.2.armv7l | 0:1.22.3-1.3.armv7l |
| `kzram-perf` | 0:1-1.1.armv7l | 0:1-2.1.armv7l |
| `libacl` | 0:2.3.2-1.12.armv7l | 0:2.3.2-2.24.armv7l |
| `libarchive` | 0:3.8.1-1.15.armv7l | 0:3.8.1-2.37.armv7l |
| `libasound` | 0:1.2.12-1.2.armv7l | 0:1.2.12-2.3.armv7l |
| `libatomic` | 0:14.2.0-1.15.armv7l | 0:14.2.0-2.22.armv7l |
| `libattr` | 0:2.5.1-1.12.armv7l | 0:2.5.1-2.27.armv7l |
| `libblkid` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `libbz2` | 0:1.0.8-1.12.armv7l | 0:1.0.8-2.29.armv7l |
| `libcap` | 0:2.73-1.13.armv7l | 0:2.78-1.8.armv7l |
| `libcap-tools` | 0:2.73-1.13.armv7l | 0:2.78-1.8.armv7l |
| `libcares` | 0:1.21.0-1.2.armv7l | 0:1.34.3-1.3.armv7l |
| `libcom_err` | 0:1.46.0-1.12.armv7l | 0:1.46.0-2.7.armv7l |
| `libcurl` | 0:8.11.0-1.2.armv7l | 0:8.11.0-2.3.armv7l |
| `libdatrie` | 0:0.2.13-1.2.armv7l | 0:0.2.13-2.3.armv7l |
| `libdrm` | 0:2.4.124-1.1.armv7l | 0:2.4.124-2.3.armv7l |
| `libdw` | 0:0.189-1.17.armv7l | 0:0.189-3.37.armv7l |
| `libelf` | 0:0.189-1.17.armv7l | 0:0.189-3.37.armv7l |
| `libevdev` | 0:1.13.3-1.1.armv7l | 0:1.13.3-2.3.armv7l |
| `libevent` | 0:2.1.12-1.2.armv7l | 0:2.1.12-2.3.armv7l |
| `libexif` | 0:0.6.22-1.3.armv7l | 0:0.6.22-2.3.armv7l |
| `libexpat` | 0:2.6.2-1.17.armv7l | 0:2.6.2-2.38.armv7l |
| `libfdisk` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `libffi` | 0:3.4.7-1.13.armv7l | 0:3.4.7-2.17.armv7l |
| `libfreebl3` | 0:3.109-1.18.armv7l | 0:3.132-1.49.armv7l |
| `libfuse` | 0:2.9.9-1.3.armv7l | 0:2.9.9-2.3.armv7l |
| `libgcc` | 0:14.2.0-1.15.armv7l | 0:14.2.0-2.22.armv7l |
| `libgcrypt` | 0:1.11.0-1.2.armv7l | 0:1.12.4-1.3.armv7l |
| `libgomp` | 0:14.2.0-1.15.armv7l | 0:14.2.0-2.22.armv7l |
| `libgpg-error` | 0:1.51-1.2.armv7l | 0:1.61-1.3.armv7l |
| `libhyphen` | 0:2.8.8-1.3.armv7l | 0:2.8.8-2.3.armv7l |
| `libicu` | 0:76.1-1.6.armv7l | 0:76.1-2.3.armv7l |
| `libicu-tzdata` | 0:76.1-1.6.armv7l | 0:76.1-2.3.armv7l |
| `libiri` | 0:1.1-1.3.armv7l | 0:1.1-2.3.armv7l |
| `libjpeg` | 0:8.2.2-1.2.armv7l | 0:8.2.2-2.5.armv7l |
| `libjpeg-turbo` | 0:3.0.4-1.2.armv7l | 0:3.0.4-2.5.armv7l |
| `libjson` | 0:0.18-1.2.armv7l | 0:0.18-2.5.armv7l |
| `libkeyutils` | 0:1.6.3-1.2.armv7l | 0:1.6.3-2.3.armv7l |
| `libkmod` | 0:34-1.2.armv7l | 0:34-2.3.armv7l |
| `libleveldb` | 0:1.23-1.2.armv7l | 0:1.23-2.5.armv7l |
| `libltdl` | 0:2.4.7-1.16.armv7l | 0:2.4.7-2.55.armv7l |
| `liblua` | 0:5.1.5-1.12.armv7l | 0:5.1.5-2.23.armv7l |
| `liblzma` | 0:5.8.1-1.17.armv7l | 0:5.8.1-2.41.armv7l |
| `libmagic` | 0:5.45-1.12.armv7l | 0:5.45-2.21.armv7l |
| `libmagic-data` | 0:5.45-1.12.armv7l | 0:5.45-2.21.armv7l |
| `libmount` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `libmtdev` | 0:1.1.6-1.3.armv7l | 0:1.1.6-2.3.armv7l |
| `libncurses` | 0:6.4-1.17.armv7l | 0:6.4-2.41.armv7l |
| `libncurses6` | 0:6.4-1.17.armv7l | 0:6.4-2.41.armv7l |
| `libnl2` | 0:2.0-2.2.armv7l | 0:2.0-3.3.armv7l |
| `libnl3` | 0:3.2.22-1.2.armv7l | 0:3.2.22-2.3.armv7l |
| `libogg` | 0:1.3.2-1.2.armv7l | 0:1.3.2-2.3.armv7l |
| `libopenssl11` | 0:1.1.1zh-1.16.armv7l | 0:1.1.1zj-2.35.armv7l |
| `libopenssl3` | 0:3.0.20-1.18.armv7l | 0:3.0.23-2.48.armv7l |
| `liborc` | 0:0.4.40-1.1.armv7l | 0:0.4.40-2.3.armv7l |
| `libpciaccess` | 0:0.13.2-1.2.armv7l | 0:0.13.2-2.3.armv7l |
| `libpcre` | 0:8.45-1.12.armv7l | 0:8.45-2.29.armv7l |
| `libpcrecpp` | 0:8.45-1.12.armv7l | 0:8.45-2.29.armv7l |
| `libpopt` | 0:1.16-1.12.armv7l | 0:1.16-2.23.armv7l |
| `libpsl` | 0:0.21.0-1.2.armv7l | 0:0.21.0-2.3.armv7l |
| `libreadline` | 0:5.2-1.13.armv7l | 0:5.2-2.30.armv7l |
| `libsigc++` | 0:2.10.7-1.1.armv7l | 0:2.10.7-2.3.armv7l |
| `libsmack` | 0:1.3.1-1.12.armv7l | 0:1.3.1-2.21.armv7l |
| `libsmartcols` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `libsndfile` | 0:1.2.2-1.2.armv7l | 0:1.2.2-3.3.armv7l |
| `libsoftokn3` | 0:3.109-1.18.armv7l | 0:3.132-1.49.armv7l |
| `libspeexdsp` | 0:1.2.1-10.3.armv7l | 0:1.2.1-11.3.armv7l |
| `libsqlite` | 0:3.50.2-1.12.armv7l | 0:3.50.2-2.26.armv7l |
| `libstdc++` | 0:14.2.0-1.15.armv7l | 0:14.2.0-2.22.armv7l |
| `libthai` | 0:0.1.18-1.2.armv7l | 0:0.1.18-2.3.armv7l |
| `libthai-data` | 0:0.1.18-1.2.armv7l | 0:0.1.18-2.3.armv7l |
| `libtheora` | 0:1.1.1-14.2.armv7l | 0:1.1.1-15.3.armv7l |
| `libtiff` | 0:4.7.0-1.2.armv7l | 0:4.7.0-2.5.armv7l |
| `libunwind` | 0:1.6.2-1.2.armv7l | 0:1.6.2-2.3.armv7l |
| `libuuid` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `libv4l` | 0:1.6.0-7.3.armv7l | 0:1.6.0-8.3.armv7l |
| `libvorbis` | 0:1.3.7-1.2.armv7l | 0:1.3.7-2.3.armv7l |
| `libvorbisenc` | 0:1.3.7-1.2.armv7l | 0:1.3.7-2.3.armv7l |
| `libwbxml2` | 0:0.11.10-1.3.armv7l | 0:0.11.10-2.5.armv7l |
| `libwebp` | 0:1.4.0-1.2.armv7l | 0:1.4.0-2.5.armv7l |
| `libxcrypt` | 0:4.4.36-1.17.armv7l | 0:4.5.2-1.57.armv7l |
| `libxml2` | 0:2.13.5-1.13.armv7l | 0:2.13.5-2.5.armv7l |
| `libxslt` | 0:1.1.42-1.2.armv7l | 0:1.1.42-2.3.armv7l |
| `libxslt-tools` | 0:1.1.42-1.2.armv7l | 0:1.1.42-2.3.armv7l |
| `libzip` | 0:1.11.3-1.2.armv7l | 0:1.11.3-1.24.armv7l |
| `libzstd1` | 0:1.5.6-1.16.armv7l | 0:1.5.6-2.28.armv7l |
| `minizip` | 0:1.3.1-1.15.armv7l | 0:1.3.1-2.35.armv7l |
| `net-tools` | 0:2.0_20121208git-1.2.armv7l | 0:2.0_20121208git-2.3.armv7l |
| `nfs-utils` | 0:0.0.2-2.3.armv7l | 0:0.0.2-3.3.armv7l |
| `nghttp2` | 0:1.51.0-1.2.armv7l | 0:1.51.0-2.4.armv7l |
| `nspr` | 0:4.36-1.12.armv7l | 0:4.36-2.23.armv7l |
| `nss` | 0:3.109-1.18.armv7l | 0:3.132-1.49.armv7l |
| `nss-certs` | 0:3.109-1.18.armv7l | 0:3.132-1.49.armv7l |
| `nss-sysinit` | 0:3.109-1.18.armv7l | 0:3.132-1.49.armv7l |
| `opencore-amr` | 0:0.1.3-2.3.armv7l | 0:0.1.3-3.3.armv7l |
| `openssl1.1` | 0:1.1.1zh-1.16.armv7l | 0:1.1.1zj-2.35.armv7l |
| `openssl3` | 0:3.0.20-1.18.armv7l | 0:3.0.23-2.48.armv7l |
| `opus` | 0:1.3.1-2.2.armv7l | 0:1.3.1-3.3.armv7l |
| `pam` | 0:1.1.6-1.2.armv7l | 0:1.1.6-2.3.armv7l |
| `pam-locale` | 0:1.1.6-1.3.noarch | 0:1.1.6-2.6.noarch |
| `pam-modules-extra` | 0:1.1.6-1.2.armv7l | 0:1.1.6-2.3.armv7l |
| `pkg-config` | 0:0.29.2-1.13.armv7l | 0:0.29.2-2.30.armv7l |
| `procps-ng` | 0:4.0.4-1.2.armv7l | 0:4.0.4-2.3.armv7l |
| `psmisc` | 0:23.6-1.3.armv7l | 0:23.6-2.3.armv7l |
| `rpm` | 0:4.14.1.1-1.14.armv7l | 0:4.14.1.1-2.30.armv7l |
| `rpm-security-plugin` | 0:4.14.1.1-1.14.armv7l | 0:4.14.1.1-2.30.armv7l |
| `rust-regex` | 0:1.7.1-1.3.armv7l | 0:1.7.1-2.10.armv7l |
| `rust-regex-syntax` | 0:0.6.28-1.3.armv7l | 0:0.6.28-2.10.armv7l |
| `sed` | 0:4.1c-1.2.armv7l | 0:4.1c-2.3.armv7l |
| `setup` | 0:0.9-1.1.noarch | 0:0.9-2.2.noarch |
| `shadow-utils` | 0:4.1.4.2-7.5.armv7l | 0:4.1.4.2-8.11.armv7l |
| `shadow-utils-adm` | 0:4.1.4.2-7.5.armv7l | 0:4.1.4.2-8.11.armv7l |
| `smack` | 0:1.3.1-1.12.armv7l | 0:1.3.1-2.21.armv7l |
| `soundtouch` | 0:1.9.0-1.3.armv7l | 0:1.9.0-2.3.armv7l |
| `sqlite` | 0:3.50.2-1.12.armv7l | 0:3.50.2-2.26.armv7l |
| `taglib` | 0:1.13.1-1.3.armv7l | 0:1.13.1-2.5.armv7l |
| `tar` | 0:1.17-1.2.armv7l | 0:1.17-2.3.armv7l |
| `terminfo-base-full` | 0:6.4-1.17.armv7l | 0:6.4-2.41.armv7l |
| `tinyxml2` | 0:10.0.0-1.1.armv7l | 0:10.0.0-2.3.armv7l |
| `tizen-release` | 0:10.0.0-1.4.armv7l | 0:10.0.0-2.10.armv7l |
| `tizen-release-profile_tv` | 0:10.0.0-1.4.armv7l | 0:10.0.0-2.10.armv7l |
| `unzip` | 0:610c25-1.2.armv7l | 0:610c25-3.3.armv7l |
| `update-alternatives` | 0:1.22.2-1.2.armv7l | 0:1.22.2-2.3.armv7l |
| `util-linux` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `uuidd` | 0:2.39.3-1.2.armv7l | 0:2.39.3-2.3.armv7l |
| `v4l-utils` | 0:1.6.0-7.3.armv7l | 0:1.6.0-8.3.armv7l |
| `vd-dosfstools` | 0:2.11-5.3.armv7l | 0:2.11-6.3.armv7l |
| `vd-net-config` | 0:1.1.41_2601028-1.armv7l | 0:1.1.42_2601217-1.armv7l |
| `vim` | 0:9.1.1557-1.3.armv7l | 0:9.1.1557-2.4.armv7l |
| `which` | 0:0.1-1.1.noarch | 0:0.1-2.1.noarch |
| `xdelta3` | 0:3.0.11-1.3.armv7l | 0:3.0.11-2.3.armv7l |
| `xdgmime` | 0:0.0.19-1.3.armv7l | 0:0.0.19-1.4.armv7l |
| `xmlsec1` | 0:1.2.41-1.2.armv7l | 0:1.2.41-2.3.armv7l |
| `xmlsec1-openssl` | 0:1.2.41-1.2.armv7l | 0:1.2.41-2.3.armv7l |
| `xz` | 0:5.8.1-1.17.armv7l | 0:5.8.1-2.41.armv7l |
| `zbar` | 0:0.10-23.3.armv7l | 0:0.10-24.3.armv7l |
| `zip` | 0:3.0-1.3.armv7l | 0:3.0-2.3.armv7l |
| `zlib` | 0:1.3.1-1.15.armv7l | 0:1.3.1-2.35.armv7l |
| `zram-perf` | 0:0.0.011-4.1.armv7l | 0:0.0.011-5.1.armv7l |

</details>

## 2. B memory accounting

Each figure uses the median of B600/660/720/780/840 within each boot, then the median of the three boot figures. The separate B capture at 620 s is verbose context. In all sixty B samples, the vd_memps Mem Used headline equals its own MemTotal minus MemFree. The `/proc/meminfo` snapshot was collected separately.

### .25

| B field | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- |
| MemTotal | 807,608 | 807,924 | +316 |
| MemFree | 312,072 | 321,508 | +9,436 |
| MemAvailable | 420,124 | 424,392 | +4,268 |
| Slab | 53,104 | 52,968 | -136 |
| SReclaimable | 12,492 | 12,524 | +32 |
| SUnreclaim | 40,628 | 40,532 | -96 |
| KernelStack | 5,132 | 5,132 | +0 |
| PageTables | 11,008 | 10,796 | -212 |
| VmallocUsed | unverified | unverified | unverified |
| Percpu | 848 | 848 | +0 |
| CmaTotal | 184,320 | 184,320 | +0 |
| CmaFree | 36,564 | 41,500 | +4,936 |
| Shmem | 3,240 | 2,972 | -268 |
| Buffers | 2,220 | 2,224 | +4 |
| Cached | 133,092 | 128,116 | -4,976 |
| SecPageTables | 0 | 0 | +0 |
| vd_memps VmallocUsed | 95,480 | 95,460 | -20 |
| vd_memps VmallocUsedPhy | 42,568 | 42,576 | +8 |
| vd_memps Vmalloc RAM Usage | 13,060 | 13,172 | +112 |
| MemUsed | 495,412 | 486,932 | -8,480 |

`/proc/meminfo` omitted `VmallocUsed` in every B sample. The vd_memps rows are separately recorded virtual and physical view counters.

Loaded `B-modules` at B600 was captured on both cohorts of .25. Names and reported size were stable across all three boots per cohort.

| Loaded module cohort | Count | Total bytes | Δ bytes vs R3 |
| --- | --- | --- | --- |
| R3 | 74 | 24,764,416 | Reference |
| R3b | 74 | 24,707,072 | -57,344 |

<details>
<summary>.25 per-module sizes from lsmod (74)</summary>

| Module | R3 B | R3b B | Δ B |
| --- | --- | --- | --- |
| `asix` | 28,672 | 28,672 | +0 |
| `ax88179_178a` | 20,480 | 20,480 | +0 |
| `btpcm` | 45,056 | 40,960 | -4,096 |
| `btsbc` | 12,288 | 12,288 | +0 |
| `btusb` | 442,368 | 446,464 | +4,096 |
| `cfg80211` | 569,344 | 512,000 | -57,344 |
| `ecryptfs` | 65,536 | 65,536 | +0 |
| `ehci_hcd` | 53,248 | 53,248 | +0 |
| `emdev` | 12,288 | 12,288 | +0 |
| `feature_config_driver` | 12,288 | 12,288 | +0 |
| `ff_memless` | 12,288 | 12,288 | +0 |
| `hid_amazon` | 12,288 | 12,288 | +0 |
| `hid_generic` | 12,288 | 12,288 | +0 |
| `hid_logitech_hidpp` | 32,768 | 32,768 | +0 |
| `hid_microsoft` | 16,384 | 20,480 | +4,096 |
| `hid_nintendo` | 28,672 | 28,672 | +0 |
| `hid_nvidia` | 16,384 | 12,288 | -4,096 |
| `hid_playstation` | 28,672 | 32,768 | +4,096 |
| `hid_sony` | 20,480 | 20,480 | +0 |
| `kantsu2e_frc` | 69,632 | 69,632 | +0 |
| `kfactory_drv` | 24,576 | 20,480 | -4,096 |
| `led_class` | 12,288 | 12,288 | +0 |
| `logger` | 184,320 | 180,224 | -4,096 |
| `lwipc` | 16,384 | 16,384 | +0 |
| `mali_kbase` | 475,136 | 438,272 | -36,864 |
| `ndp_alsa` | 2,314,240 | 2,334,720 | +20,480 |
| `ndp_codec` | 962,560 | 962,560 | +0 |
| `ndp_demod` | 524,288 | 532,480 | +8,192 |
| `ndp_drm` | 413,696 | 417,792 | +4,096 |
| `ndp_extin` | 45,056 | 49,152 | +4,096 |
| `ndp_gfx` | 327,680 | 299,008 | -28,672 |
| `ndp_hdmi` | 77,824 | 77,824 | +0 |
| `ndp_khdmi` | 1,015,808 | 958,464 | -57,344 |
| `ndp_led` | 77,824 | 65,536 | -12,288 |
| `ndp_misc` | 28,672 | 28,672 | +0 |
| `ndp_pq` | 3,575,808 | 3,723,264 | +147,456 |
| `ndp_preinit` | 749,568 | 765,952 | +16,384 |
| `ndp_sbm` | 69,632 | 65,536 | -4,096 |
| `ndp_tcon` | 307,200 | 307,200 | +0 |
| `ndp_tsd` | 425,984 | 454,656 | +28,672 |
| `ndp_video` | 2,732,032 | 2,863,104 | +131,072 |
| `phy_nvt_u2` | 16,384 | 16,384 | +0 |
| `phylink` | 28,672 | 28,672 | +0 |
| `pms_proc_entry` | 12,288 | 12,288 | +0 |
| `rtl8822eu` | 3,600,384 | 3,502,080 | -98,304 |
| `rtl8822eu_prealloc` | 12,288 | 12,288 | +0 |
| `sim` | 151,552 | 151,552 | +0 |
| `smart_deadlock` | 16,384 | 16,384 | +0 |
| `system_drv` | 24,576 | 24,576 | +0 |
| `temperature_sensor` | 40,960 | 40,960 | +0 |
| `tzdev` | 143,360 | 135,168 | -8,192 |
| `tztv_audio_amp` | 2,494,464 | 2,445,312 | -49,152 |
| `tztv_audio_amp_api` | 12,288 | 12,288 | +0 |
| `tztv_battery` | 24,576 | 24,576 | +0 |
| `tztv_eeprom` | 73,728 | 73,728 | +0 |
| `tztv_frc_tcon` | 102,400 | 102,400 | +0 |
| `tztv_frc_tcon_api` | 110,592 | 102,400 | -8,192 |
| `tztv_hdmi_switch` | 159,744 | 151,552 | -8,192 |
| `tztv_hdmi_switch_api` | 372,736 | 372,736 | +0 |
| `tztv_jackident` | 16,384 | 12,288 | -4,096 |
| `tztv_micom` | 81,920 | 77,824 | -4,096 |
| `tztv_tuner_atsc` | 536,576 | 528,384 | -8,192 |
| `tztv_tuner_drv_atsc` | 417,792 | 409,600 | -8,192 |
| `usb_common` | 12,288 | 12,288 | +0 |
| `usb_enable` | 20,480 | 20,480 | +0 |
| `usb_storage` | 49,152 | 45,056 | -4,096 |
| `usbcore` | 180,224 | 167,936 | -12,288 |
| `usbhid` | 20,480 | 20,480 | +0 |
| `usbnet` | 32,768 | 28,672 | -4,096 |
| `videobuf2_common` | 45,056 | 45,056 | +0 |
| `videobuf2_memops` | 12,288 | 12,288 | +0 |
| `videobuf2_v4l2` | 20,480 | 20,480 | +0 |
| `videobuf2_vmalloc` | 12,288 | 12,288 | +0 |
| `xpad` | 36,864 | 36,864 | +0 |

</details>

Resident PSS from C593, the last retained `smaps_rollup` before B. The full C600 smaps payload stays outside the repo. A process row groups readable PIDs by exact `comm` and sums them within each boot. Common names were observed at least once in each cohort. The per-name medians use observed boots only and show coverage. The version split requires a B600 command under an inventoried app directory, the same PID and comm in the neighbouring P2 stat capture, and a start time at or before C593. The same app ID and an unambiguous version are required across all occurrences. Native executables without this binding and ambiguous labels stay unverified. The grouping cannot prove identical binaries or libraries. Readable collector PSS remains in the totals.

Group figures are medians of the three boot-level group sums. A missing row contributes no measured PSS to its group sum, and unreadable rollups have no PSS value. The sum of group medians can differ from the median of the total.

| PSS group | Names | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- | --- |
| Same version | 19 | 87,538 | 80,148 | -7,390 |
| Different version | 0 | 0 | 0 | +0 |
| Unverified | 74 | 132,891 | 136,180 | +3,289 |
| Only one cohort | 1 | 3,028 | 0 | -3,028 |
| All readable PSS | 94 | 221,668 | 216,765 | -4,903 |

| Top 15 common comm | R3 KiB (boots) | R3b KiB (boots) | Δ KiB | Version group | Observed app package |
| --- | --- | --- | --- | --- | --- |
| `bms-service` | 10,651 (3/3) | 2,106 (3/3) | -8,545 | Same version | `com.samsung.tv.slive-daemon` 2.9.99927 |
| `TA_native-home` | 14,954 (3/3) | 13,112 (3/3) | -1,842 | Same version | `com.samsung.tv.native-home` 0.1.1 |
| `smartthings-thi` | 1,889 (3/3) | 3,221 (3/3) | +1,332 | Same version | `com.samsung.tizen.smartthings-thing` 6.0.38 |
| `org.tizen.easys` | 2,217 (3/3) | 2,970 (3/3) | +753 | Same version | `org.tizen.easysetup-daemon` 1.101.10 |
| `enlightenment` | 11,660 (3/3) | 12,336 (3/3) | +676 | Unverified | unverified |
| `fw-update-watch` | 281 (3/3) | 917 (3/3) | +636 | Unverified | unverified |
| `tvs-daemon` | 13,181 (3/3) | 13,805 (3/3) | +624 | Unverified | unverified |
| `slive-provider-` | 1,306 (3/3) | 1,907 (3/3) | +601 | Same version | `com.samsung.tv.slive-daemon` 2.9.99927 |
| `psa-init` | 2,017 (3/3) | 1,486 (3/3) | -531 | Unverified | unverified |
| `dseal` | 1,675 (3/3) | 2,151 (3/3) | +476 | Same version | `org.tizen.dseal` 1.2.4027 |
| `vd-net-config` | 2,788 (3/3) | 3,155 (3/3) | +367 | Unverified | unverified |
| `ira_main` | 11,538 (3/3) | 11,180 (3/3) | -358 | Unverified | unverified |
| `sso-service` | 4,134 (3/3) | 4,455 (3/3) | +321 | Same version | `org.tizen.ssoservice` 127.26.12181 |
| `TIFSDaemon` | 2,260 (3/3) | 2,567 (3/3) | +307 | Unverified | unverified |
| `CISAPIAppManage` | 632 (3/3) | 329 (3/3) | -303 | Same version | `com.samsung.tv.cis-api-service-app` 5.1.0 |

The following unverified PSS rows have a native executable basename matching a changed RPM name. The receipts contain no executable-to-RPM ownership query, so these rows stay in the unverified group.

| Common comm | Exact-name RPM candidate | R3 NEVRA | R3b NEVRA | Δ PSS KiB |
| --- | --- | --- | --- | --- |
| `vd-net-config` | `vd-net-config` | 0:1.1.41_2601028-1.armv7l | 0:1.1.42_2601217-1.armv7l | +367 |
| `vd-pkginfo-serv` | `bash` | 0:3.2.57-1.3.armv7l | 0:3.2.57-2.3.armv7l | +22 |
| `pm_monitor.sh` | `bash` | 0:3.2.57-1.3.armv7l | 0:3.2.57-2.3.armv7l | +16 |

The verified app bindings for common processes all have the same reported package version.

The working subtotal uses Slab + KernelStack + PageTables + Percpu, reported once. SReclaimable and SUnreclaim are already in Slab. CMA, cache, Shmem and Vmalloc are shown as observations and are excluded from the subtotal because their coverage can overlap other counters or PSS. Module sizes are the loaded byte counts from lsmod divided by 1024. All-readable PSS is used once, with the split shown for transparency. These counters have different scopes and are sampled at different times. The residual is arithmetic and its attribution is unverified.

| Reconciliation item | Δ KiB |
| --- | --- |
| Idle Mem Used | -8,480 |
| Kernel subtotal | -444 |
| lsmod bytes / 1024 | -56 |
| PSS same version | -7,390 |
| PSS different version | +0 |
| PSS unverified | +3,289 |
| PSS only one cohort | -3,028 |
| PSS all readable, direct median difference | -4,903 |
| Kernel subtotal + lsmod + all-readable PSS | -5,403 |
| Idle Mem Used minus subtotal | -3,077 |

| Supplementary vd_memps counter | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- |
| PSS | 220,261 | 215,019 | -5,242 |
| SWAP(Compressed) | 42,132 | 40,528 | -1,604 |
| GPUTotal | 29,492 | 30,624 | +1,132 |
| GemTotal | 236 | 236 | +0 |
| KernelTotal | 107,376 | 107,104 | -272 |
| Vmalloc Other | 11,200 | 11,200 | +0 |
| DMA | 676 | 676 | +0 |
| Cached Mem | 33,680 | 34,304 | +624 |

### .26

| B field | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- |
| MemTotal | 807,608 | 807,924 | +316 |
| MemFree | 238,660 | 261,780 | +23,120 |
| MemAvailable | 340,504 | 352,644 | +12,140 |
| Slab | 61,148 | 62,236 | +1,088 |
| SReclaimable | 15,028 | 15,344 | +316 |
| SUnreclaim | 46,228 | 46,808 | +580 |
| KernelStack | 6,052 | 6,044 | -8 |
| PageTables | 14,132 | 13,844 | -288 |
| VmallocUsed | unverified | unverified | unverified |
| Percpu | 896 | 928 | +32 |
| CmaTotal | 184,320 | 184,320 | +0 |
| CmaFree | 36,168 | 33,500 | -2,668 |
| Shmem | 2,844 | 2,784 | -60 |
| Buffers | 2,404 | 2,444 | +40 |
| Cached | 118,968 | 112,460 | -6,508 |
| SecPageTables | 0 | 0 | +0 |
| vd_memps VmallocUsed | 100,292 | 101,864 | +1,572 |
| vd_memps VmallocUsedPhy | 46,392 | 46,876 | +484 |
| vd_memps Vmalloc RAM Usage | 16,900 | 17,136 | +236 |
| MemUsed | 566,828 | 546,228 | -20,600 |

`/proc/meminfo` omitted `VmallocUsed` in every B sample. The vd_memps rows are separately recorded virtual and physical view counters.

Loaded `B-modules` at B600 was captured on both cohorts of .26. Names and reported size were stable across all three boots per cohort.

| Loaded module cohort | Count | Total bytes | Δ bytes vs R3 |
| --- | --- | --- | --- |
| R3 | 79 | 23,408,640 | Reference |
| R3b | 79 | 23,777,280 | +368,640 |

<details>
<summary>.26 per-module sizes from lsmod (79)</summary>

| Module | R3 B | R3b B | Δ B |
| --- | --- | --- | --- |
| `acmd` | 45,056 | 45,056 | +0 |
| `asix` | 28,672 | 28,672 | +0 |
| `ax88179_178a` | 20,480 | 20,480 | +0 |
| `btpcm` | 45,056 | 45,056 | +0 |
| `btsbc` | 12,288 | 12,288 | +0 |
| `btusb` | 442,368 | 450,560 | +8,192 |
| `cfg80211` | 569,344 | 528,384 | -40,960 |
| `ecryptfs` | 65,536 | 65,536 | +0 |
| `ehci_hcd` | 53,248 | 57,344 | +4,096 |
| `emdev` | 12,288 | 12,288 | +0 |
| `feature_config_driver` | 12,288 | 12,288 | +0 |
| `ff_memless` | 12,288 | 12,288 | +0 |
| `hid_amazon` | 12,288 | 12,288 | +0 |
| `hid_generic` | 12,288 | 12,288 | +0 |
| `hid_logitech_hidpp` | 32,768 | 32,768 | +0 |
| `hid_microsoft` | 16,384 | 20,480 | +4,096 |
| `hid_nintendo` | 28,672 | 28,672 | +0 |
| `hid_nvidia` | 16,384 | 12,288 | -4,096 |
| `hid_playstation` | 28,672 | 32,768 | +4,096 |
| `hid_sony` | 20,480 | 20,480 | +0 |
| `kantsu2e_frc` | 69,632 | 69,632 | +0 |
| `kantsu2e_tcon` | 69,632 | 73,728 | +4,096 |
| `kfactory_drv` | 24,576 | 20,480 | -4,096 |
| `led_class` | 12,288 | 12,288 | +0 |
| `logger` | 184,320 | 180,224 | -4,096 |
| `lwipc` | 16,384 | 16,384 | +0 |
| `mali_kbase` | 475,136 | 454,656 | -20,480 |
| `mt7668` | 1,875,968 | 1,982,464 | +106,496 |
| `mt7668_prealloc` | 12,288 | 12,288 | +0 |
| `ndp_alsa` | 2,314,240 | 2,371,584 | +57,344 |
| `ndp_codec` | 962,560 | 978,944 | +16,384 |
| `ndp_demod` | 524,288 | 536,576 | +12,288 |
| `ndp_drm` | 413,696 | 425,984 | +12,288 |
| `ndp_extin` | 45,056 | 49,152 | +4,096 |
| `ndp_gfx` | 327,680 | 303,104 | -24,576 |
| `ndp_hdmi` | 77,824 | 77,824 | +0 |
| `ndp_khdmi` | 1,015,808 | 966,656 | -49,152 |
| `ndp_led` | 77,824 | 65,536 | -12,288 |
| `ndp_misc` | 28,672 | 28,672 | +0 |
| `ndp_pq` | 3,575,808 | 3,747,840 | +172,032 |
| `ndp_preinit` | 749,568 | 770,048 | +20,480 |
| `ndp_sbm` | 69,632 | 65,536 | -4,096 |
| `ndp_tcon` | 307,200 | 307,200 | +0 |
| `ndp_tsd` | 425,984 | 458,752 | +32,768 |
| `ndp_video` | 2,732,032 | 2,891,776 | +159,744 |
| `phy_nvt_u2` | 16,384 | 16,384 | +0 |
| `phylink` | 28,672 | 28,672 | +0 |
| `pms_proc_entry` | 12,288 | 12,288 | +0 |
| `samhdcodec` | 155,648 | 151,552 | -4,096 |
| `sim` | 151,552 | 155,648 | +4,096 |
| `smart_deadlock` | 16,384 | 16,384 | +0 |
| `system_drv` | 24,576 | 24,576 | +0 |
| `temperature_sensor` | 40,960 | 40,960 | +0 |
| `tzdev` | 143,360 | 139,264 | -4,096 |
| `tztv_audio_amp` | 2,494,464 | 2,449,408 | -45,056 |
| `tztv_audio_amp_api` | 12,288 | 12,288 | +0 |
| `tztv_battery` | 24,576 | 24,576 | +0 |
| `tztv_eeprom` | 73,728 | 73,728 | +0 |
| `tztv_frc_tcon` | 102,400 | 106,496 | +4,096 |
| `tztv_frc_tcon_api` | 110,592 | 106,496 | -4,096 |
| `tztv_hdmi_switch` | 159,744 | 151,552 | -8,192 |
| `tztv_hdmi_switch_api` | 372,736 | 376,832 | +4,096 |
| `tztv_jackident` | 16,384 | 12,288 | -4,096 |
| `tztv_micom` | 81,920 | 77,824 | -4,096 |
| `tztv_tuner_atsc` | 536,576 | 536,576 | +0 |
| `tztv_tuner_drv_atsc` | 417,792 | 409,600 | -8,192 |
| `usb_common` | 12,288 | 12,288 | +0 |
| `usb_enable` | 20,480 | 20,480 | +0 |
| `usb_storage` | 49,152 | 45,056 | -4,096 |
| `usbcore` | 180,224 | 172,032 | -8,192 |
| `usbhid` | 20,480 | 20,480 | +0 |
| `usbnet` | 32,768 | 32,768 | +0 |
| `uvc` | 12,288 | 12,288 | +0 |
| `uvcvideo` | 86,016 | 81,920 | -4,096 |
| `videobuf2_common` | 45,056 | 45,056 | +0 |
| `videobuf2_memops` | 12,288 | 12,288 | +0 |
| `videobuf2_v4l2` | 20,480 | 20,480 | +0 |
| `videobuf2_vmalloc` | 12,288 | 12,288 | +0 |
| `xpad` | 36,864 | 36,864 | +0 |

</details>

Resident PSS from C593, the last retained `smaps_rollup` before B. The full C600 smaps payload stays outside the repo. A process row groups readable PIDs by exact `comm` and sums them within each boot. Common names were observed at least once in each cohort. The per-name medians use observed boots only and show coverage. The version split requires a B600 command under an inventoried app directory, the same PID and comm in the neighbouring P2 stat capture, and a start time at or before C593. The same app ID and an unambiguous version are required across all occurrences. Native executables without this binding and ambiguous labels stay unverified. The grouping cannot prove identical binaries or libraries. Readable collector PSS remains in the totals.

Group figures are medians of the three boot-level group sums. A missing row contributes no measured PSS to its group sum, and unreadable rollups have no PSS value. The sum of group medians can differ from the median of the total.

| PSS group | Names | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- | --- |
| Same version | 26 | 139,779 | 113,957 | -25,822 |
| Different version | 0 | 0 | 0 | +0 |
| Unverified | 75 | 101,807 | 99,895 | -1,912 |
| Only one cohort | 3 | 0 | 5,943 | +5,943 |
| All readable PSS | 104 | 241,037 | 222,334 | -18,703 |

| Top 15 common comm | R3 KiB (boots) | R3b KiB (boots) | Δ KiB | Version group | Observed app package |
| --- | --- | --- | --- | --- | --- |
| `TA_native-home` | 23,253 (3/3) | 10,727 (3/3) | -12,526 | Same version | `com.samsung.tv.native-home` 0.1.1 |
| `bms-service` | 7,192 (3/3) | 3,079 (3/3) | -4,113 | Same version | `com.samsung.tv.slive-daemon` 2.9.99927 |
| `adagent-service` | 1,656 (3/3) | 3,807 (3/3) | +2,151 | Same version | `com.samsung.tv.pisa-service` 31.18.0227 |
| `HEPsqFNie0.tvpl` | 43,655 (3/3) | 41,646 (3/3) | -2,009 | Same version | `HEPsqFNie0` 9.1.004 |
| `settings-servic` | 2,744 (3/3) | 4,625 (3/3) | +1,881 | Unverified | unverified |
| `sso-service` | 2,989 (3/3) | 4,068 (3/3) | +1,079 | Same version | `org.tizen.ssoservice` 127.26.12181 |
| `tv-viewer` | 23,059 (3/3) | 21,987 (3/3) | -1,072 | Same version | `org.tizen.tv-viewer` 0.3.8 |
| `tvs-daemon` | 13,020 (3/3) | 12,123 (3/3) | -897 | Unverified | unverified |
| `SWUAutoUpgrade` | 6,096 (3/3) | 5,376 (3/3) | -720 | Unverified | unverified |
| `common-daemon-b` | 4,348 (3/3) | 3,756 (3/3) | -592 | Unverified | unverified |
| `slive-provider-` | 973 (3/3) | 1,421 (3/3) | +448 | Same version | `com.samsung.tv.slive-daemon` 2.9.99927 |
| `webappservice` | 1,830 (3/3) | 1,408 (3/3) | -422 | Unverified | unverified |
| `amd` | 3,443 (3/3) | 3,083 (3/3) | -360 | Unverified | unverified |
| `context-aware-s` | 2,370 (3/3) | 2,019 (3/3) | -351 | Same version | `com.samsung.tv.context-aware-service` 2.6.012 |
| `sh` | 464 (3/3) | 803 (3/3) | +339 | Unverified | unverified |

The following unverified PSS rows have a native executable basename matching a changed RPM name. The receipts contain no executable-to-RPM ownership query, so these rows stay in the unverified group.

| Common comm | Exact-name RPM candidate | R3 NEVRA | R3b NEVRA | Δ PSS KiB |
| --- | --- | --- | --- | --- |
| `vd-pkginfo-serv` | `bash` | 0:3.2.57-1.3.armv7l | 0:3.2.57-2.3.armv7l | +12 |
| `pm_monitor.sh` | `bash` | 0:3.2.57-1.3.armv7l | 0:3.2.57-2.3.armv7l | -7 |
| `vd-net-config` | `vd-net-config` | 0:1.1.41_2601028-1.armv7l | 0:1.1.42_2601217-1.armv7l | +2 |

The verified app bindings for common processes all have the same reported package version.

The working subtotal uses Slab + KernelStack + PageTables + Percpu, reported once. SReclaimable and SUnreclaim are already in Slab. CMA, cache, Shmem and Vmalloc are shown as observations and are excluded from the subtotal because their coverage can overlap other counters or PSS. Module sizes are the loaded byte counts from lsmod divided by 1024. All-readable PSS is used once, with the split shown for transparency. These counters have different scopes and are sampled at different times. The residual is arithmetic and its attribution is unverified.

| Reconciliation item | Δ KiB |
| --- | --- |
| Idle Mem Used | -20,600 |
| Kernel subtotal | +772 |
| lsmod bytes / 1024 | +360 |
| PSS same version | -25,822 |
| PSS different version | +0 |
| PSS unverified | -1,912 |
| PSS only one cohort | +5,943 |
| PSS all readable, direct median difference | -18,703 |
| Kernel subtotal + lsmod + all-readable PSS | -17,571 |
| Idle Mem Used minus subtotal | -3,029 |

| Supplementary vd_memps counter | R3 KiB | R3b KiB | Δ KiB |
| --- | --- | --- | --- |
| PSS | 241,333 | 215,727 | -25,606 |
| SWAP(Compressed) | 77,268 | 81,276 | +4,008 |
| GPUTotal | 33,908 | 34,420 | +512 |
| GemTotal | 276 | 276 | +0 |
| KernelTotal | 122,056 | 123,328 | +1,272 |
| Vmalloc Other | 11,208 | 12,232 | +1,024 |
| DMA | 680 | 680 | +0 |
| Cached Mem | 10,056 | 12,420 | +2,364 |

## 3. Common module sizes, LLVM (3) vs (4)

Loaded sizes come from B600. ELF unwind bytes come from Step 0 and include only `.ARM.exidx*` section data, excluding relocations. Step 0 observed **249,632 B in 78 readable modules** on (3) and **0 B in 75 readable modules** on (4). `sim` has no section-size result. The loaded size column measures the full module allocation. A one-to-one explanation of the allocation delta by section bytes is unverified. [Image (3) section ledger](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.4/26/r3b/step0/module-sections.tsv) · [Image (4) section ledger](../../tizen-lite-llvm-kernel/benchmark/20261224/20261224.3/25/r3b/step0/module-sections.tsv).

**72 common B600 modules** total **21,417,984 B** on (3) and **21,192,704 B** on (4), a (4) − (3) difference of **-225,280 B**. The common B600 names have 227,232 B of observed Step 0 exidx on (3).

<details>
<summary>Common-module detail (72)</summary>

| Module | (3) lsmod B | (4) lsmod B | (4) − (3) B | (3) exidx B | (4) exidx B |
| --- | --- | --- | --- | --- | --- |
| `asix` | 28,672 | 28,672 | +0 | 584 | 0 |
| `ax88179_178a` | 20,480 | 20,480 | +0 | 352 | 0 |
| `btpcm` | 45,056 | 40,960 | -4,096 | 464 | 0 |
| `btsbc` | 12,288 | 12,288 | +0 | 16 | 0 |
| `btusb` | 450,560 | 446,464 | -4,096 | 3,032 | 0 |
| `cfg80211` | 528,384 | 512,000 | -16,384 | 13,000 | 0 |
| `ecryptfs` | 65,536 | 65,536 | +0 | 1,232 | 0 |
| `ehci_hcd` | 57,344 | 53,248 | -4,096 | 888 | 0 |
| `emdev` | 12,288 | 12,288 | +0 | 104 | 0 |
| `feature_config_driver` | 12,288 | 12,288 | +0 | 72 | 0 |
| `ff_memless` | 12,288 | 12,288 | +0 | 88 | 0 |
| `hid_amazon` | 12,288 | 12,288 | +0 | 136 | 0 |
| `hid_generic` | 12,288 | 12,288 | +0 | 40 | 0 |
| `hid_logitech_hidpp` | 32,768 | 32,768 | +0 | 488 | 0 |
| `hid_microsoft` | 20,480 | 20,480 | +0 | 168 | 0 |
| `hid_nintendo` | 28,672 | 28,672 | +0 | 280 | 0 |
| `hid_nvidia` | 12,288 | 12,288 | +0 | 136 | 0 |
| `hid_playstation` | 32,768 | 32,768 | +0 | 432 | 0 |
| `hid_sony` | 20,480 | 20,480 | +0 | 264 | 0 |
| `kantsu2e_frc` | 69,632 | 69,632 | +0 | 968 | 0 |
| `kfactory_drv` | 20,480 | 20,480 | +0 | 464 | 0 |
| `led_class` | 12,288 | 12,288 | +0 | 208 | 0 |
| `logger` | 180,224 | 180,224 | +0 | 1,072 | 0 |
| `lwipc` | 16,384 | 16,384 | +0 | 72 | 0 |
| `mali_kbase` | 454,656 | 438,272 | -16,384 | 12,920 | 0 |
| `ndp_alsa` | 2,371,584 | 2,334,720 | -36,864 | 36,184 | 0 |
| `ndp_codec` | 978,944 | 962,560 | -16,384 | 16,856 | 0 |
| `ndp_demod` | 536,576 | 532,480 | -4,096 | 4,968 | 0 |
| `ndp_drm` | 425,984 | 417,792 | -8,192 | 6,048 | 0 |
| `ndp_extin` | 49,152 | 49,152 | +0 | 1,168 | 0 |
| `ndp_gfx` | 303,104 | 299,008 | -4,096 | 4,456 | 0 |
| `ndp_hdmi` | 77,824 | 77,824 | +0 | 1,456 | 0 |
| `ndp_khdmi` | 966,656 | 958,464 | -8,192 | 6,728 | 0 |
| `ndp_led` | 65,536 | 65,536 | +0 | 1,480 | 0 |
| `ndp_misc` | 28,672 | 28,672 | +0 | 536 | 0 |
| `ndp_pq` | 3,747,840 | 3,723,264 | -24,576 | 25,696 | 0 |
| `ndp_preinit` | 770,048 | 765,952 | -4,096 | 8,176 | 0 |
| `ndp_sbm` | 65,536 | 65,536 | +0 | 688 | 0 |
| `ndp_tcon` | 307,200 | 307,200 | +0 | 1,928 | 0 |
| `ndp_tsd` | 458,752 | 454,656 | -4,096 | 5,688 | 0 |
| `ndp_video` | 2,891,776 | 2,863,104 | -28,672 | 28,840 | 0 |
| `phy_nvt_u2` | 16,384 | 16,384 | +0 | 120 | 0 |
| `phylink` | 28,672 | 28,672 | +0 | 624 | 0 |
| `pms_proc_entry` | 12,288 | 12,288 | +0 | 32 | 0 |
| `sim` | 155,648 | 151,552 | -4,096 | unverified | unverified |
| `smart_deadlock` | 16,384 | 16,384 | +0 | 176 | 0 |
| `system_drv` | 24,576 | 24,576 | +0 | 440 | 0 |
| `temperature_sensor` | 40,960 | 40,960 | +0 | 480 | 0 |
| `tzdev` | 139,264 | 135,168 | -4,096 | 2,248 | 0 |
| `tztv_audio_amp` | 2,449,408 | 2,445,312 | -4,096 | 4,848 | 0 |
| `tztv_audio_amp_api` | 12,288 | 12,288 | +0 | 24 | 0 |
| `tztv_battery` | 24,576 | 24,576 | +0 | 512 | 0 |
| `tztv_eeprom` | 73,728 | 73,728 | +0 | 832 | 0 |
| `tztv_frc_tcon` | 106,496 | 102,400 | -4,096 | 1,344 | 0 |
| `tztv_frc_tcon_api` | 106,496 | 102,400 | -4,096 | 2,616 | 0 |
| `tztv_hdmi_switch` | 151,552 | 151,552 | +0 | 3,248 | 0 |
| `tztv_hdmi_switch_api` | 376,832 | 372,736 | -4,096 | 5,136 | 0 |
| `tztv_jackident` | 12,288 | 12,288 | +0 | 104 | 0 |
| `tztv_micom` | 77,824 | 77,824 | +0 | 1,760 | 0 |
| `tztv_tuner_atsc` | 536,576 | 528,384 | -8,192 | 4,736 | 0 |
| `tztv_tuner_drv_atsc` | 409,600 | 409,600 | +0 | 1,752 | 0 |
| `usb_common` | 12,288 | 12,288 | +0 | 168 | 0 |
| `usb_enable` | 20,480 | 20,480 | +0 | 240 | 0 |
| `usb_storage` | 45,056 | 45,056 | +0 | 552 | 0 |
| `usbcore` | 172,032 | 167,936 | -4,096 | 4,504 | 0 |
| `usbhid` | 20,480 | 20,480 | +0 | 376 | 0 |
| `usbnet` | 32,768 | 28,672 | -4,096 | 552 | 0 |
| `videobuf2_common` | 45,056 | 45,056 | +0 | 576 | 0 |
| `videobuf2_memops` | 12,288 | 12,288 | +0 | 32 | 0 |
| `videobuf2_v4l2` | 20,480 | 20,480 | +0 | 376 | 0 |
| `videobuf2_vmalloc` | 12,288 | 12,288 | +0 | 176 | 0 |
| `xpad` | 36,864 | 36,864 | +0 | 272 | 0 |

</details>

| B600 only on | Module | lsmod B | Step 0 exidx B |
| --- | --- | --- | --- |
| (3) .26 | `acmd` | 45,056 | 792 |
| (3) .26 | `kantsu2e_tcon` | 73,728 | 952 |
| (3) .26 | `mt7668` | 1,982,464 | 17,544 |
| (3) .26 | `mt7668_prealloc` | 12,288 | 40 |
| (3) .26 | `samhdcodec` | 151,552 | 1,448 |
| (3) .26 | `uvc` | 12,288 | 8 |
| (3) .26 | `uvcvideo` | 81,920 | 1,616 |
| (4) .25 | `rtl8822eu` | 3,502,080 | 0 |
| (4) .25 | `rtl8822eu_prealloc` | 12,288 | 0 |

The Step 0 modules exclusive to (3) .26 were `acmd`, `kantsu2e_tcon`, `mt7668`, `mt7668_prealloc`, `samhdcodec`. The Step 0 modules exclusive to (4) .25 were `rtl8822eu`, `rtl8822eu_prealloc`. All B600 loaded modules totaled 23,777,280 B on .26 and 24,707,072 B on .25. The board inventories differ by the modules listed above.

## 4. Systemd timing

The first ranking per board is the largest positive shift in ActiveEnter since boot. The second ranks increases in activation elapsed time from InactiveExit to ActiveEnter. The D captures give unit IDs and timestamps without RPM ownership. The inventory column flags exact unit-stem matches to an installed app or RPM version. Those matches identify names in the inventory. File ownership and the critical dependency path are unverified.

### .25

| Manager clock (s) | R3 median [min, max] | R3b median [min, max] | Δ median s |
| --- | --- | --- | --- |
| UserspaceTimestamp | 3.019 [2.534, 3.371] | 3.781 [3.393, 4.634] | +0.763 |
| Finish minus UserspaceTimestamp | 106.631 [105.637, 106.665] | 106.483 [105.326, 108.295] | -0.149 |
| FinishTimestamp | 109.165 [109.008, 109.684] | 109.960 [109.876, 112.076] | +0.795 |

588 unit IDs have a positive recorded start and a valid active timestamp at or before manager finish in all six boots. Start means InactiveExitTimestampMonotonic because ActivatingEnter was absent. Median start, active and elapsed are computed separately. Unit timestamps can overlap and the dependency path is unverified.

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `dev-bus-usb-001-001.device` | 11.197 / 11.197 / 0.000 | 20.375 / 20.375 / 0.000 | +9.178 | +0.000 | — |
| `sys-devices-platform-fc1f0000.ehci-usb1.device` | 11.197 / 11.197 / 0.000 | 20.375 / 20.375 / 0.000 | +9.178 | +0.000 | — |
| `dev-bus-usb-003-001.device` | 11.189 / 11.189 / 0.000 | 20.329 / 20.329 / 0.000 | +9.140 | +0.000 | — |
| `sys-devices-platform-fc1a0000.ehci-usb3.device` | 11.189 / 11.189 / 0.000 | 20.329 / 20.329 / 0.000 | +9.140 | +0.000 | — |
| `sys-devices-platform-fc000000.ehci-usb2.device` | 11.184 / 11.184 / 0.000 | 18.850 / 18.850 / 0.000 | +7.666 | +0.000 | — |
| `dev-bus-usb-002-001.device` | 11.184 / 11.184 / 0.000 | 18.850 / 18.850 / 0.000 | +7.666 | +0.000 | — |
| `sys-subsystem-net-devices-p2p0.device` | 11.135 / 11.135 / 0.000 | 18.172 / 18.172 / 0.000 | +7.037 | +0.000 | — |
| `sys-devices-platform-fc000000.ehci-usb2-2\x2d1-2\x2d1:1.2-net-p2p0.device` | 11.137 / 11.137 / 0.000 | 18.172 / 18.172 / 0.000 | +7.034 | +0.000 | — |
| `vdtizen-bootseq-SM-starter.path` | 15.254 / 15.254 / 0.000 | 21.396 / 21.396 / 0.000 | +6.142 | +0.000 | — |
| `vdtizen-bootseq-PNP-starter.path` | 15.254 / 15.254 / 0.000 | 21.396 / 21.396 / 0.000 | +6.142 | +0.000 | — |
| `fconfigd.service` | 14.987 / 15.043 / 0.057 | 19.730 / 20.959 / 1.228 | +5.915 | +1.172 | unverified |
| `media-analytics-service.service` | 12.764 / 15.094 / 1.783 | 12.681 / 20.984 / 8.396 | +5.891 | +6.614 | unverified |
| `vdca-check.service` | 14.065 / 18.012 / 3.775 | 13.105 / 23.857 / 10.932 | +5.845 | +7.157 | unverified |
| `vddebugmenu.service` | 15.028 / 15.028 / 0.000 | 20.834 / 20.834 / 0.000 | +5.806 | +0.000 | RPM same 0:0.5.3-1.armv7l |
| `was-background-update.service` | 15.033 / 15.033 / 0.000 | 20.839 / 20.839 / 0.000 | +5.806 | +0.000 | unverified |
| `source-service.service` | 15.021 / 15.021 / 0.000 | 20.820 / 20.820 / 0.000 | +5.799 | +0.000 | RPM same 0:1.23.1004-1.armv7l |
| `settings-service.service` | 15.016 / 15.016 / 0.000 | 20.814 / 20.814 / 0.000 | +5.798 | +0.000 | system app same 0.1.1<br>RPM same 0:0.1.1-1.armv7l |
| `register-device.service` | 15.012 / 15.012 / 0.000 | 20.710 / 20.710 / 0.000 | +5.699 | +0.000 | unverified |
| `sys-subsystem-net-devices-wlan0.device` | 12.833 / 12.833 / 0.000 | 18.405 / 18.405 / 0.000 | +5.572 | +0.000 | — |
| `sys-devices-platform-fc000000.ehci-usb2-2\x2d1-2\x2d1:1.2-net-wlan0.device` | 12.833 / 12.833 / 0.000 | 18.405 / 18.405 / 0.000 | +5.572 | +0.000 | — |

<details>
<summary>.25 top 20 increases in activation elapsed time</summary>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `vdca-check.service` | 14.065 / 18.012 / 3.775 | 13.105 / 23.857 / 10.932 | +5.845 | +7.157 | unverified |
| `media-analytics-service.service` | 12.764 / 15.094 / 1.783 | 12.681 / 20.984 / 8.396 | +5.891 | +6.614 | unverified |
| `AT-HUB.service` | 14.946 / 17.295 / 1.368 | 15.060 / 21.288 / 6.042 | +3.992 | +4.674 | system app same 1.8 |
| `esd.service` | 12.177 / 14.922 / 0.948 | 11.858 / 14.287 / 4.191 | -0.636 | +3.243 | RPM same 0:1.1.6-1.armv7l |
| `license-manager-agent.service` | 12.760 / 15.028 / 2.268 | 12.675 / 18.462 / 5.067 | +3.434 | +2.800 | unverified |
| `app_ready.service` | 14.961 / 16.462 / 0.511 | 16.262 / 20.952 / 3.091 | +4.489 | +2.580 | unverified |
| `vdtizen-bootseq-boot-sound.service` | 6.674 / 8.530 / 1.856 | 7.775 / 11.469 / 3.948 | +2.939 | +2.092 | unverified |
| `buxton2_lite.service` | 8.479 / 8.948 / 0.492 | 8.950 / 11.720 / 2.183 | +2.773 | +1.691 | RPM same 0:1.1-0.armv7l |
| `display-manager.service` | 15.993 / 17.228 / 0.271 | 19.779 / 21.174 / 1.959 | +3.946 | +1.689 | unverified |
| `system-default-target-done.service` | 14.030 / 14.422 / 0.392 | 12.721 / 14.598 / 1.904 | +0.177 | +1.512 | unverified |
| `dev-zram0.device` | 11.674 / 20.854 / 9.220 | 11.781 / 21.919 / 10.485 | +1.066 | +1.264 | — |
| `fconfigd.service` | 14.987 / 15.043 / 0.057 | 19.730 / 20.959 / 1.228 | +5.915 | +1.172 | unverified |
| `chromium-efl-vd.service` | 12.728 / 14.703 / 1.332 | 12.653 / 14.962 / 2.309 | +0.258 | +0.977 | unverified |
| `central-key-manager.service` | 18.826 / 22.381 / 2.537 | 18.642 / 22.939 / 3.486 | +0.558 | +0.950 | unverified |
| `org.tizen.ssoservice.service` | 24.127 / 24.853 / 0.877 | 26.235 / 27.513 / 1.663 | +2.660 | +0.786 | system app same 127.26.12181<br>RPM same 0:26.10271-1.armv7l |
| `reminder-service.service` | 29.038 / 29.859 / 1.292 | 33.762 / 35.330 / 1.949 | +5.472 | +0.658 | RPM same 0:0.2-1.armv7l |
| `slive-provider-daemon.service` | 5.156 / 8.303 / 3.147 | 7.382 / 11.482 / 3.734 | +3.179 | +0.587 | unverified |
| `nsjail.service` | 26.856 / 27.871 / 0.578 | 31.415 / 32.005 / 1.085 | +4.134 | +0.507 | RPM same 0:3.0.20210707-0.armv7l |
| `stc-manager.service` | 30.226 / 30.578 / 0.353 | 35.445 / 36.054 / 0.852 | +5.476 | +0.500 | RPM same 0:0.1.7-0.armv7l |
| `security-manager-cleanup.service` | 12.851 / 15.664 / 1.683 | 12.707 / 14.821 / 2.114 | -0.843 | +0.431 | unverified |

</details>

<details>
<summary>.25 eligible units with a changed exact-name inventory match (1)</summary>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `vd-net-config.service` | 6.495 / 8.293 / 1.797 | 7.481 / 7.946 / 0.698 | -0.347 | -1.099 | RPM change 0:1.1.41_2601028-1.armv7l → 0:1.1.42_2601217-1.armv7l |

</details>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `graphical.target` | 31.745 / 31.745 / 0.000 | 36.901 / 36.901 / 0.000 | +5.156 | +0.000 | — |
| `booting-done.service` | 68.418 / 68.418 / 0.000 | 71.789 / 71.789 / 0.000 | +3.370 | +0.000 | unverified |
| `delayed.target` | 68.477 / 68.477 / 0.000 | 71.839 / 71.839 / 0.000 | +3.362 | +0.000 | — |
| `system-delayed-target-done.service` | 68.485 / 68.506 / 0.021 | 71.842 / 71.861 / 0.019 | +3.356 | -0.002 | unverified |

`system-delayed-target-done.service` active timestamp preceded manager finish by 37337.821–45245.871 ms across the six boots. Timing alone leaves the underlying dependency or cause unverified.

### .26

| Manager clock (s) | R3 median [min, max] | R3b median [min, max] | Δ median s |
| --- | --- | --- | --- |
| UserspaceTimestamp | 3.829 [2.657, 4.298] | 4.077 [3.222, 4.686] | +0.248 |
| Finish minus UserspaceTimestamp | 114.311 [110.030, 118.303] | 128.148 [124.382, 130.683] | +13.837 |
| FinishTimestamp | 118.139 [114.328, 120.960] | 132.224 [127.604, 135.369] | +14.085 |

587 unit IDs have a positive recorded start and a valid active timestamp at or before manager finish in all six boots. Start means InactiveExitTimestampMonotonic because ActivatingEnter was absent. Median start, active and elapsed are computed separately. Unit timestamps can overlap and the dependency path is unverified.

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `system-comss\x2dwatcherd.slice` | 47.437 / 47.437 / 0.000 | 83.877 / 83.877 / 0.000 | +36.440 | +0.000 | — |
| `org.tizen.easysetup-daemon.service` | 67.796 / 74.228 / 7.067 | 96.470 / 107.770 / 11.243 | +33.542 | +4.176 | system app same 1.101.10<br>RPM same 0:25.04.22-1.2.armv7l |
| `playready_hdssmack.service` | 51.408 / 51.873 / 0.465 | 83.051 / 83.343 / 0.776 | +31.470 | +0.310 | unverified |
| `sesd.service` | 67.826 / 70.080 / 2.889 | 94.869 / 99.341 / 5.972 | +29.261 | +3.083 | unverified |
| `nsjail.service` | 61.646 / 65.228 / 2.474 | 83.411 / 90.740 / 7.329 | +25.512 | +4.855 | RPM same 0:3.0.20210707-0.armv7l |
| `media-server.service` | 61.568 / 61.568 / 0.000 | 82.270 / 82.270 / 0.000 | +20.702 | +0.000 | RPM same 0:0.8.17-0.armv7l |
| `system-graphical-target-done.service` | 94.324 / 94.417 / 0.144 | 113.504 / 113.902 / 0.284 | +19.485 | +0.140 | unverified |
| `graphical.target` | 94.312 / 94.312 / 0.000 | 113.496 / 113.496 / 0.000 | +19.184 | +0.000 | — |
| `multi-user.target` | 94.311 / 94.311 / 0.000 | 113.496 / 113.496 / 0.000 | +19.184 | +0.000 | — |
| `mde-framework.service` | 61.537 / 61.537 / 0.000 | 80.236 / 80.236 / 0.000 | +18.700 | +0.000 | unverified |
| `opt-usr-home-owner-content.mount` | 77.651 / 77.651 / 0.000 | 95.997 / 95.997 / 0.000 | +18.346 | +0.000 | — |
| `fw-update-service.service` | 64.942 / 86.568 / 20.657 | 64.018 / 104.099 / 41.461 | +17.530 | +20.804 | RPM same 0:0.2-1.armv7l |
| `sshd.service` | 84.994 / 85.305 / 3.046 | 98.493 / 102.682 / 2.915 | +17.377 | -0.131 | unverified |
| `com.samsung.tv.cis-api-service-app.service` | 51.898 / 51.898 / 0.000 | 66.955 / 66.955 / 0.000 | +15.057 | +0.000 | system app same 5.1.0<br>RPM same 0:5.1.0-1.armv7l |
| `delayed.target` | 117.501 / 117.501 / 0.000 | 132.153 / 132.153 / 0.000 | +14.652 | +0.000 | — |
| `system-delayed-target-done.service` | 117.509 / 117.608 / 0.099 | 132.170 / 132.224 / 0.054 | +14.615 | -0.045 | unverified |
| `booting-done.service` | 117.294 / 117.294 / 0.000 | 131.582 / 131.582 / 0.000 | +14.288 | +0.000 | unverified |
| `system-delayed-target-trigger.service` | 86.724 / 117.271 / 31.554 | 99.776 / 131.553 / 32.250 | +14.283 | +0.696 | unverified |
| `swu-verifier-tv.service` | 84.706 / 91.368 / 9.559 | 97.711 / 104.743 / 7.033 | +13.376 | -2.527 | unverified |
| `user-presence.service` | 93.095 / 93.095 / 0.000 | 106.020 / 106.020 / 0.000 | +12.925 | +0.000 | RPM same 0:25.03.05-1.armv7l |

<details>
<summary>.26 top 20 increases in activation elapsed time</summary>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `fw-update-service.service` | 64.942 / 86.568 / 20.657 | 64.018 / 104.099 / 41.461 | +17.530 | +20.804 | RPM same 0:0.2-1.armv7l |
| `samsung-easy-support.service` | 75.444 / 89.472 / 13.881 | 74.099 / 99.841 / 22.182 | +10.369 | +8.300 | system app same 0.5<br>RPM same 0:0.5-0001.armv7l |
| `org.tizen.ssoservice.service` | 28.195 / 34.786 / 4.899 | 25.911 / 35.790 / 11.382 | +1.005 | +6.483 | system app same 127.26.12181<br>RPM same 0:26.10271-1.armv7l |
| `webappenc-initializer.service` | 34.724 / 40.126 / 1.700 | 30.446 / 37.782 / 7.336 | -2.344 | +5.636 | unverified |
| `dotnet-init.service` | 75.293 / 78.349 / 5.282 | 73.965 / 84.213 / 10.248 | +5.864 | +4.966 | unverified |
| `nsjail.service` | 61.646 / 65.228 / 2.474 | 83.411 / 90.740 / 7.329 | +25.512 | +4.855 | RPM same 0:3.0.20210707-0.armv7l |
| `org.tizen.easysetup-daemon.service` | 67.796 / 74.228 / 7.067 | 96.470 / 107.770 / 11.243 | +33.542 | +4.176 | system app same 1.101.10<br>RPM same 0:25.04.22-1.2.armv7l |
| `org.tizen.UsbSyncDisplay.service` | 87.555 / 90.938 / 3.383 | 87.041 / 93.879 / 6.572 | +2.941 | +3.188 | system app same 0.0.1<br>RPM same 0:0.0.1-1.armv7l |
| `sesd.service` | 67.826 / 70.080 / 2.889 | 94.869 / 99.341 / 5.972 | +29.261 | +3.083 | unverified |
| `org.tizen.acm-service.service` | 37.229 / 52.501 / 13.050 | 38.449 / 54.715 / 15.486 | +2.214 | +2.436 | RPM same 0:0.0.91-1.armv7l |
| `slive-provider-daemon.service` | 5.865 / 9.591 / 2.913 | 6.734 / 10.957 / 5.000 | +1.366 | +2.087 | unverified |
| `device-certificate-manager.service` | 112.111 / 112.895 / 0.784 | 116.501 / 121.638 / 2.775 | +8.743 | +1.991 | RPM same 0:3.0.1-0.armv7l |
| `gamepad-driver.service` | 71.590 / 73.089 / 1.498 | 73.461 / 76.809 / 3.348 | +3.720 | +1.850 | unverified |
| `app_ready.service` | 23.293 / 24.718 / 0.578 | 17.996 / 18.938 / 2.425 | -5.780 | +1.847 | unverified |
| `systemd-sysctl.service` | 5.922 / 9.559 / 2.565 | 6.760 / 11.919 / 4.386 | +2.359 | +1.821 | unverified |
| `org.tizen.dseal.service` | 23.359 / 38.580 / 12.748 | 16.689 / 30.964 / 14.338 | -7.616 | +1.590 | system app same 1.2.4027<br>RPM same 0:1.2.26-1.armv7l |
| `license-manager-agent.service` | 15.672 / 22.434 / 2.999 | 13.325 / 16.737 / 4.292 | -5.697 | +1.293 | unverified |
| `sdbd.service` | 15.751 / 21.696 / 0.784 | 14.116 / 15.532 / 2.041 | -6.164 | +1.256 | RPM same 0:3.0.50-0.armv7l |
| `vdca-check.service` | 20.968 / 33.488 / 12.537 | 15.526 / 30.576 / 13.617 | -2.912 | +1.080 | unverified |
| `dev-zram0.device` | 11.982 / 26.689 / 13.346 | 10.699 / 25.628 / 14.393 | -1.061 | +1.048 | — |

</details>

<details>
<summary>.26 eligible units with a changed exact-name inventory match (1)</summary>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `vd-net-config.service` | 6.154 / 8.520 / 2.514 | 6.799 / 7.246 / 0.447 | -1.274 | -2.067 | RPM change 0:1.1.41_2601028-1.armv7l → 0:1.1.42_2601217-1.armv7l |

</details>

| Unit | R3 start / active / elapsed s | R3b start / active / elapsed s | Δ active s | Δ elapsed s | Exact-name inventory match |
| --- | --- | --- | --- | --- | --- |
| `graphical.target` | 94.312 / 94.312 / 0.000 | 113.496 / 113.496 / 0.000 | +19.184 | +0.000 | — |
| `booting-done.service` | 117.294 / 117.294 / 0.000 | 131.582 / 131.582 / 0.000 | +14.288 | +0.000 | unverified |
| `delayed.target` | 117.501 / 117.501 / 0.000 | 132.153 / 132.153 / 0.000 | +14.652 | +0.000 | — |
| `system-delayed-target-done.service` | 117.509 / 117.608 / 0.099 | 132.170 / 132.224 / 0.054 | +14.615 | -0.045 | unverified |

`system-delayed-target-done.service` active timestamp preceded manager finish by 0.695–1669.097 ms across the six boots. Timing alone leaves the underlying dependency or cause unverified.

## 5. Microbenchmarks

The five values in each cell follow E run order. Each cohort range pools 15 valid runs. The median of the three boot medians is included to tie back to the original cohort reports. Range overlap is descriptive.

### .25

| Cohort | Boot | getpid_ns | pipe_switch_us | fork_exit_wait_us | faults_per_s |
| --- | --- | --- | --- | --- | --- |
| R3 | attempt-01 | 210.636250, 226.811917, 228.278499, 203.724750, 212.537000 | 8.622189, 9.689099, 8.718901, 8.549291, 8.978243 | 365.098834, 258.901668, 309.303334, 249.433668, 260.374168 | 172035.633048, 193636.646435, 200215.686454, 199880.647440, 205485.808887 |
| R3 | attempt-02 | 203.471750, 202.825000, 215.700916, 209.841750, 224.154583 | 10.272173, 8.826154, 8.771236, 9.308278, 8.875091 | 410.704500, 249.019000, 255.716000, 275.974000, 296.095500 | 167217.372889, 202704.541799, 194105.592257, 202034.027887, 209619.500816 |
| R3 | attempt-03 | 209.745083, 215.689083, 252.209334, 229.007083, 209.880333 | 10.289082, 10.428752, 8.904645, 10.407241, 11.792767 | 278.807000, 282.091334, 243.668166, 381.836500, 254.724500 | 207845.808856, 202334.468509, 191089.154882, 199889.792207, 201963.672672 |
| R3b | attempt-03 | 226.460334, 225.271916, 230.824750, 228.393833, 227.242000 | 11.089155, 11.317658, 11.410048, 11.485642, 11.347123 | 269.283166, 488.938166, 262.708332, 261.113000, 282.081334 | 170430.992559, 177046.169446, 183619.664500, 187953.853520, 189194.598111 |
| R3b | attempt-04 | 219.411750, 216.813250, 229.901250, 221.512167, 249.220166 | 9.611326, 12.576358, 9.201399, 9.217432, 9.372013 | 290.028500, 276.476834, 294.485166, 274.331500, 271.894000 | 181728.606185, 195288.046531, 173844.152050, 165304.737174, 185476.094289 |
| R3b | attempt-05 | 221.612666, 217.911083, 221.993167, 261.129583, 216.788417 | 10.305543, 9.274765, 9.566579, 9.456510, 11.462057 | 432.273834, 302.709832, 317.058666, 259.401500, 306.035666 | 148187.454163, 177846.123873, 186569.267427, 184429.908006, 180752.067164 |

| Metric | R3 pooled median [min, max] | R3b pooled median [min, max] | Δ pooled median % | Pooled ranges overlap | Median of boot medians (Δ %) |
| --- | --- | --- | --- | --- | --- |
| getpid_ns | 212.537 [202.825, 252.209] | 225.272 [216.788, 261.130] | +5.99% | Yes | 212.537 → 221.613 (+4.27%) |
| pipe_switch_us | 8.978 [8.549, 11.793] | 10.306 [9.201, 12.576] | +14.78% | Yes | 8.875 → 9.567 (+7.79%) |
| fork_exit_wait_us | 275.974 [243.668, 410.704] | 282.081 [259.401, 488.938] | +2.21% | Yes | 275.974 → 276.477 (+0.18%) |
| faults_per_s | 200,215.686 [167,217.373, 209,619.501] | 181,728.606 [148,187.454, 195,288.047] | -9.23% | Yes | 201,963.673 → 181,728.606 (-10.02%) |

### .26

| Cohort | Boot | getpid_ns | pipe_switch_us | fork_exit_wait_us | faults_per_s |
| --- | --- | --- | --- | --- | --- |
| R3 | attempt-01 | 210.023584, 215.110583, 201.834917, 210.581666, 216.061083 | 8.594225, 8.716368, 8.634663, 8.736697, 8.772037 | 246.062000, 246.999832, 256.098000, 254.473166, 247.741334 | 194457.879230, 204170.262347, 191641.793042, 192060.767727, 189619.022816 |
| R3 | attempt-02 | 212.199417, 204.514333, 219.512750, 204.736000, 210.633083 | 8.672787, 8.713169, 8.704097, 8.644878, 8.613371 | 259.059500, 300.769668, 255.612168, 253.895166, 271.947500 | 205931.767530, 170717.496023, 209223.775197, 199500.153729, 210585.846123 |
| R3 | attempt-04 | 212.620500, 229.408500, 206.762000, 201.944916, 234.162417 | 8.820273, 10.327180, 9.896972, 10.125813, 8.571127 | 270.896668, 305.278832, 270.534000, 286.934334, 354.010334 | 207807.580936, 170643.411169, 199732.414155, 164611.479684, 194846.588399 |
| R3b | attempt-02 | 221.913834, 238.952250, 233.901500, 220.406583, 225.323917 | 11.507812, 11.282684, 9.409192, 11.395859, 9.430163 | 274.691166, 262.523334, 275.535834, 263.257000, 262.130332 | 179968.640157, 173514.901116, 185649.306352, 178914.109510, 177862.534602 |
| R3b | attempt-03 | 227.852667, 216.678750, 246.336583, 218.037833, 222.180666 | 9.371737, 9.355998, 9.308544, 9.845962, 9.558546 | 276.332166, 274.601000, 285.005500, 284.547500, 292.206832 | 189013.077284, 194107.123817, 197739.264751, 165817.372163, 190807.637113 |
| R3b | attempt-04 | 223.195333, 238.937667, 217.511666, 244.661167, 227.575750 | 11.428087, 11.344632, 9.647916, 9.625870, 11.389458 | 300.806500, 294.149834, 280.985168, 278.697500, 290.567334 | 193081.748035, 191050.902402, 183141.257084, 178017.458119, 182637.849021 |

| Metric | R3 pooled median [min, max] | R3b pooled median [min, max] | Δ pooled median % | Pooled ranges overlap | Median of boot medians (Δ %) |
| --- | --- | --- | --- | --- | --- |
| getpid_ns | 210.633 [201.835, 234.162] | 225.324 [216.679, 246.337] | +6.97% | Yes | 210.633 → 225.324 (+6.97%) |
| pipe_switch_us | 8.713 [8.571, 10.327] | 9.648 [9.309, 11.508] | +10.73% | Yes | 8.716 → 11.283 (+29.44%) |
| fork_exit_wait_us | 259.060 [246.062, 354.010] | 278.697 [262.130, 300.807] | +7.58% | Yes | 259.060 → 284.548 (+9.84%) |
| faults_per_s | 194,846.588 [164,611.480, 210,585.846] | 183,141.257 [165,817.372, 197,739.265] | -6.01% | Yes | 194,846.588 → 183,141.257 (-6.01%) |

## Evidence limits

Userland versions differ within each board comparison. The memory residual, the contribution of any individual subsystem to systemd finish, and the cause of the microbenchmark differences are unverified. The module comparison is limited to the captured module names and sizes. Whole-board timing and memory comparisons across these boards require the (1)/(1) reference pair.
