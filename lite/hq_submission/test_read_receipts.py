import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib

from lite.hq_submission import read_receipts as reader


def terminal_packet(blob, label="GBS_PACKET", with_header=True):
    indexed = base64.b64encode(zlib.compress(blob)).decode()
    chunks = [indexed[pos:pos + 50] for pos in range(0, len(indexed), 50)]
    body = [f"PART {i:04d}/{len(chunks):04d} {chunk}" for i, chunk in enumerate(chunks, 1)]
    head = [f"{label} sha256={reader.digest(blob)} parts={len(chunks)} summary=/fixture/path"] if with_header else []
    return ("\n".join(head + body) + "\n").encode()


def gbs_fixture():
    rows = []
    for package, arch in reader.PACKAGES.items():
        for lane in reader.LANES:
            expected_failure = (package, lane) == ("coreclr-unpatched", "Clang")
            thumb = int(arch == "armv7l")
            probe = {"optflags": "-Os -mthumb" if thumb else "-Os -m64", "mthumb_count": thumb,
                     "toolchain": lane.lower(), "CC": "clang" if lane == "Clang" else "<unset>",
                     "CXX": "clang++" if lane == "Clang" else "<unset>", "rpm_CC": "cc", "rpm_CXX": "c++"}
            row = {"package": package, "arch": arch, "lane": lane, "scope": f"//fixture/{package}",
                   "status": "fail" if expected_failure else "pass",
                   "exit_code": 1 if expected_failure else 0, "build_seconds": 1.25,
                   "first_error": {"line": "SOSEHInfo [-Werror,-Wnontrivial-memcall]"} if expected_failure else None,
                   "rpms": [] if expected_failure else [{"file": "fixture.rpm", "bytes": 32}],
                   "sos_memcall_diagnostic": expected_failure, "in_root": {"build": probe}}
            if package == "org.tizen.tv-viewer":
                row["viewer_isa"] = {"status": "mapped", "instruction_mode": "ARM" if lane == "Clang" else "Thumb",
                                     "arm_bytes": 40 if lane == "Clang" else 0,
                                     "thumb_bytes": 20 if lane == "GCC" else 0, "mapping_data_bytes": 0,
                                     "unmapped_bytes": 0, "ambiguous_bytes": 0, "mapping_source": "installed ELF"}
            rows.append(row)
    metadata = {f"{kind}/{arch}": "a" * 64 for kind in ("base", "product") for arch in reader.gbs.ARCHES}
    artifact = reader.LITE / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch"
    return {"base_repo": reader.gbs.LEGACY_BASE, "product_repo": reader.gbs.LEGACY_PRODUCT, "lanes": rows,
            "repomd_sha256": metadata, "final_repomd_sha256": metadata, "repository_metadata_unchanged": True,
            "patch_sha256": reader.digest(artifact.read_bytes()), "verification_issues": [],
            "buildconf_sha256": {"GCC": reader.gbs.GCC_SHA, "Clang": reader.gbs.CLANG_SHA}}


class ReceiptReaderTest(unittest.TestCase):
    def test_recheck_receipt_requires_tied_product_provider_evidence(self):
        gbs = reader.gbs
        fixture = gbs_fixture()
        fixture.update(base_repo=gbs.BASE, product_repo=gbs.PRODUCT, gcc_buildconf_rev=gbs.GCC_REV,
                       case_reference_sha256=gbs.CASE_RECEIPT_SHA)
        self.assertTrue(any("Product preflight" in issue for issue in reader.gbs_review(fixture)[1]))
        fixture["product_preflight"] = {
            "repomd_sha256": fixture["repomd_sha256"]["product/armv7l"],
            "requirements": {name: {"status": "checked", "providers": [
                [name, "1", "armv7l", "", "", True, "fixture.rpm"]]} for name in gbs.PRODUCT_CAPABILITIES},
        }
        self.assertEqual(reader.gbs_review(fixture)[1], [])

    def test_complete_gbs_transcript_and_report(self):
        source = json.dumps(gbs_fixture()).encode()
        packet = terminal_packet(source)
        self.assertEqual(reader.unpack_if_packet(packet), source)
        output, issues = reader.gbs_markdown(json.loads(source), reader.digest(source))
        self.assertFalse(issues)
        for evidence in ("fixture.rpm · 32", "1.25", "SOSEHInfo", "Optflags `-Os -mthumb`",
                         "Clang | ARM | 40 | 0", "GCC | Thumb | 0 | 20", "GCC pass, Clang pass"):
            self.assertIn(evidence, output)

    def test_packet_rejects_partial_conflicting_or_wrong_digest(self):
        source = json.dumps(gbs_fixture()).encode()
        parts = terminal_packet(source).splitlines()
        with self.assertRaisesRegex(ValueError, "missing Native packet parts"):
            reader.unpack_if_packet(b"\n".join(parts[:-1]))
        with self.assertRaisesRegex(ValueError, "conflicting packet part"):
            changed = parts[1].rsplit(b" ", 1)[0] + b" QQQQ"
            reader.unpack_if_packet(b"\n".join(parts + [changed]))
        with self.assertRaisesRegex(ValueError, "one SHA-256"):
            reader.unpack_if_packet(b"\n".join(parts), "f" * 64)
        detached = terminal_packet(source, with_header=False)
        self.assertEqual(reader.unpack_if_packet(detached, reader.digest(source)), source)

    def test_blockers_are_detected_independently_of_native_verdict(self):
        fixture = gbs_fixture()
        fixture["lanes"] = fixture["lanes"][:-1]
        fixture["repository_metadata_unchanged"] = False
        fixture["lanes"][2]["viewer_isa"] = {"status": "unavailable"}
        fixture["lanes"][5]["sos_memcall_diagnostic"] = False
        fixture["lanes"][6]["status"] = "fail"
        output, issues = reader.gbs_markdown(fixture, "f" * 64)
        self.assertIn("HQ handoff blocked", output)
        for message in ("repository metadata", "viewer/GCC lacks linked", "unpatched/Clang did not reproduce",
                        "patched/GCC failed", "x86_64-package/Clang is missing"):
            self.assertTrue(any(message in reason for reason in issues), issues)

    def test_updates_only_local_gbs_section(self):
        with tempfile.TemporaryDirectory(dir=reader.HERE) as directory:
            hq = Path(directory) / "README.md"
            hq.write_text("# Draft\n\n## Local GBS results\n\nPending\n\n## HQ submission\n\nKeep this.\n")
            reader.write_hq(hq, "## Local GBS results\n\nNew evidence.\n\n### Build-root evidence\n\nOne.\n")
            self.assertEqual(hq.read_text(), "# Draft\n\n## Local GBS results\n\nNew evidence.\n\n"
                             "### Build-root evidence\n\nOne.\n\n## HQ submission\n\nKeep this.\n")

    def test_dual_arch_reconciliation_and_first_diff(self):
        first = b"//a/arm/...\n//a/removed/...\n"
        current = b"//a/arm/...\n//a/x86/...\n"
        checksum = reader.digest(current)
        receipt = {"schema": reader.daily_qb.SCHEMA, "snapshot_utc": "20261212T110000.000000Z",
                   "base": {"sha256": checksum, "lines": 2, "per_arch_unique_paths": {"armv7l": 1, "x86_64": 2},
                            "paths_shared_by_both_arches": 1},
                   "report_sha256": {"base-manifest.txt": checksum},
                   "inputs": {"gcc": {"unique_paths": 1}, "gcc_x86_64": {"unique_paths": 2}}}
        with patch.multiple(reader, FIRST_SHA=reader.digest(first), FIRST_COUNT=2):
            result = reader.base_review(receipt, current, first)
            self.assertEqual((result["armv7l"], result["x86_64"], result["shared"], result["union"]), (1, 2, 1, 2))
            self.assertEqual(result["added"], ["//a/x86/..."])
            self.assertEqual(result["removed"], ["//a/removed/..."])
            receipt["base"]["paths_shared_by_both_arches"] = 0
            with self.assertRaisesRegex(ValueError, "counts do not reconcile"):
                reader.base_review(receipt, current, first)


if __name__ == "__main__":
    unittest.main()
