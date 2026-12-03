#### Addendum 2 for Codex

Attach `native-run-r0013ao-pkg-bt6nUP-20261203.txt`. Send it with the other two messages, in one message if they haven't gone yet.

> **Addendum 2: pkg at 78796ec (pm0013-pkg.bt6nUP) stopped at the new source gate.** Archive the attachment byte-for-byte, SHA-256 `ec2e76f99cd9f885950b309ce64d5b4c32c26108086524e3e7aa22e033cff888`. It includes TABLES_TAR_SHA256 08217b70…, a 1-part zlib packet.
>
> **1. What happened.**
>
> - SHELVES_VERIFIED passed again: c89e2317…, excluded CL 14337558, owner libdeflate.
> - PKG_PLAN: 104 packages, canary org.tizen.webserver.
> - SAMPLE_SOURCE_PIN is `//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/CONNECTIVITY/Web-server/webserver#14131900`, SRPM sha 21e93b9f…, SAMPLE_SHELF_APPLIED 14452802 (2 files).
> - Then `PKG_STOP SOURCE_EQUIV_REQUIRED … official: org.tizen.webserver-0.4-1.src.rpm unavailable`. All 8 source layouts under the 20261130.2 product returned 404, and the armv7l and x86_64 binary repos have no matching source RPM.
> - Nothing was built. The gate stopped correctly, but its reference doesn't exist in PRV QB products.
>
> **2. Required change: use P4 as the source-equivalence reference.** That's where the worker actually stages source from.
>
> - For the pinned depot path at its revision, plus each applied shelf, run `p4 fstat -Ol` to get depotFile, digest (MD5), fileSize and headType. For shelved files use `@=CL`.
> - Build the expected file set from it: decode the P4 escapes (%40 %23 %2A %25) exactly once and map the depot path to the staged path.
> - Require an exact match against the staged tree on name, size and MD5. Report any missing, extra or changed file, with symlinks and executable bits recorded by headType.
> - If a retained Official SRPM is available (qb-evidence or cache, matching 21e93b9f…), use it as a second, independent check. It must not be mandatory.
> - Prove it on a regression: the gate must reject a `%40`-named staged file and pass the corrected tree.
>
> **3. Re-pin pkg for PM review.** Keep the same manifest receipt, P4 ticket, sudo keepalive, wrapper-transparency probe and single worker rules. The product URL expires soon. The operator is remaking the 4 QBs on the same base (Official 20261113.1, same base CL and shelve CL), so allow PRODUCT_URL to be swapped to the new Official product, validated by product.py.
>
> **4. Pending from the operator:** the terminal 1 fixture output (1b5dd4c), if it ran before pkg, and the 5 DETAILS pages from read KsTmvk.
>
> No GitHub submission from the Native Server.
