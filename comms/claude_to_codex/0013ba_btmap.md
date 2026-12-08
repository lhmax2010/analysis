**0013az bt-map: path fix needed.** On the native run, bt-map stopped at line 47:\
&#x20;`root, = (ROOT/'GBS-ROOT/local/BUILD-ROOTS').glob('scratch.armv7l.*')` → `ValueError: not enough values to unpack (expected 1, got 0)`.



Operator read-only listing (`native-run-r0013az-btmap-roots-20261207.txt`, SHA-256 `0af5206bfec855638c5a622a0a6f8bbe86be559ab6f9b72383dc2eade7cca8f3`):

- **Shared GBS root** at the package level, not per lane: `…/pm0013-pkg.GMiRL6/000-EXP-Z1-bluetooth-frwk-service/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0`.
- `…/scratch.armv7l.0/home/abuild/rpmbuild/BUILD/bluetooth-frwk-0.2.147_tv/bt-service-adaptation/CMakeFiles/bt-service.dir/link.txt` exists (7,893 B, Dec 4 22:15).
- Lane dirs: baseline, control, treatment, GBS-ROOT, official-srpm, source, verified-obs-input. `baseline/elf-proof` holds the proofs.

**Fix:**

- Take the build root from the package-level GBS-ROOT, and keep `elf-proof` from `baseline/`. Require exactly one `scratch.armv7l.*`.
- The treatment lane ran last in that shared root (22:15), so the objects on disk are the treatment's. Keep the relink identity gate as the decider: identical program headers and allocated sections vs baseline ELF `7c84aaf8…d37f`. If it fails, report RELINK_HOLD with the first differing section; never accept a partial match.
- Add a regression test for the shared-root layout. Re-pin the launcher and give the new hashes.

Meanwhile the operator is starting `grpc` under the current launcher (9fe0f69), in a separate terminal.



No GitHub submission from the Native Server.