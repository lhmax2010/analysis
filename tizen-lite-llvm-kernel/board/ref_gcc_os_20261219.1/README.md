# Reference: GCC -Os image 20261219.1 on board 192.168.108.26 (copied from lhmax2010/VD_GCC_Os_Checking r88..r88h)

Collected 12-21 by the GCC -Os line (other Claude session and its Codex). Copied here read-only so the LLVM-kernel
line's Codex can compare without access to that repo. Cores (*.gz) and large .cs files were not copied.
- r88: image identity, display, dead-lock check, dmesg, symbols, kernel modules (351 .ko, vermagic 14565580), failed units, crash
- r88b: load (O2 vs Os), crash list, kzram, failed units, browser
- r88c: USB crash files (account-extra-service, tvs-daemon PipelineTV, both SIGABRT), memory samples
- r88d..r88f: dlog, follow-ups; r88h: cynara 0.27.1 preflight
Summary from the GCC line (PM_STATE section 20): display OK, no smart-deadlock records, tvs-daemon/settings-service NRestarts 0;
kernel /proc/version = clang 20.0.0git (HQ llvm-mlgo-compiler, BUILD.hooks.sh clang-mlgo) + GNU ld 2.43, modules GCC 14.2.
