# Tizen Lite KantSU2e PERF crash triage

Board 192.168.108.26:26101. USB crash filenames identify release 20261222.3. Board identity output is in image_info.txt.
Kernel compiler: **clang**. Loaded modules: **78**.

Compiler flags from /proc/config.gz:
- not available

Module ABI messages:
- No matching lines in the captured output.

| Process (PID) | Signal or exception | Top 3 frames | Native library | Package | Library compiler (.comment) | USB file |
|---|---|---|---|---|---|---|
| team-launcher (547) | SIGABRT (6) | libc-2.40.so+0xb2820 (PC 0xb5ffe820, mapped file offset from core) | /usr/lib/libc-2.40.so | glibc-2.40-0.armv7l | GCC: (Tizen GCC 14.2.0 20240801 2.6) 14.2.0 / GCC: (Tizen GCC 14.2.0 20240801 2.5) 14.2.0 | Coredump.TA_native-home(team-launcher).547.__TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261222.3__T-KSU2EJAKUC-0101_perf.gz |
| DN_ng.tv.wizard (494) | System.MissingMethodException | at CSServiceProvider.SrcView.NListVBridge.OnCreateItemView(String viewType)<br>at Tizen.TV.FLUX.Component.Extension.NListBridge.OnCreateItemComponent(String viewType) in /home/abuild/rpmbuild/BUILD/csapi-tv-flux-component-extension-10.1.0.4/Tizen.TV.FLUX.Component.Extension/src/NList/NListBridge.cs:line 1012<br>at Tizen.TV.FLUX.Component.Extension.ScrollableBase.GetComponent(String type) in /home/abuild/rpmbuild/BUILD/csapi-tv-flux-component-extension-10.1.0.4/Tizen.TV.FLUX.Component.Extension/src/Pattern/ScrollableBase/ScrollableBase.BindManagement.cs:line 132 | not applicable (managed stack) | not available | not available | Exception__com.samsung.tv.wizard__DN_ng.tv.wizard__494__1__6BB3ED.A9E.184Proxy__TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261222.3__T-KSU2EJAKUC-0101__0.log |
| home-mainhub (719) | SIGABRT (6) | libc-2.40.so+0xe1458 (PC 0xb58f0458, mapped file offset from core) | /usr/lib/libc-2.40.so | glibc-2.40-0.armv7l | GCC: (Tizen GCC 14.2.0 20240801 2.6) 14.2.0 / GCC: (Tizen GCC 14.2.0 20240801 2.5) 14.2.0 | TEMP_Coredump.home-mainhub.719.__TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261222.3__T-KSU2EJAKUC-0101_perf.gz |

The per-process reports identify core-derived fields. Native reports without a recorded backtrace include a mapped fault PC where available.

### Collection coverage
- usb listing: complete.
- internal listing: all three requested paths unavailable on the board.
- TEMP_Coredump.home-mainhub.719.__TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261222.3__T-KSU2EJAKUC-0101_perf.gz: Compressed file ended before the end-of-stream marker was reached. Partial output kept locally.
