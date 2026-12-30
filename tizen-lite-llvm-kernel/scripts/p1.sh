[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && ( C=14613380; P="p4 -c DEV-Toolchain-Tizen_Lite"
# p1 (no sudo, seconds): correct one sentence in the description of TEST-ONLY shelve 14613380 ("inlined" was wrong; x79 verified).
$P login -s >/dev/null 2>&1 || { echo "p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
$P change -o $C | python3 -c "
import sys; s = sys.stdin.read(); a = 'except the file-local static helper _MsOS_Event_Open, which clang inlines.'
b = 'except the file-local static proc handlers _MsOS_Event_Open/_MsOS_Event_Write: in the clang build their code is present and referenced by stEventOps (same instructions as GCC), only without a local symbol name.'
assert a in s, 'sentence not found'; sys.stdout.write(s.replace(a, b))" | $P change -i && $P describe -s -S $C | sed -n '1,12p' | cut -c1-220; echo P1_DONE )
