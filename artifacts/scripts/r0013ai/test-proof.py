"""ARM linked-ELF regression for a nonzero flat Image text offset and exact bounds."""
from pathlib import Path
import os
import runpy
import subprocess
import tempfile
from unittest.mock import patch

here=Path(__file__).resolve().parent
proof=runpy.run_path(str(here/"text-proof.py"))
legacy=runpy.run_path(str(here.parent/"r0004/image_mode_scan.py.txt"))
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    def run(*args):
        return subprocess.check_output(args,cwd=d)
    (d/"code.s").write_text("""
.section .head.text,"ax"
.arm
.global _start
_start: bx lr
.text
.global _stext, _etext, OUTLINED_FUNCTION_0
_stext: mov r1, r0
OUTLINED_FUNCTION_0: bx lr
_etext:
.section .rodata,"a"
.asciz "Linux version fixture"
""")
    (d/"script.ld").write_text("""
SECTIONS {
 . = 0xc0008000;
 .head.text : AT(0x8000) { *(.head.text) }
 . = ALIGN(64);
 .text : AT(0x8040) { *(.text) }
 .note.gnu.build-id : { *(.note.gnu.build-id) }
 .rodata : { *(.rodata) }
}""")
    run("llvm-mc","-triple=armv7-linux-gnueabi","-filetype=obj","code.s","-o","code.o")
    run(os.environ.get("ARM_LD","ld.lld"),"-m","armelf_linux_eabi","--build-id=sha1",
        "-T","script.ld","code.o","-o","vmlinux")
    run("llvm-objcopy","-O","binary","-R",".comment","-R",".note","-S","vmlinux","Image")
    elf=d/"vmlinux";image=(d/"Image").read_bytes()
    ident=image.index(proof["NOTE"])+len(proof["NOTE"]);bid=image[ident:ident+20].hex()
    cfg={"locations":lambda *_:[elf],"EXPECTED":{"test":(bid,8,1)}}
    with patch.dict(proof["check_local"].__globals__,TMP=d):
        (d/"System.map").write_bytes(run("nm","-n","--defined-only","vmlinux"))
        def check(b):
            return proof["check_local"](d,"test",b,cfg,{"elf_sections":legacy["secs_of"]})
        assert check(image)["match"]
        b=bytearray(image);b[63]^=1;b[72]^=1;b+=b"x"
        assert check(b)["match"]
        b[64]^=1;b[71]^=1
        result=check(b);assert not result["match"] and result["different_text_bytes"]==2
        assert list(proof["diff_ranges"](image,b))==[(63,65),(71,73),(len(image),len(b))]
print("PASS linked ARM fixture vs llvm-objcopy, nonzero text offset, both boundaries, tail and disjoint ranges")
