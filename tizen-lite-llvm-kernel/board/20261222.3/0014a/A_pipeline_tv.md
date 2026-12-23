# A · PipelineTV abort

Board 192.168.108.26:26101, release 20261222.3. The exact SDB mode test and undo were recorded before the authorized reboot.

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
sdb -s 192.168.108.26:26101 shell /usr/sbin/reboot
```

## Result

**Same assertion and the same ordered ATV call path on both images.** On this LLVM boot the immediate failure is a tuner allocation mismatch. TVS found tuner index 0 and reported one tuner. The libtv-player allocator then received `tuner_id=-1` and `tuner_num=0` and rejected the request. The reason those values disagree remains unverified.

| Board uptime | Witness |
| --- | --- |
| 38.650 s | Current source monitor reports `tv-service` / `SOURCE_TYPE_TV`. |
| 38.781–38.818 s | Pipeline activation selects the analog default service `0x6000c0` (6291648, cable/ATSC selection, channel 3). TVS selects idle tuner index 0. |
| 38.845 s | QuickLaunch calls `tv_stream_create(type=2)`. |
| 38.917 s | `tv_player_rm_allocate_tuner_resource:639/643` logs `tuner_id[-1], tuner_num[0]` and `Invalid Tuner number[0]`. `tv_stream_atv_allocate_resource:44` reports failure. The scaler allocation is released and the stream registration unwound. |
| 39.457486 s | PipelineTV TID 2051 in tvs-daemon PID 622 receives SIGABRT. The replacement daemon has `NRestarts=1`. |

The two USB Dtvlogs match at `libtv-player-9.0.0/src/player/tvp_common_stream.cpp:303`: `_TVPTCAssert+0x1f → tv_stream_create+0x44d → TCPipelineATV::m_ActiveSeperatePipeline+0x229 → TCPipelineATV::Activate+0x8d`, with later TVS frames matching as well. The GCC event was around 2796.47 s and its Dtvlog also shows QuickLaunch type 2 and the scaler allocate/release pair. Its retained excerpt does not contain the LLVM tuner-number diagnostics, so the exact invalid inputs on GCC are unverified. On LLVM the boot-time abort now has four observations, 38.061, 38.379, 38.367 and 39.457 s.

No named driver error for `tztv_tuner_drv_atsc`, `ndp_demod`, `ndp_sbm`, `ndp_video`, `ndp_alsa` or `tztv_audio_amp` was found in the recovered 30–40 s window. The logs locate the failure at userspace resource allocation. The source of the zero tuner count or any earlier driver/device-registration issue remains open. Ask TV Player and TVS owners for the shipped source around `tv_player_rm_allocate_tuner_resource:639–643`, `tv_stream_atv_allocate_resource:44`, and `PipelineATV.cpp:762–785`. Trace the provider that populates the count and capture the value when ATV activates, including on the late GCC path. Preserve ordinary error reporting and the failing state before choosing changes. The earlier module-loader GPL check is a separate lead. Its requesting module and any link to the tuner allocation failure remain unverified. See [step B](B_warning.md).

The live vconf query reports `SOURCE_TYPE_TV`. The user physically verified the RF input was empty with no antenna or coax connected. The user believes GCC 20261219.1 also had no cable on December 21, but that condition has no separate verification. Reproduction under other inputs or antenna conditions remains unverified.

## Capture coverage

One authorized reboot produced new boot ID `0893c57d-6e4f-48d0-b4d4-638670efa6e6`. The workstation debug daemon accepted no SDB target after the reboot. A workstation-only SDB daemon restart reattached at 174.50 s. This turn used late paged readback from the current boot, not a live stream from zero. The four SDB dlog buffers were queried over 0–60 s. Main and system produced retained messages, while radio and public were empty in those ranges. The binary event ring was read separately. Time windows and hashes are recorded in the manifest. Logger startup and any data loss before readback bound the coverage.

The recovered kernel ring includes the full requested 30–45 s interval. The newest USB crash pair was `Dtvlog.tvs-daemon.2051_perf.txt` and `log_dump.PipelineTV(622).2051.tar.gz`, bound by the live kernel signal, TID and boot ID. Full retained dlog pages and the two USB log originals are on the workstation in `.0014a-private/`, with hashes. The repository contains bounded excerpts and the 30–45 s kernel window.

[LLVM and GCC log excerpts](A_pipeline_excerpt.txt) · [30–45 s dmesg](A_dmesg_30_45.txt) · [Dlog and event receipts](A_raw_capture_sha256.txt) · [GCC original Dtvlog](../../ref_gcc_os_20261219.1/r88c/usb/Dtvlog.tvs-daemon.1993_perf.txt)
