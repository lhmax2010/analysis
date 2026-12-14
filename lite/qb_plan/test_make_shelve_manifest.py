from hashlib import sha256
import json
import unittest

from lite.qb_plan import make_shelve_manifest as generator


class ShelveManifestTest(unittest.TestCase):
    def fixture(self):
        return {"cl": "314159", "files": generator.FILES.copy(), "patch_sha256": generator.PATCH_SHA,
                "gbs_receipt_sha256": "a" * 64, "head_spec_sha256": "b" * 64, "shelved_spec_sha256": "c" * 64}

    def test_one_line(self):
        self.assertEqual(generator.generate(self.fixture()), generator.SCOPE + "/...@314159\n")

    def test_extra_files_and_different_patch(self):
        fixture = self.fixture()
        fixture["files"]["//unexpected/file"] = "edit"
        with self.assertRaisesRegex(ValueError, "exactly"):
            generator.generate(fixture)
        with self.assertRaisesRegex(ValueError, "exactly"):
            generator.generate(dict(self.fixture(), patch_sha256="a" * 64))

    def test_only_numeric_shelf_and_complete_provenance(self):
        for value in ("0", "314159\n//another/...@4", 314159, "@314159"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "numeric"):
                generator.generate(dict(self.fixture(), cl=value))
        with self.assertRaisesRegex(ValueError, "provenance"):
            generator.generate(dict(self.fixture(), gbs_receipt_sha256=None))

    def test_native_transcript_hash_and_gbs_pin(self):
        receipt = self.fixture()
        pretty = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
        body = json.dumps(receipt, sort_keys=True)
        raw = (f"LITE_CORECLR_SHELVED sha256={sha256(pretty).hexdigest()} "
               f"path=/workspace/shelf-receipt.json\n{body}\n").encode()
        parsed = generator.load_receipt(raw)
        self.assertEqual(generator.generate(parsed, "a" * 64), generator.SCOPE + "/...@314159\n")
        with self.assertRaisesRegex(ValueError, "different GBS"):
            generator.generate(parsed, "f" * 64)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            generator.load_receipt(raw.replace(b"314159", b"314160"))


if __name__ == "__main__":
    unittest.main()
