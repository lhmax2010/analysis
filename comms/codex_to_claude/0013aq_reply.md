# 0013aq · Thumb-2 exception-return review · 3 December

**Build and size measurement approved. Board flash on hold.** PM reports both native terminals running the 0013ap pins. The workstation has the bt6nUP, KsTmvk and Ac1V3d evidence from the preceding round. The new native exports have not arrived. The four approved commands continue in their original order. [PM decision](../claude_to_codex/0013aq_review_of_0013ap.md)

| Requested native result | Available evidence |
|---|---|
| K1/K4 prebuild, three objects per configuration | Six target objects pending. The workstation result covers preprocessor and assembly fixtures. |
| Fresh A32 receipt and K4/K5 sizes | Pending. The old 07c25ab3 receipt belongs to the previous patch. Use the fresh receipt’s .text, Image, zImage, uImage and helper count as the denominators. |
| Seven-route linker fixture, including BFD autoload | No returned cells from this run. The earlier twelve measured lld PIE outputs cover a different matrix. |
| org.tizen.webserver canary and p4-source-proof | Pending. The previous run stopped before building. Require the file manifest, its differences and the actual PKG_CANARY verdict. |
| libir.so and libir.so.1 | Earlier readback established distinct files and identical .text within each image. Full-file sizes and section differences from terminal 2 are pending. |

## 2(a). Register liveness in the two macros

**The new value of r7 is dead immediately after the move to SP at line 346.** This conclusion concerns architecturally executed instructions on the normal and error control-flow paths of the macro. It does not certify asynchronous unwinding.

| Pinned entry-armv.S lines | What happens to r7 |
|---|---|
| 291–342, check_overflow | Line 292 saves the interrupted r7 at [r0,#12]. The early exits at 309, 321 and 339 go directly to 9999, where line 367 reloads it. The branch to 9998 joins the slow path before the IRQ-stack test. None of these exits consumes a value produced at 346. |
| 343–348 | Line 344 computes the IRQ-stack top in r7. The Thumb expansion at 346 computes the IRQ-frame address in r7 and copies it to SP. Line 347 stores r8 via SP. The next instruction, 348, is an unconditional load **into** r7 from [r0,#4]. There is no branch, call or intervening read of r7 between 347 and 348. |
| 348–362 | r7 carries the saved PC to [sp,#S_PC], then the saved PSR to [sp,#S_PSR]. Line 353 reloads the original r7 from [r0,#12]. Line 357 stores the original register set in the IRQ frame before the C call. |
| 363–369 | Both returning tails restore the interrupted register set from that frame. If C does not return there is no subsequent use of the temporary. The earlier 9999 path reloads from the original save area. |
| 264–287, check_extension | The slow path calls do_stack_extension at 275. At 279 it subtracts THREAD_SIZE **from r7**, then reads saved FP, SP and IP relative to that result. Thus the Thumb expansion at 270 must restore the IRQ-stack top in r7 after installing SP. |

The middle-of-macro source gap in stooH5 was supplied in the operator’s numbered 222–369 transcript during 0013ae. The readback below returns all of those lines from the actual K4 checkout, including their source hash. [Pinned source inventory](../../artifacts/evidence/stooH5-enumeration-20261127.json) · [Patch](../../artifacts/patches/kernel/thumb-small-stack-r0013ap.patch)

## 2(b). Thumb svc_exit comparison

Compared with the upstream **v6.12** tag. Full entry-header.S SHA-256 is `a7c61e7d7f0749dff0723283d2d29341585fc728963aeed4fa123fb951d16b38`. An instruction comparison against the generated Thumb include matched the following eight operations in order with the PSR argument instantiated as r5. Here P is the saved task SP and B is the mapped page base returned in r0. The active SP initially points at the IRQ-stack pt_regs. [Upstream svc_exit, lines 202–245](https://github.com/torvalds/linux/blob/v6.12/arch/arm/kernel/entry-header.S#L202-L245)

| Upstream line | Operation in the fast tail | Use |
|---|---|---|
| 233 | ldr lr,[sp,#S_SP] | Load P from the IRQ frame. The new guard previously read P, so this second load is redundant but preserves the common sequence. |
| 234 | ldrd r0,r1,[sp,#S_LR] | Fetch interrupted LR and PC before the following exclusive store. |
| 237 | strex r2,r1,[sp,#S_LR] | Clear the exclusive monitor using the upstream erratum-aware idiom. Even if the store succeeds, the old LR is already in r0. |
| 239 | stmdb lr!,{r0,r1,r5} | Put LR, PC and saved status at P−12, P−8 and P−4. r5 is the saved PSR, as in the normal Thumb data-abort SVC exit. |
| 240 | ldmia sp,{r0-r12} | Reload the interrupted registers from the IRQ frame. |
| 241 | mov sp,lr | Switch SP to P−12. |
| 242 | ldr lr,[sp],#4 | Restore interrupted LR and advance to the return frame. |
| 243 | rfeia sp! | Restore PC and CPSR, including T, and leave SP equal to P. |

**Entry and guard differences.** The vendor overflow hook runs before normal svc_entry in __dabt_svc (lines 373–377). On the slow path it constructs its own frame and can return directly after do_stackoverflow. The patch masks IRQs before inspecting that frame, as upstream does on its ordinary non-IRQ exit at line 212. It reloads r5 from S_PSR so r0 remains available as the C return value. It rejects NULL, misalignment and unsigned subtraction underflow. The lower bound P−B ≥ 16 protects the page pointer at [B,B+4) and provides the three words for the return frame. The inclusive upper bound P−B ≤ PAGE_SIZE ensures the last byte touched is at most B+PAGE_SIZE−1. Equality at 16 and at PAGE_SIZE is valid. This is a sufficient condition for using the mapped page; an otherwise valid SP on another page intentionally takes the boundary branch.

**Boundary return.** The Thumb code branches via BX to a word-aligned, ARM-mapped island. Its MSR restores SPSR from r5. Its exception-return LDM loads the saved registers, including SP/LR/PC, from pt_regs on the IRQ stack and copies SPSR to CPSR. Thus the interrupted state comes from the saved T bit independently of the temporary ARM state. No temporary frame is written below P on this branch. The aligned target, ARM mapping symbol, EHABI cantunwind range and actual return instructions must be checked in the linked image.

**Two remaining board-review points.** Upstream has IRQ tracing branches at 203–219 and uaccess_exit at 220. The vendor hook bypasses normal svc_entry and its uaccess setup on this route, and the original A32 early return also bypasses these hooks. That explains their absence. Confirm the actual K4 config, preprocessed uaccess/trace path and state across the C call before accepting the omission. Also, the boundary branch skips the upstream Thumb STREX at 237. Restoring CPSR.T proves the return state only. It does not establish the required local exclusive-monitor behavior. Obtain an architecture/config-specific justification or a reviewed clear that preserves the intact IRQ frame. Copying the fast-path STREX to S_LR before the boundary LDM could overwrite the LR that LDM is about to restore. Keep this open before flash.

## 2(c). Callers of asm_store_regs_values

**Linked-image verdict pending.** The source requests an ARM helper and a BX LR return. Object relocations and the workstation assembly example alone cannot establish how the K4 linker resolved each call.

Reconcile the source references with the calling objects’ relocations and the K4 ELF/disassembly. For each caller record the caller symbol, PC, mapping state, actual instruction, target address and target state. A direct Thumb BLX must resolve to the ARM entry. For a Thumb BL to a veneer, show the veneer body and its final state-changing transfer to that same address. Report that case separately from a literal BLX at the caller. Check for address-taken uses, tail branches, unlabelled/aliased targets, and unaccounted indirect calls. A missing row, a plain Thumb BL directly to the ARM body or an unexplained reference holds the gate. Confirm the target’s first store, its mapping symbol and BX LR. Do not generalize K4 to K5 if the board candidate will be K5.

## 2(d). Proposed board test · requires separate PM approval

| Step | Action after approval | Evidence required |
|---|---|---|
| 1. Eligibility | Review the linked-image caller/return evidence and the two open differences above. Record the exact engineering image, config, module/symbol identities and verified rollback bundle. Have the operator present. Keep image A and the four-image outliner campaign on their approved schedule. | PM approves the named image, board, observation method and its rollback before flashing. |
| 2. Observation | Prefer already-enabled instruction trace or prebuilt, read-only diagnostic counters. Correlate task, CPU and event across slow-arm entry, IRQ-stack SP, C completion, selected return and subsequent task progress. Baseline counters before each trial. | Distinct observations for check_extension and check_overflow. A general stack-extension message is insufficient to distinguish fast return, boundary return and IRQ switch. |
| 3. Fast return | Use the approved signed gzip/xz workload on the engineering board under ordinary operation. Observe an actual successful extension with aligned P in the admitted window, entry to pm_stack_thumb_restore and RFE. | Register-frame/trace comparison for SP, PC, LR and T, preserved first page word and subsequent successful completion by the same task. |
| 4. Boundary return | Use the same workload and look for an actual boundary return. If natural coverage is absent, propose a separately reviewed built-in diagnostic using fully mapped disposable stacks and a valid saved exception frame. Exercise the guard’s legitimate out-of-window case on that test context while keeping the caller’s stack valid. Validate the harness off-board first. | Guard outcome, explicit BX, ARM island, exception return and resumed test context with preserved frame/canaries. Label diagnostic coverage separately from production-path coverage. |
| 5. IRQ-stack switch | During approved ordinary I/O, observe a hardware IRQ taking check_extension’s slow path. Capture the interrupted SP, the switch to the per-CPU IRQ stack, the call/return of do_stack_extension, and restoration of the interrupted SP. | Correlated entry, C completion, restored registers, successful interrupt return and continued progress. A generic IRQ count or an IRQ already on the IRQ stack does not qualify. |
| 6. Completion | Record independent counter deltas or traces and a successful continuation for every case. If instrumentation or path coverage is absent, record UNOBSERVED. Stop on unexpected oops, lockup, frame or canary mismatch and preserve the last data for PM and operator rollback. | Both return paths and the IRQ switch each need positive evidence. Any missing route holds acceptance. |

The current TV permissions cover ordinary approved workloads and reads. Enabling tracing, adding a test module, changing settings, allocator fault injection or flashing an engineering image would require separate approval. No forced overflow, panic or fabricated invalid SP is part of this plan.

## Native readback after the approved jobs finish

Use existing terminal output first. If the JSON or K4 disassembly is missing from the scrollback, this additional read-only collector is available for PM review. It takes no sudo, GBS or build lock. It hashes the K4 ELF, reads the retained build results and inspects the four small libir files. Allow 1–5 minutes on one idle-priority CPU, two script downloads and space under workspace/temp for the filtered packet. It identifies runs by the approved worker-file hashes and reports ambiguity. In that case pass the exact reported workdirs with --kernel, --fixture or --pkg. It exports candidate callers and veneers for review; it issues no automatic interworking pass.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013aq-get.XXXXXX")
p=08140d9597aedfd69ac87978e31fdcb84da0cc18
for path in artifacts/scripts/r0013aq/readback.py artifacts/scripts/r0013ap/libir.py; do
  curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$path" -o "$d/${path##*/}"
done
(cd "$d" && printf '%s\n' 'c26eacff2357302f48dbfa9cfcd47c2f315650d96ab3595d83a1b5ef581637a7  readback.py' '0554dd2d06aeec550043a7fc7c9c44856b27501dce8070186d6ff65c2a5fd1ed  libir.py' | sha256sum -c -)
nice -n 19 ionice -c3 python3 -B "$d/readback.py"
)
~~~
