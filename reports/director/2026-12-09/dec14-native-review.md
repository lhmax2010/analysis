# 14 December follow-up commands · PM review

Both launchers run on Native `/usr/bin/python3` 3.12 and write their evidence under a fresh directory in `/home1/chengkai/vd-tree/workspace/temp/`. Verify each full command file, including its final newline. Each launcher verifies its downloaded payloads. [14 December input receipts](dec14-receipt-summary.md)

| Command | Whole-command SHA-256 | Main payload SHA-256 |
| --- | --- | --- |
| [U1 installed ELF provider search](../../../artifacts/scripts/r0013bh/native-dec14-u1-providers-review-command.sh) | `866265b392e9db9f06351b39f4686afc29e248942f210cbd367962c8c6d3e1d3` | `dec4aff9b87d9cf9a569e590f26e36f67e979b006af0bdd72f070407abfd2598` |
| [Shipped xz 1.65 OBS source and flags](../../../artifacts/scripts/r0013bh/native-dec14-xz-source-review-command.sh) | `65abf07cabe0cca05e15434f78606ad4cae475d96db12191528fa7e3a32f30a8` | `7086a3f46e9a30da460f20596d50d509d26c00e65b75e7a03e5460a00996ef9c` |

The main payloads and updated join helper are pinned at `65f20d6f1ae8c1949372f6eecbdd4690e1ba32cf`. The launchers also pin the historical classifiers and ELF/RPM readers by full commit and digest.

## U1 image bytes and Product providers

The command checks the original 108 flips, the prior installed join, and both PERF ledgers for Official 38075781. It rebuilds the full intersection of expected RPM member paths with image-side paths, including prd, and confirms that each package's candidate count matches the earlier join. That restores all candidate paths omitted from the compact mismatch examples. Installed mode, executable bytes, and A32 estimated bytes come from the PERF ledger. The totals count each image path once.

The Native job verifies the Official mirror's retained list SHA-256 and byte-checks each of its **5,880 RPMs** against the retained digest. It hashes every regular ELF payload member, including ELFs in TPK/WGT/ZIP members. Provider matching is by exact ELF SHA-256 across all packages and member names. It reports every matching NEVRA and member path. The provider breakdown distinguishes one of the flipped packages, a different package, multiple possible packages, and no provider in this repo. A complete negative result requires all 5,880 RPMs to be read. An image hash shared across RPMs can identify candidate providers. The image's installation transaction would be needed to select one owner from identical payloads.

Use one low-priority serial job. The command reads the retained mirror locally and may spool one embedded archive at a time in its fresh directory. It uses no board or private repository connection for the provider scan. Its packet contains the per-path table, totals by image mode, total in-image A32 estimate and provider breakdown. Return `U1_IMAGE_PROVIDERS_BEGIN`, all numbered parts, and `U1_IMAGE_PROVIDERS_END`.

## xz release binding and historical flag inputs

The command verifies the last xz receipt, re-reads the exact shipped **5.8.1-1.65** xz and liblzma RPM headers, and combines their `DISTURL` values with OBS `_history` for `Tizen:10.0:Base:Dev:LLVM / standard / armv7l / xz`. It accepts the exact version-release or OBS split `versrel=5.8.1-1`, `bcnt=65`, and holds conflicting source hashes. It then retrieves the source-revision-bound `xz.spec` with `osc cat -r` and verifies the file MD5 from the revision listing. For project config, it uses the separately versioned project metadata history and the observed build window to select a revision, retrieves it with `osc meta prjconf -r`, and verifies the recorded `_config` MD5. Direct read-only `osc api` GETs provide the same bound file if the CLI presentation differs. [OBS RPM source provenance](https://openbuildservice.org/help/manuals/obs-user-guide/cha-obs-build-process) · [OBS build-history schema](https://raw.githubusercontent.com/openSUSE/open-build-service/master/src/api/public/apidocs/components/schemas/buildhistory.yaml) · [Project configuration](https://openbuildservice.org/help/manuals/obs-user-guide/cha-obs-prjconfig)

The packet includes spec lines for compiler choices, configure, and flags, with condition context. It lists historical armv7l `Optflags` and resolves simple literal macros without executing package or project code. If the config history is unavailable or changes within the observed window, it reports a hold. Project optflags describe the historical root project policy. The build can also inherit settings or override them per compilation unit. The command accepts actual compile argv from the last finished log only when both the source MD5 and the exact shipped runtime output name are present. The prior two flag-bearing GNU C units are reported with their source names if the retained per-unit DWARF agrees with the bound receipt.

All OBS access uses `osc` without proxy variables and API `http://168.219.245.220:80`. Operations are GETs or read-only `osc cat` and `osc meta prjconf`. Return `XZ_165_SOURCE_FLAGS_BEGIN`, all numbered parts, and `XZ_165_SOURCE_FLAGS_END`.

Workstation fixtures passed on Python 3.10 and 3.12 for direct and embedded ELF searches, provider-independent byte counts and incomplete coverage, exact release revision selection, conflicting RPM/OBS hashes, historical config windows, and exact runtime output validation. The archived receipt tables re-render byte-for-byte. Both launcher syntax and payload pins were verified.
