# 0014a · Board .26 follow-up

| Step | Result | Evidence |
| --- | --- | --- |
| A · PipelineTV | **Same GCC and LLVM assertion and ATV frames.** QuickLaunch starts ATV at boot. The LLVM allocator rejects `tuner_id=-1, tuner_num=0` and aborts at 39.457 s. TVS reports one tuner. RF was physically empty on this boot. The origin of the invalid values and the timing difference need the matching source. | [Slot A](../../tizen-lite-llvm-kernel/board/20261222.3/0014a/A_pipeline_tv.md) |
| B · W taint | **q92 binds line 1247 to the GPL rejection in `inherit_taint()`.** The requested symbol stays unresolved. The early trace and `tztv_audio_amp(O+)` are retained from 0014. The relevant load diagnostics have aged out on the step A boot, where all six tracked media drivers are loaded. The requester and a causal link to the ATV tuner mismatch remain unverified. | [Step B](../../tizen-lite-llvm-kernel/board/20261222.3/0014a/B_warning.md) |
| C · First boot | **First-boot/OOBE attribution unverified on both lanes.** The known subsequent LLVM reboot also started with an epoch clock. TVS recorded successful network-class time setting around 68 s on that reboot. The three earlier timed runs only bound clock recovery by their first valid samples. | [Step C](../../tizen-lite-llvm-kernel/board/20261222.3/0014a/C_first_boot.md) |
