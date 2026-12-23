# 0016b · Image 20261222.3, board .26

## HID · Read before Part D

**The exporter is `usbhid.ko`. The consumer failed before the provider loaded.** `/proc/kallsyms` was absent even as root. The installed module index maps `symbol:hid_is_usb` to `usbhid`. The provider ELF contains both the global function and `__ksymtab_hid_is_usb`. The consumer has an undefined reference and modinfo lists `usbhid` as its dependency.

| Evidence | Observation |
|---|---|
| LLVM 39fec379, same s99 boot | `hid_samsung` init 4.068596 s, `Unknown symbol hid_is_usb (err -2)` at 4.068810 s. `usbhid` init 4.294973 s, **226.163 ms later**, registered at 4.296239 s. |
| LLVM at 1,683 s | `lsmod` contains usbhid with hid_sony and hid_logitech_hidpp. **hid_samsung absent**, also absent from /sys/module. No successful later load evident. Both s99 modules still loaded. |
| GCC reference 20261219.1 | **No matching error** in 76 files. Zero hits for either requested identifier. Two hyphenated hid-samsung.ko paths in the file inventory. r88 lists usbhid with the same two consumers and no hid_samsung. Retained dmesg begins at 86.341826 s, so the GCC boot-time cause is unverified. |

[Reference search and ELF evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/HID-comparison.txt) · [Live checks](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/HID-live.txt) · [GCC r88 modules](../../tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/r88/04_kernel_modules.txt). No load, unload, reboot or setting changes. SDB returned to UID 5001. SDK mode remained 1.
