# 14 December Native review · paired U1 Thumb builds

PM approval pending. The test uses the retained Official **38075781** Product RPM mirror and LLVM Base **20261113.1** in the existing GBS profile. The mirror's roster and the SHA-256 of each of its 5,880 RPMs are checked before GBS. Both lanes use the original published KantSU2E Clang build.conf at `@14452507`, SHA-256 `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03`. GBS uses the verified local RPM directory as the Product repo, so the test does not depend on the private Cosmos publication staying live. [GBS local-repository support](https://github.com/Samsung/tizen-docs/blob/master/docs/platform/reference/gbs/gbs-build.md)

| Native review pin | SHA-256 |
| --- | --- |
| Whole command | `17a5df86bb49d28578f64163a085b6d47961c54b1ac08b30085b50b1868c9bce` |
| Main payload | `d3aac6c91f68487a8b67d1f49e4d2aa8b3d9207c4ff63284e36dfcdd513d325f` |
| ELF/RPM helper | `7c8f4084dd3b84e5fde330a8b1fc772659437b639d33d1796b64a27b0c1f290f` |
| Product roster and source helper | `56c75d47d29391bdbe24ca75f9e016076b59bc2dff9181f325a2e33a4d261c50` |

[Copyable Native command](../../../artifacts/scripts/r0013bh/native-dec14b-u1-thumb-pairs-review-command.sh) · [Main payload at immutable commit](https://github.com/lhmax2010/analysis/blob/1a3113ed6a847adf3124c453497d872cd880ce21/artifacts/scripts/r0013bh/native-u1-thumb-pairs.py)

## Treatment

Each case uses two writable private copies of the same local P4 source tree. The command verifies their Git tree IDs before changing the treatment copy, saves the exact diff, and uses a fresh GBS root per lane. A stale or ambiguous source anchor holds that case. Local P4 content has no asserted identity with the published source revision. The report compares the control build IDs with matching ELF members in the same-package Product RPMs so the PM can assess that relationship separately.

| Package | Existing flag route extended by the treatment |
| --- | --- |
| qte-bm | Add `-mthumb` to both spec CFLAGS and CXXFLAGS exports that feed qmake. |
| org.tizen.tv-viewer | Add it to the spec's CFLAGS reset. The CMake CXXFLAGS assignment consumes CMAKE_C_FLAGS. |
| com.samsung.tv.broadcastingmenu | Add it to the top-level CMake C flags inherited by the C++ assignment. |
| org.tizen.pvr-service | Add it to the top-level C++ flag reset and the C flag assignment that preserves earlier flags. |
| libpisa-ipc | Add it to both spec flag resets inherited by CMake. |

Only `-mthumb` is added. The measurement preserves each package's existing optimization, hardening and linker flags. For each matched ELF, including ELFs inside app packages, the packet gives both lanes' `.text` and file size, ARM/Thumb classification with unknown bytes, GNU build IDs, ELF SHA-256, and paired deltas. An unresolved ISA remains visible. The command records observed compile lines and holds a case when the logged command comparison cannot isolate the treatment. The earlier top-15 source evidence missed `webapi-unipicture-plugin`. This command also reads and returns its local spec and build-file flag evidence.

## Operator run after PM approval

Run the linked command on the Native Server. With no arguments it runs the five control/Thumb pairs sequentially. `--prepare-only` verifies and stages the same inputs, including patches, without invoking GBS. Use the existing GBS privilege workflow if prompted. Files and logs stay under `/home1/chengkai/vd-tree/workspace/temp/pm-dec14b-u1-pairs.*`. Local Git commits are fixtures in the private source copies. The operation includes neither P4 shelving nor board access.

GBS uses one CPU affinity and one build thread, with a one-hour limit per build and a ten-hour matrix limit after input verification. The matrix keeps both lane roots and checks for at least 50 GiB free before starting each build. The Product mirror is read in place. Network requests retrieve the pinned helpers from GitHub and the Base dependencies from the existing repo. Return the `U1_THUMB_PAIRS_BEGIN` through `U1_THUMB_PAIRS_END` packet. If GBS times out, the matrix stops and the last build log identifies the lane to inspect.

Workstation verification covered all five flag-route edits, read-only P4 fixture staging, command comparison, ARM/Thumb ELF section measurement, build IDs, and direct and embedded ELF members in an RPM. The ten existing tests passed under both Python 3.10 and 3.12. Native source anchors, dependency resolution and actual GBS builds await the operator's receipt.

## Receipt archive

| Artifact | SHA-256 |
| --- | --- |
| [Raw 14 December follow-up receipt](../../../artifacts/evidence/0013bh/dec14b/native-20261214b-receipts.txt) | `6a716b720f6ad56d736ecf8be338ecb6938c9649eeb1ee5dcffd8aad5ae99d28` |
| [Decoded U1 packet](../../../artifacts/evidence/0013bh/dec14b/u1-image-providers.json) | `2fbcd445a13bee170883642a5f64f9a39db5a30c9da2958ecadcb742d662a321` |
| [Decoded xz packet](../../../artifacts/evidence/0013bh/dec14b/xz-165-source-flags.json) | `0658c9de44f11e20711d3e930058e4d27f378bb45f202b85f3b4d2caae973d1a` |

[U1 in-image table](u1-options.md#installed-u1-flips--official-38075781) · [Provider receipt](dec14b-receipt-u1-providers.md) · [xz conclusion](dec14b-receipt-xz-source.md)
