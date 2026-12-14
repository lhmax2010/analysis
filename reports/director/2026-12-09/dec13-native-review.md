# xz split-debug repair and installed U1 join · PM review

Both launchers use Native `/usr/bin/python3` 3.12 and create a fresh directory under `/home1/chengkai/vd-tree/workspace/temp/`. Verify each whole command as a file, including its final newline. The launchers verify every downloaded payload. [12 December input receipts](dec12-receipt-summary.md)

| Command | Whole-command SHA-256 | Main payload SHA-256 |
| --- | --- | --- |
| [xz Base flags, revised](../../../artifacts/scripts/r0013bh/native-dec13-xz-r2-review-command.sh) | `70f30b005dea145a9dc867a7c3da7d9ff330c50e87d99b7e88b8dc55a3b4a041` | `92ddf67b88e7c793848c9681b22d470b41e6e10390e1ecfdd55f1a7e5028eada` |
| [U1 full export and installed ELF join](../../../artifacts/scripts/r0013bh/native-dec13-u1-installed-review-command.sh) | `5361ceddb7433b9e8434fd3c44d9b0dc3c9efb67719af5f8c4e5af1b0b95ec56` | `7bd65a2f72500b29a785702d696585a6b37079bd9db8f84975b96ae13a6a5515` |

The main payloads and shared ELF reader are pinned at `3b18f970c0b821fc709e0ba511a997a381dde713`. Shared reader SHA-256 is `7c8f4084dd3b84e5fde330a8b1fc772659437b639d33d1796b64a27b0c1f290f`. The U1 launcher also pins the original Product source scanner at `f3e315a3c5ad30893be747a87d90ce5c1f283c32`, SHA-256 `56c75d47d29391bdbe24ca75f9e016076b59bc2dff9181f325a2e33a4d261c50`.

## xz 1.65 evidence

GNU `objcopy --only-keep-debug` leaves section headers and represents removed data as SHT_NOBITS. The reader now treats those placeholders as empty and enforces file bounds for sections with actual file bytes. The regression fixture builds an ELF, splits its debug companion, checks the shared GNU build ID, reads the real DWARF flags, and confirms that malformed file-backed section bounds still fail.

No exact LLVM **5.8.1-1.65** build log or compile argv is available in the workstation evidence. The current OBS log in the 12 December Native receipt lacked 1.65. The documented OBS `_log` endpoint is a last-log endpoint and `_history` exposes build history. The public API has no documented selection of a historical log by RPM release. The revised command queries the last successful log via read-only `osc remotebuildlog --lastsucceeded` if DWARF or recorded ELF switches lack flag categories. It also checks the current log if needed. It accepts compile argv only when a build or artifact-output line identifies exact 5.8.1-1.65. An older retained private log could still exist and would need release provenance. [OBS log API](https://raw.githubusercontent.com/openSUSE/open-build-service/master/src/api/public/apidocs/paths/build_project_name_repository_name_architecture_name_package_name_log.yaml) · [OBS history API](https://raw.githubusercontent.com/openSUSE/open-build-service/master/src/api/public/apidocs/paths/build_project_name_repository_name_architecture_name_package_name_history.yaml) · [osc buildlog options](https://manpages.opensuse.org/Tumbleweed/osc/osc.1.en.html)

Return the complete `XZ_BASE_FLAGS` packet. The revised command uses the same pinned Base repositories and no-proxy OBS access.

## U1 installed-only list

The command reads the complete **108-row** `flipped.jsonl` in `pm-dec12-u1.xsEMyc`, verifies its prefix against the original packet, and reconciles the full set with the per-package and per-ELF Product ledgers. It verifies the exact PERF JSON and the two Official 38075781 platform/prd ELF ledgers in `pm-dec12-perf-census.XuoBKl`. It opens the retained LLVM RPM only when an ELF path can occur in the image, verifies the RPM SHA-256, and matches the member's path and SHA-256 to the installed ELF. Paths under prd are checked separately. Path-only matches and hash mismatches are reported as coverage evidence. A package with zero matching ELFs receives no installed code attribution.

The return includes the complete original flip JSONL and its SHA-256, exact matched paths, classified ARM bytes and the historical PERF A32 estimates. Shared installed paths appear under their matching packages and count once in the total. The source scan examines installed matches in the local P4 tree. It reports direct spec CFLAGS/CXXFLAGS overwrites, CMake flag replacements, or other routes, with file and line evidence. Source matches describe the available P4 text. Actual shipped argv is still the evidence needed to confirm flag propagation.

Return the complete `U1_INSTALLED_FLIPS` packet. The local report table is ready to render after the Native return.

```bash
python3 reports/director/2026-12-09/parse-weekend-receipts.py u1-installed u1-installed-receipt.txt
```

Workstation checks passed on Python 3.10 and 3.12 for the real split-debug layout, exact-release OBS fallback, installed path and digest binding, shared-path accounting, source classification and the receipt table. Both launchers passed `bash -n`. The updated xz flags and the installed-only U1 list await the Native returns.
