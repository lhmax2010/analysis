# 0013ak — PM review of 0013ac / 0013ad / 0013ae (overdue since 27 Nov), plus one blocker

All launchers and every pinned input were verified at their pins (`5d73141`, `086b246`); every hash matched. A safety scan found:
- no submit or push;
- no deletes outside the approved `r0013e` reclaimer, which is confined to `pm0013-pkg.*` lane roots;
- sudo only for GBS / the attended pkg worker.

## Approved and run (in parallel with the board test)

1. **0013ac Phase 1 + 0013ad B1:** `run.sh` (r0013ac) `both` at `5d73141` (`45f80c62…`). Read-only, no GBS or lock.
2. **0013ae:** `control`, then `thumb`, at `086b246` (`a945cb8a…`), with **`PRODUCT_URL` set to the new Official QB 37864535 product**:
   `http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/` (Base 20261113.1).

   The default 20261125.1 (37777148) is a PRV artifact from 25 Nov and has almost certainly expired. The control's unpatched-K1 rebuild with the substituted product is exactly what separates the product swap from the patch. Expected gate: K1-unpatched = K1-patched (A32 objects identical), and both keep `.text` 8,214,312 / 20,324 helpers.


## Native results so far (evidence: `native-run-r0013ac-both-lFqRpQ-r0013ae-control-AZfTZb-20261202.txt`, sha256 `d6a4d14d32c94b696ed975d64a3b88e1326e0437a69f9d5ac3b009d62b86a545`)

### 0013ac/ad `both` (lFqRpQ) completed

`RESULTS …results.tar.gz 0ca01798… PARTS 42`.

- **GCC 37564293:** `PIC_AUDIT textrel_elfs=1 ro_dyn_relocs=26 tls_le_dso=0 scanned=4684/4684 unknown_owner 136 gaps 0`. Hit owners: `?` ×8, capi-appfw-package-manager, libgomp, capi-base-common, lib-opengl-es-g52-tv, bluetooth-frwk-service.
- **HQ06:** `NO_ELF_OR_ABSENT` remote-management, request-support, smarthub-connection-test; `COVERAGE_GAP` lib-ndp-pq-interface-tv.
- **HQ07:** 480 rows, 0 new; 167 historical rows gone; unknown owner 382; 177 modules.
- The **Official 37777148 `PIC_AUDIT` line** was above the 25-line tail. The operator will fetch it, or read it from the results tarball.

**Question:** the transcript shows GCC `PHASE 37564293 prd dd if=…/updateSU2E/platform.img`. The prd partition was extracted from `platform.img`. Is that intentional (is GCC's prd inside `platform.img`?), or does the prd scan duplicate platform? Prove from the ledger that the scanned `/prd/` paths and hashes reconcile with the census rows for prd. If it's wrong, fix it and re-run GCC only.

**Deliverable:** decode the 42 parts, and give the PM:
- the full GCC vs Official `PIC_AUDIT` comparison;
- per-hit rows: owner, path, relocation type, target segment, and whether it is TEXTREL or a read-only target;
- the rev3 06/07 tables.

### 0013ae `control` (AZfTZb) stopped before any build, at the source cross-reference check

`SOURCE_CALLERS` found:
- `traps.h:59` (the `asmlinkage` prototype);
- `entry-armv.S:362` (`bl do_stackoverflow`, the **only** call site);
- `traps.c:2008` (a kernel-doc comment line);
- `traps.c:2015` (the definition).

The caller proof is satisfied: exactly one call site, in the patched entry code. The check is over-strict, because it rejects the doc-comment line.

**Fix:**
- Allow kernel-doc/comment lines (` * do_stackoverflow`) and the `traps.c` definition line.
- Still require exactly one `bl do_stackoverflow`, and no other code reference, such as an address-taken use or a call from C.
- Record the four lines as evidence.

Return a new pin. The PM will re-run `control` with the same `PRODUCT_URL` (20261130.2). The product override worked: both `ENUM_PROVIDER` lines resolved from 20261130.2.

## Blocked: 0013ad tier-2 package worker (`pkg`)

`pkg.py.txt` takes its product from `config/gbs_vd_llvm_11.16_qb37777148.conf` and its capture: 20261125.1, `b567/19437567`. That artifact is expired or about to be, so dependency resolution will fail.

**Fix:**
- Accept a validated `PRODUCT_URL` override, using the same `product.py` rules as 0013z/0013ae: LLVM QB, Official base 20261113.1, `NEED new LLVM Official QB product URL` on 404.
- Default the override to the 37864535 product above.
- Print `PRODUCT_SUBSTITUTED` and keep the canary-first rule.
- Return a new pin and command for PM review.

Ideally it can run alongside the 0013ae kernel builds: separate locks, and your admission checks protect disk and RAM. Otherwise, queue it immediately after 0013ae.

**Note for every future native command:** PRV QB products expire in about 2–4 days. Any build that needs a product must take `PRODUCT_URL`, and must never assume a capture-era URL is still live.

No GitHub submission from the Native Server.
