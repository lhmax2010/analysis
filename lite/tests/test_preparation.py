import shutil
import subprocess
from pathlib import Path
import tempfile
import unittest

from lite import base_srpm_delta as srpm
from lite import buildconf_candidate as conf
from lite.make_daily_command import render


class LauncherTest(unittest.TestCase):
    def test_exact_payload_executes_but_modified_payload_does_not(self):
        payload = b'print("fixture launch")\n'
        command = render(payload)
        success = subprocess.run(["bash"], input=command, capture_output=True, check=True)
        self.assertEqual(success.stdout, b"fixture launch\n")
        failure = subprocess.run(["bash"], input=command.replace(b"fixture launch", b"changed source"),
                                 capture_output=True)
        self.assertEqual(failure.returncode, 2)
        self.assertEqual(failure.stdout, b"")
        self.assertIn(b"LITE_PAYLOAD_SHA256_MISMATCH", failure.stderr)
        config = {"manifest_rel_template": "builddata/manifest/{release}_{arch}.xml", "precedence_root": "http://fixture/"}
        pinned = render(b'import json, sys\nprint(json.loads(sys.argv[1])["manifest_rel_template"])\n', config)
        outcome = subprocess.run(["bash"], input=pinned, capture_output=True, check=True)
        self.assertEqual(outcome.stdout, b"builddata/manifest/{release}_{arch}.xml\n")


class BaseDeltaTest(unittest.TestCase):
    @staticmethod
    def row(epoch="0", version="1.0", release="2", digest="a", payload="1"):
        meta = {"file_sha256": digest * 64, "payload_algorithm": "8", "payload_digest": payload * 64}
        return {(epoch, version, release, "src"): meta}

    def test_compares_release_only_and_same_evr_payload(self):
        gcc = {"both": self.row(), "one": self.row(), "release": self.row(release="5"), "payload": self.row(payload="8"),
               "vers": self.row(version="2.0"), "resigned": self.row(digest="b")}
        llvm = {"both": self.row(), "other": self.row(), "release": self.row(), "payload": self.row(digest="b"),
                "vers": self.row(), "resigned": self.row(digest="c")}
        statuses = {r["source_package"]: r["status"] for r in srpm.diff(gcc, llvm)}
        self.assertEqual(statuses, {
            "both": "identical", "one": "gcc_only", "other": "llvm_only_review",
            "release": "release_only_evr", "payload": "same_evr_different_payload",
            "vers": "upstream_version_or_epoch_differs", "resigned": "same_evr_same_payload_different_rpm_review",
        })

    @unittest.skipUnless(shutil.which("rpmbuild"), "rpmbuild not installed")
    def test_queries_real_srpm_and_checks_pinned_inventory(self):
        with tempfile.TemporaryDirectory(dir=conf.HERE) as scratch:
            root = Path(scratch)
            spec = root / "delta-test.spec"
            spec.write_text("Name: delta-test\nVersion: 1.0\nRelease: 7\nSummary: Fixture\nLicense: MIT\n"
                            "BuildArch: noarch\n\n%description\nFixture\n")
            subprocess.run(["rpmbuild", "--define", f"_topdir {root}", "--define", f"_tmppath {root}",
                            "-bs", str(spec)], capture_output=True, text=True, check=True)
            feed = root / "SRPMS"
            item, = feed.glob("*.src.rpm")
            index = root / "index.tsv"
            index.write_text(f"path\tsha256\n{item.name}\t{srpm.sha(item)}\n")
            items = srpm.verify_index(feed, index, srpm.sha(index))
            data = srpm.inventory(feed, items)
            self.assertIn(("0", "1.0", "7", "src"), data["delta-test"])
            with self.assertRaisesRegex(ValueError, "source RPM SHA-256 mismatch"):
                srpm.inventory(feed, {item.name: "0" * 64})


class BuildConfTest(unittest.TestCase):
    BEFORE = """Macros:
%__spec_prep_pre %{___build_pre}\\
echo prep-retained
:Macros
%ifarch armv7l
Macros:
%extra_arch -mtest-arm
:Macros
%endif
%ifarch x86_64
Macros:
%extra_arch -mtest-x86
:Macros
%endif
%sec_buildconf_product_ultra_lite_memory y
%define __global_cflags -O2 -fstack-protector-strong
Optflags: armv7l %{__global_cflags} -mthumb
Optflags: x86_64 %{__global_cflags} -m64
Optflags: aarch64 -Os
"""
    TOOLS = """Macros:
%_toolchain %{?_toolchain_override}%{!?_toolchain_override:clang}
%__cc_clang test-clang
%__cxx_clang test-clang++
%__ar_clang llvm-ar
%__ranlib_clang llvm-ranlib
%__cc_gcc test-gcc
%__cxx_gcc test-g++
%__ar_gcc gcc-ar
%__ranlib_gcc gcc-ranlib
%__cc %{expand:%%{__cc_%{_toolchain}}}
%__cxx %{expand:%%{__cxx_%{_toolchain}}}
%__ar %{expand:%%{__ar_%{_toolchain}}}
%__ranlib %{expand:%%{__ranlib_%{_toolchain}}}
%opt_clang -Os -fstack-protector
%opt_gcc -O2 -fstack-protector-strong
%prep %%prep\\
export AR=%{__ar} RANLIB=%{__ranlib};
%__spec_prep_pre %{___build_pre}\\
echo prep-retained\\
export AR=%{__ar} RANLIB=%{__ranlib};\\
export CC=%{__cc} CXX=%{__cxx};
%build %%build\\
export AR=%{__ar} RANLIB=%{__ranlib};\\
export CC=%{__cc} CXX=%{__cxx};
%install %%install\\
export AR=%{__ar} RANLIB=%{__ranlib};\\
export CC=%{__cc} CXX=%{__cxx};
:Macros
%define __optflags %{expand:%%{opt_%{_toolchain}}} %{extra_arch}
"""

    def test_conditions_and_protected_content(self):
        arm, _ = conf.split_config(self.BEFORE, "armv7l")
        self.assertEqual(len(arm), 2)
        self.assertIn("-mtest-arm", arm[1][-1])
        self.assertNotIn("-mtest-x86", arm[1][-1])
        self.assertTrue(conf.protected("Optflags: aarch64 -Os"))
        self.assertTrue(conf.protected("%sec_buildconf_product_ultra_lite_memory y"))
        self.assertTrue(conf.protected("# Build Config Item Version : 1.249.15"))
        self.assertFalse(conf.protected("Optflags: x86_64 -m64"))
        with self.assertRaisesRegex(ValueError, "unresolved build condition"):
            conf.split_config("%if %{special_build}\n" + self.BEFORE + "%endif\n", "armv7l")

    def test_speedpython_uses_active_arch_definition(self):
        section = ("%ifarch %arm armv7l aarch64\n%define speedpython 1\n%endif\n"
                   "%if %speedpython\nMacros:\n%speedpython 1\n:Macros\n%endif\n")
        arm, _ = conf.split_config(section + self.BEFORE, "armv7l")
        x86, _ = conf.split_config(section + self.BEFORE, "x86_64")
        self.assertIn("%speedpython 1", arm[0][-1])
        self.assertNotIn("%speedpython 1", "".join(x[-1] for x in x86))

    @unittest.skipUnless(shutil.which("rpm"), "RPM not installed")
    def test_actual_rpm_verifies_both_arches_and_effective_hooks(self):
        candidate = self.BEFORE.replace("%define __global_cflags -O2 -fstack-protector-strong\n", self.TOOLS)
        candidate = candidate.replace("%{__global_cflags}", "%{__optflags}")
        checks = conf.verify(self.BEFORE, candidate)
        self.assertEqual(len(checks), 2)
        self.assertIn("-mthumb", checks[0]["modes"]["clang"]["optflags"])
        self.assertIn("-mtest-x86", checks[1]["modes"]["gcc"]["optflags"])
        self.assertIn("echo prep-retained", checks[0]["modes"]["clang"]["hooks"]["__spec_prep_pre"])
        with self.assertRaisesRegex(ValueError, "effective baseline hook"):
            conf.verify(self.BEFORE, candidate.replace("echo prep-retained", "echo unrelated"))


if __name__ == "__main__":
    unittest.main()
