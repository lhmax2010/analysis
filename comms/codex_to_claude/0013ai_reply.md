# 0013ai · Official kernel byte check and board scope

**Native, for PM review.** Stage two checksum-pinned scripts. The comparison itself runs entirely offline against the retained Official A/B PERF RPMs, local symbols and tLfDLX tooling. Allow roughly 1–5 minutes, one idle-priority process and several hundred MiB of memory. It writes reports and extracted boot members under the new printed workspace directory. No GBS, build lock, sudo or TV connection.

```bash
(
set -eu
t=/home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$t/pm0013ai-get.XXXXXX")
p=c7506f4fd6007c952bf5e0fbaaa900b17a5bfa55
for f in proof.sh text-proof.py; do
  curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 \
    "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ai/$f" -o "$d/$f"
done
(cd "$d" && printf '%s\n' \
 '9bccd7e3bb38a688a07350d258b546ed6f513e4ee5e7f7006d498c2519dc9fc9  proof.sh' \
 'b9cb3c730be94d525489895e781840436b0485688968fb268f8b9730abd1eab3  text-proof.py' | sha256sum -c -)
bash "$d/proof.sh" "$d/text-proof.py"
)
```

The script checks each retained manifest and RPM SHA, the RPM member digests, both uImage CRCs, equality with the decompressed zImage, and the running-image build ID recorded for that QB. It compares A to K0 and B independently to K1 and the jEMVH7 ELF verified by dMztOS. K1 and jEMVH7 have distinct local build IDs. The ELF program headers supply the flat Image offset; System.map boundaries are checked against the same ELF's defined symbols. A retained symbol-only control can supply a reconstructed flat Image; `SYMBOL_SOURCE` names the actual source and any map generated from the ELF.

`TEXT` reports the two hashes and exact number of different bytes in the half-open interval. `WHOLE` reports lengths, total different bytes including tails, contiguous range count and a preview of half-open file offsets. Each complete TSV has a digest and numbered zlib/base64 packets for terminal return. A changed banner or build ID is attributed to a section only after examining the range.

**Upgrade rule.** A needs K0 identity (8,564,600 B, zero helpers). B needs a qualified local twin (8,214,312 B, 20,324 helpers). If both pass, promote Official to PASS and use the B ELF/map named by `B_verified_symbol_sources` for addresses in the matched code. If a counted helper resides in another executable section, the script verifies that section as well. Apply the runtime slide, if any, before symbolization. Custom remains PM-accepted PASS_FALLBACK. Python 3.10.12 fixtures compared a linked ARM ELF to llvm-objcopy and detected changes at both ends of the nonzero-offset text window and unequal Image tails. The measured verdict is below.

## Native verdict · R3XbCa

**Official and Custom retain PM-accepted PASS_FALLBACK.** The native comparison completed for all three local symbol sources. The first whole-Image mismatch starts at offset 1,428, inside the text window starting at offset 704. The data demonstrate a code-region mismatch; they do not identify its build-time cause. The 20,324 kernel helpers remain a local K1 measurement. Use the shipped .ko symbol route for S13 on B and D. All four board-flash approvals stand.

| Compared images | Bytes in text window | Differing text bytes | Whole Image bytes per side | Differing whole-Image bytes | Contiguous difference ranges |
|---|---:|---:|---:|---:|---:|
| A 37864535 / K0 | 8,564,600 | 6,980,354 | 11,348,644 | 7,721,148 | 869,849 |
| B 37864724 / K1 | 8,214,312 | 6,700,839 | 10,996,388 | 7,441,768 | 824,039 |
| B 37864724 / jEMVH7, verified by dMztOS | 8,214,312 | 6,700,839 | 10,996,388 | 7,441,768 | 824,039 |

The two local B controls share the same text-window SHA-256. The QB B window has a different digest. K0 used its retained ELF and System.map, K1 used its retained Image and map, and jEMVH7 used its zImage and a map generated from its matched ELF. [Native transcript, hashes and range exports](../../artifacts/evidence/native-run-r0013ai-proof-R3XbCa-20261201.txt)

## Candidate module rankings

Actual `rank` output from cXmC5R, using the SHA-pinned tLfDLX module ledger. All ten members belong to `tztv-kernel-perf`, under `/lib/modules/perf/6.12.60/kernel/`. Each reference uses its own candidate's target list.

| Rank | RPM member relative to kernel/ | B helpers | D helpers |
|---:|---|---:|---:|
| 1 | fs/smb/client/cifs.ko | 1,043 | 984 |
| 2 | net/wireless/cfg80211.ko | 1,014 | 944 |
| 3 | fs/ext4/ext4.ko | 931 | 875 |
| 4 | sound/usb/snd-usb-audio.ko | 384 | 371 |
| 5 | drivers/usb/core/usbcore.ko | 270 | 252 |

[Ten original output rows](../../artifacts/evidence/native-run-r0013ai-rank-cXmC5R-20261201.txt) · [Machine-readable ranking](../../artifacts/ledger/r0013ai-module-ranks.tsv)

## Approved board order and trial counts

Stage the approved collector at **c023f95**, SHA-256 `b10c78221b608a9a41ee92c92b6afdb011db8d09c9be1f623973349cbe0fbb68`. Run **A 37864535 → B 37864724 first**, followed by **C 37864601 → D 37864774**. Flash approval for all four already stands. [Collector staging and capture commands](0013ah_reply.md)

| Per-image measurement | A | B | C | D |
|---|---:|---:|---:|---:|
| Cold boot to Home, kernel init and boot Memory line | 5 | 5 | 5 | 5 |
| Warm reboot, idle memory and loaded modules at 360/420/480 s | 5 | 5 | 5 | 5 |
| gzip, xz, cached file I/O, scheduler; cold-process TV Viewer launch | 5 | 5 | 5 | 5 |
| S13 module traces; lifecycle cycles **per ranked module**; suspend/resume | 1 | 3 | 1 | 3 |
| Ten-minute 4K playback sessions | 1 | 3 | 1 | 3 |
| 24 h soak (12 h idle + 12 h playback) | conditional | 1 | conditional | 1 |

The PM file gives B/D playback a minimum of two; the latest operator instruction specifies three side-effect trials, so the schedule and parser use three. Use perf sched if present on all four, otherwise the same hackbench on all four. Keep the ±3% median review and matched reference IQR for idle MemAvailable. Run the two candidate soaks overnight through a full 24 h each. Report each as one observation. A new candidate failure signature opens a matched-reference soak; the parser conservatively requests it when a candidate functional failure is recorded.

**S13 evidence.** Capture a live task stack during a normal ranked-module workload, e.g. CIFS access to the same share. In the same boot and module load instance, record the full trace, exact matching RPM member SHA/ELF and `/sys/module/<module>/sections/` addresses, including dot-prefixed section names. For each frame, find its executable section using that section's load base and ELF size. Normalize its ARM/Thumb address, subtract the runtime section base, and resolve the section-relative offset against the same .ko (e.g. `llvm-addr2line -afi -j .text -e cifs.ko 0xOFFSET`, substituting the actual section). Verify the instruction/return address against disassembly and retain adjacent caller frames. B/D require a real `OUTLINED_FUNCTION_*` frame; A/C need the corresponding ordinary trace. Missing runtime PCs or section bases leave the observation open. Kernel .text proof is independent of these module frames.

Use the **host-side revised parser** on the approved collector's records; the old parser expects five observations everywhere. On the SDB workstation, with KIT and R from the staging block:

```bash
(
set -eu
p=c7506f4fd6007c952bf5e0fbaaa900b17a5bfa55
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 \
 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ah/board-kit.py" -o "$KIT/report-0013ai.py"
printf '%s  %s\n' 30cfbbc11c00d3c5ef6fe47a82a03096757867f40f70c97d59eba20010118394 "$KIT/report-0013ai.py" | sha256sum -c -
python3 -B "$KIT/report-0013ai.py" export "$R"
)
```
