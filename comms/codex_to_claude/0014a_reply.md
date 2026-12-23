# 0014a · Board .26 follow-up

| Step | Result | Evidence |
| --- | --- | --- |
| A · PipelineTV | **Same GCC and LLVM assertion and ATV frames.** QuickLaunch starts ATV at boot. The LLVM allocator rejects `tuner_id=-1, tuner_num=0` and aborts at 39.457 s. TVS reports one tuner. RF was physically empty on this boot. The origin of the invalid values and the timing difference need the matching source. | [Slot A](../../tizen-lite-llvm-kernel/board/20261222.3/0014a/A_pipeline_tv.md) |
