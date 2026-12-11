"""Validate the proposed patch against the pinned public tag and Clang 22."""

import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


TAG_COMMIT = "358ff9556edceba1e8689fbfd1fc67588d8ab6cb"
HERE = Path(__file__).resolve().parent
PATCH = HERE / "fix-clang22-disasm-nontrivial-memcall.patch"
SOS = "src/SOS/Strike/disasm.h"
DAC = "src/shared/inc/dacprivate.h"


def revision(checkout, name):
    return subprocess.check_output(["git", "-C", checkout, "show", f"{TAG_COMMIT}:{name}"])


def extract(raw, name):
    text = raw.decode()
    return re.search(rf"(?m)^struct (?:MSLAYOUT )?{name}\b.*?^\}};", text, re.S)[0]


def probe(compiler, target, source):
    return subprocess.run([compiler, "--target=" + target, "-std=c++17", "-Werror", "-Wnontrivial-memcall",
                           "-fsyntax-only", "-x", "c++", "-"],
                          input=source, text=True, capture_output=True, timeout=30)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream_checkout")
    parser.add_argument("clangxx")
    args = parser.parse_args()
    compiler = str(Path(args.clangxx).resolve())  # Pass C++ language explicitly even if a symlink resolves to clang.
    version = subprocess.check_output([compiler, "--version"], text=True).splitlines()[0]
    if not re.search(r"clang version 22\.", version):
        raise ValueError("Clang 22 is required for this validation")
    before = revision(args.upstream_checkout, SOS)
    with TemporaryDirectory(dir=HERE, prefix=".verify-") as directory:
        dst = Path(directory) / SOS
        dst.parent.mkdir(parents=True)
        dst.write_bytes(before)
        subprocess.run(["patch", "--batch", "--forward", "--fuzz=0", "-p1", "-i", str(PATCH)], cwd=directory,
                       check=True, capture_output=True, timeout=30)
        after = dst.read_bytes()
    dac = revision(args.upstream_checkout, DAC)
    types = """
extern "C" void *memset(void *, int, decltype(sizeof(0)));
#define ZeroMemory(destination, count) memset(destination, 0, count)
#define MSLAYOUT
struct DACEHInfo {};
using UINT = unsigned int;
using DWORD = unsigned int;
using ULONG = unsigned int;
using CLRDATA_ADDRESS = unsigned long long;
using HRESULT = int;
struct DacpThreadData;
struct ISOSDacInterface { HRESULT GetThreadData(CLRDATA_ADDRESS, DacpThreadData *); };
"""
    print(version)
    print(f"Upstream {TAG_COMMIT}; patch -p1 applied with fuzz=0")
    for target in ("armv7-unknown-linux-gnueabi", "x86_64-unknown-linux-gnu"):
        original = probe(compiler, target, types + extract(before, "SOSEHInfo") + "\n")
        if original.returncode == 0 or "[-Werror,-Wnontrivial-memcall]" not in original.stderr:
            raise ValueError(f"expected SOSEHInfo error on {target}: {original.stderr}")
        fixed = probe(compiler, target, types + extract(after, "SOSEHInfo") + "\n")
        if fixed.returncode or fixed.stderr:
            raise ValueError(f"patched SOSEHInfo failed on {target}: {fixed.stderr}")
        control = probe(compiler, target, types + extract(dac, "DacpThreadData") + """
static_assert(__is_trivially_copyable(DacpThreadData));
void clear_thread(DacpThreadData &Thread) { ZeroMemory(&Thread, sizeof(DacpThreadData)); }
""")
        if control.returncode or control.stderr:
            raise ValueError(f"DAC control failed on {target}: {control.stderr}")
        print(f"{target}: original SOS warning reproduced and patched SOS clean under -Werror; DAC control clean")


if __name__ == "__main__":
    main()
