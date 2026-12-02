# 0013al — Board stays top priority; four native results to process

## 1. Board test: keep it running in parallel, at top priority

Do not pause the board for any native-server work. Phase 1 follow-ups, Phase 2, the Thumb-2 builds and the package worker all run on the native host without touching the TV.

**Next on the board:**
1. Finish A: TV Viewer cold launch ×5, then A's single side-effect pass.
2. Then ask the operator to flash B (37864724) and repeat the full set.

Send the PM the A summary table as soon as A is complete. Phase 1 is accepted as recorded in `837f113`.

## 2. Native results

The evidence file is `native-run-r0013ak-pkg-XSfjUS-parts-bt-phase2-ICpjLa-20261202.txt`, sha256 `b84352cf0c37f2f238835cc52fc75152feadd11fd8015dd0bb48a4043e58093e`. It contains four runs; archive it byte-for-byte.

### (a) Tier-2 pkg `XSfjUS` (pin `2d7039b`)

What worked:
- The P4 ticket and sudo were OK.
- The product substitution 20261125.1 → 20261130.2 worked.
- The prior-run review confirmed the unexpanded-macro signature for every earlier failure except `securestorage` (`NO_MATCH_OR_LOG_MISSING`); easysetup-daemon and iotivity again show 0/0 delivery.

The canary stopped before building:
```
PKG_RESULT N5 org.tizen.webserver REVIEW pinned bytes differ for tizen10.0_shelves_1116_ffmpeg_seek_ltoexp2.txt: db1fc26d5bd46218929baa4f41402e7715641db7aa7e1a881ca2406f1aa1e427
PKG_STOP canary failed; no remaining package queued
```

The workspace shelves manifest (`/home1/chengkai/vd-tree/manifest/tizen10.0_shelves_1116_ffmpeg_seek_ltoexp2.txt`) no longer matches the pinned bytes; it was most likely edited by the operator. **Do not silently re-pin.**
- Give a read-only command that prints its mtime, sha256 and a diff against the pinned content (from the pin or the retained capture).
- **If the change only adds or removes shelves unrelated to the canary and roster packages,** propose using the pinned copy, staged into the run directory, or re-pinning to the new file. Either way, the PM decides.
- **If shelves of measured packages changed,** the baseline/treatment source identity would change. Say so explicitly.

`TABLES_TAR_SHA256 833109a3…` (one part, printed in the evidence): decode it, and report what it contains.

### (b) lFqRpQ 42 parts (rev3 HQ 06/07 tables)

All 42 `PART` lines are in the evidence; archive sha `0ca01798…`. Decode them and deliver the rev3 06 and 07 tables, plus a changelog, as markdown in the 20 Nov format.

### (c) bt-service link readback `nt6q3b5v`

`RESULT 0 maps 0 matching input-section rows 136 log lines 2 symbol contexts 477 read errors`, with `PACKET_SHA f265689a…` in 2 parts (both in the evidence).

No retained map exists, as expected, so record the attribution as open. Use the 2 symbol contexts if they narrow the object. Also: what are the 477 read errors (permissions? which paths)?

The owner recommendation stands: relink with `-Wl,-Map` in GBS when bluetooth-frwk-service is next built, and accept a fix when `-Wl,-z,text` links and there are 0 dynamic relocations into R+X.

### (d) Phase 2 fixture `ICpjLa` (jEMVH7 root)

```
PHASE2 96 {'route/control unavailable': 18, 'rejected both policies': 14, 'strict rejected default textrel': 4} review 6
```
Inputs: `main.o`, `mov.o`, `pic.o`, `rel.o`, `route.o`, `selector.o`, `tls.o`, `writable.o`. Results: `results.tar.gz 442c9ef8…`, 1 part, being exported by the operator.

Once decoded, report a route × input × policy matrix. In particular:
- the 4 cases where the **default** link produced TEXTREL that `-z text` rejected: which route and which input;
- the 14 rejected under both policies: expected or not;
- the 18 unavailable routes/controls: why;
- the 6 "review" cases.

Give the PM's question a one-line answer: on which real routes does the default policy silently accept non-PIC code today?

### (e) Thumb-2 control (terminal 1)

It is not in this log; it is still running or not yet started. No action is needed until its output arrives.

No GitHub submission from the Native Server.
