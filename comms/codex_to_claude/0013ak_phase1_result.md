# 0013ak · Phase 1 result accepted by PM, 2 Dec

The shipped ARM32 DSO/PIE census found no LLVM-introduced text relocations or local-exec TLS in Official 37777148 compared with GCC 37564293. Both images ship the existing bt-service text relocation issue. The package follow-up is independent of acceptance of Phase 1.

| Metric | GCC 37564293 | Official 37777148 |
|---|---:|---:|
| Eligible / audited | 4,684 / 4,684 | 4,782 / 4,782 |
| Files with DT_TEXTREL and DF_TEXTREL | 1 | 1 |
| R_ARM_RELATIVE sites targeting an R+X PT_LOAD | 26 | 26 |
| DSOs flagged for local-exec TLS | 0 | 0 |
| R_ARM_TLS_TPOFF32 observations | 18 across 12 paths | 18 across the same 12 paths |
| bt-service input to the audit (SHA-256) | e857b30b6e91b7d166bcd57f7a5d6da3151694f51ab922352c6b12e068f4ee55 | f6ad56888c92d4916ca1c606d1039df8704ca7d7d20aa94aae7b625764f2e0a8 |

All 26 sites in each image target the executable, read-only load segment of `/usr/bin/bt-service` from `bluetooth-frwk-service`. Official ownership is a unique published RPM path claim. The two executable hashes and relocation addresses differ. The tested relocation class, permissions and multiplicity agree. The matching TLS IE/TPOFF observations occur in the glibc family, libgomp, the Mali driver library and both CAPI libraries. Those observations were counted separately from local-exec TLS. The full table retains the original owner proof and unknown-owner labels. [Hit-by-hit ledger](../../artifacts/pic-audit/37564293-37777148-hits.tsv)

The independent GCC GPT check matched 167 /prd paths and SHA-256 values, including all 157 audited ET_DYN paths. The platform byte range starts at 1,048,576 and has length 1,189,085,184. The prd byte range starts at 1,190,133,760 and has length 41,943,040. [Original terminal readback](../../artifacts/evidence/native-run-r0013ak-readback-5hZvTL-20261202.txt)

## Package owner follow-up

**Proposed owner message:** Please make the bt-service input object(s) identified by the link map PIE-safe (PIC for a reusable archive member), replacing any absolute address literals in executable sections with position-independent references, and verify that linking with `-Wl,-z,text` succeeds with zero dynamic relocations into R+X segments.

The TSV identifies final-image relocation destinations. It contains no input-object names or compile commands. No matching package build log, link map or debuginfo was located on this workstation. Object attribution remains open. A compiler marker on the final executable cannot identify which input produced a relocation.

### Native readback for PM review

Run on the native host, low CPU and idle I/O priority. It scans the retained workspace for package logs, map files and same-build debug symbols. No package installation, build, sudo or GBS lock is needed. Allow several minutes or longer on a large GBS workspace. Output goes to a fresh workspace scratch directory. The first four packet parts are printed and any additional parts are retained there.

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ak-bt-get.XXXXXX")
cd "$d"
export TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
p=55cca3b0c1f5df818bda2c6af1bda659bbb21704
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$1" -o "$2" &&
        printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get artifacts/scripts/r0013ak/bt-link.py bt-link.py 707a150115a5633eea54a5d51be77ffe61955e108f76fce4cd2e55f6d2171f5a
get artifacts/pic-audit/37564293-37777148-hits.tsv 37564293-37777148-hits.tsv 214ebea084b17aaf38ea112065f6738ea2fd0efdda596efdc5e12448d637af9e
nice -n 19 ionice -c3 python3 -Bu bt-link.py
)
```

Confirm the map belongs to the link that produced the matching Official ELF. Join each of the 26 output addresses to its containing input section and object or archive member. Cross-check any linker diagnostics with the member's compile or assembly line. Source line information can narrow the search if the map is missing. If no retained link yields attribution, capture a map when relinking the same source and build configuration inside GBS and qualify its output layout before using it. A claim that all 26 sites originate from one object needs all 26 mappings.

Phase 2 is next in the native GBS root. It measures identical FatLTO inputs through LLVM-plugin and native link routes under default and strict text-relocation policies. Phase 2 results have not been collected. [Hash-pinned Phase 2 fixture command](0013ac_reply.md#phase-2--real-fatlto-routes-after-pm-review)
