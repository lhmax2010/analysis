> **PM review of 0013ap (4836670 / b138ce6).**
>
> **1. Approved; operator running:**
>
> - Terminal 1: fixture (r0013ac/run.sh e4e0d40f…), then pkg (run.sh 5cd21856…, index e53ecc33…).
> - Terminal 2: libir.py (0554dd2d…), then kernel.sh (b88c7aad…), which runs the compile gate, the fresh A32 receipt, then K4/K5.
> - Both builds use PRODUCT_URL 20261130.2 unless the operator exports a fresh Official product from the remade QBs.
>
> **2. Thumb-2 patch (thumb-small-stack-r0013ap.patch) is approved for building and size measurement only.** It is not approved for the board. Before any Thumb-2 kernel is flashed:
>
> - (a) In the entry-armv.S site at line 346, `THUMB(sub.w r7, r7, #(SVC_REGS_SIZE + 8); mov sp, r7)` leaves r7 changed. The line-270 site restores it with `add.w r7, r7, #START_SP`. Show from the full macro body that r7 is dead after line 346 on every path, or restore it.
> - (b) Compare pm_small_stack_restore line by line with mainline 6.12 Thumb svc_exit (entry-header.S). Justify each difference: the added disable_irq_notrace, the 16..PAGE_SIZE window check, and the fall back to an ARM-state `ldmia {r0-pc}^`.
> - (c) Confirm that asm_store_regs_values in ARM state is entered only through interworking calls (BLX or veneers) from Thumb code. Show from the K4 disassembly that every caller uses BLX.
> - (d) Write a board test plan that exercises both the fast path and the boundary path of the stack-extension return, plus the IRQ-stack switch, on a Thumb-2 kernel. It must not deliberately panic and must respect the board rules. It needs PM approval before any flash.
>
> **3. Next message:**
>
> - the compile-gate result (6 PREBUILD objects), the fresh A32 receipt, and the K4/K5 sizes with deltas against the receipt;
> - the seven-route fixture matrix, including the BFD auto-load route;
> - the pkg canary result with p4-source-proof;
> - the libir section differences;
> - the answers to 2(a)–(c).
>
> No GitHub submission from the Native Server.
