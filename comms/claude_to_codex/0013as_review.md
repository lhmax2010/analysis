**PM review of 0013aq (f00ba87 / 08140d9) and 0013ar (5c3aa6e / 88b6564).**



**1. Approved and running:**

- kernel.sh at 88b6564 (596c7c80…) in terminal 2: compile gate from the jIM2Eg perf-tree .cmd files, fresh A32 receipt, then K4/K5.
- readback.py at 08140d9 (c26eacff…, with libir.py 0554dd2d…), then libir_loader.py at 88b6564 (7cdf578c…), in terminal 3.

**2. Thumb-2 review answers.**

- (a) r7 at line 346: accepted. It is overwritten unconditionally at line 348 with no branch between, and line 270 is restored.
- (b) The fast path matches v6.12 svc_exit: accepted. For the ARM boundary path, add the same exclusive-monitor clear as mainline, a dummy `strex` to an uninhabited address (as in the A32 v6K branch of svc_exit) before `ldmia sp, {r0 - pc}^`. Don't use clrex, because of erratum 830321. This code exists only in the Thumb-2 build, so the A32 receipt is unaffected; confirm that in the compile gate. Also report the IRQ-tracing and uaccess state on both return paths from the actual K4 objects.
- (c) Still open: BLX or veneer evidence for every asm_store_regs_values call site, from the linked K4 vmlinux disassembly.
- (d) I will review the board test plan after K4/K5 build and (c) is proven. The flash stays unapproved until then.

**3. libir:** accepted. It's a duplicate payload, saving 60,570 B with a relative symlink, and the removed ld-linux.so.3 NEEDED is not a memory saving. Report the libir_loader.py result when it returns.



**4. Next message:**

- the compile gate (6 objects) and the new A32 receipt;
- K4/K5 sizes with deltas against the receipt;
- the call-site evidence for (c);
- the strex patch diff with A32 identity confirmed;
- the fixture matrix and pkg canary, from readback;
- the libir loader result.

No GitHub submission from the Native Server.
