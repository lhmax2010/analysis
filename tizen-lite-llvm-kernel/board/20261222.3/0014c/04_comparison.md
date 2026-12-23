# 4 · Diagnosis and 20261219.1 comparison

**The installed USB HyperUART route on .26 is disabled by its current settings.** The selector is ASCII 0. With this input, the shipped USB network driver uses `huart1%d`, and the ASIX adapter registered as `huart10`. The installed scripts and add rule require `huart0`, which is absent. Independently, SDK mode 1 makes the startup script return before configuring HyperUART. These observations explain why the scripted route is unavailable. They do not establish why the selector is 0 or whether an operator action attempted to change it.

| Check | LLVM 20261222.3 on .26 | GCC −Os 20261219.1 on .26 |
| --- | --- | --- |
| Debug thread | PID 278 in D, scheduling counters advance. The previous three 0014 boots also recorded D. | PID 288 in D with 7 s CPU time after 1:17:11. No corresponding stack or context-switch series. |
| Driver presence | asix, usbnet, ax88179_178a and ndp_preinit all loaded. | Same four loaded, same reported vermagic `14565580, perf SMP preempt mod_unload ARMv7 p2v8`. Binary identity unverified. |
| USB network | AX88772A registered as huart10 at uptime 20126.61 s, down. | The network snapshot lists lo, eth0, wlan0 and p2p0. No huart interface is listed. Dongle presence and timing are unknown. |
| Packages and settings | Empty HyperUART RPM 1.0-1. USB package 2.0-1 owns scripts. Selector 0, mode 1. | No retained HyperUART or USB package VCS, selector or mode receipt. |
| Factory and SDB processes | TIFSDaemon PID 759 and sdbd PID 1136 before the diagnostic restart. | TIFSDaemon PID 731 and sdbd PID 3096 in the retained process snapshots. No open-TTY inventory or Factory-selection receipt. |
| Failure evidence | The required huart0 path returned ENOENT. ASIX registration succeeded. | No corresponding opening test, registration trace or recorded HyperUART error. Success and failure are both unverified. |

The D-state observation is shared. The GCC capture lacks a matched adapter and configuration test, so it cannot establish an LLVM regression. There is no demonstrated reason to change a kernel or module shelf or advance a package CL on this evidence.

## Owner and proposed correction

Route the observed condition to the product's factory/developer configuration owner and the `vdlinux-usb-modules` maintainer. The user identified the Visual TMT workflow and Factory selector 1. Confirm whether that selection persists in the factory UI. For USB HyperUART, the supported configuration must provide the intended enabled selector and compatible SDK mode before adapter registration. With operator approval in a separate test, verify that the supported workflow persists the selection across a fresh probe and produces `huart0`, a configured address and a successful connection. A selector that reverts to 0 would direct investigation to the configuration writer or persistence path. The selector and mode were left as observed. The operator's PC error and the outcome on 20261219.1 are pending.

[Current startup](01_path.md) · [Current probe and thread](02_driver.md) · [Read-only error](03_open.md) · [GCC −Os thread](../../ref_gcc_os_20261219.1/r88b/01_load_os.txt#L148) · [GCC modules](../../ref_gcc_os_20261219.1/r88/04_kernel_modules.txt#L42) · [GCC vermagic](../../ref_gcc_os_20261219.1/r88/04_ko_vermagic_all.txt#L66) · [GCC network](../../ref_gcc_os_20261219.1/r88/08_net.txt) · [GCC kernel log](../../ref_gcc_os_20261219.1/r88/02_dmesg_full.txt)


## Visual TMT evidence on 1219.1

The archived process snapshots show both daemons. The network capture lists only lo, eth0, wlan0 and p2p0. Neither the running processes nor the module list establishes that a PC used Visual TMT. The archived evidence lacks the equivalent menu screenshot, HyperUART key and file readback, developer mode, ASIX registration with that selector, TTY descriptor snapshot and Visual TMT session result. There is no matched test to compare the effective settings. The [updated diagnosis](05_visual_tmt.md) applies to the observed 20261222.3 configuration.

[GCC Factory and SDB process excerpts](05_reference.txt)
