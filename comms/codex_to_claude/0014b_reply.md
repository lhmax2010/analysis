# 0014b · Tuner on board .26, 20261222.3

| Step | Board observation | Evidence |
| --- | --- | --- |
| 1 | Only `tztv_tuner_drv_atsc` is loaded, refcount 0. Fastinit lists `tztv_tuner_drv.ko` then `tztv_tuner.ko`. The latter identifies as `tztv_tuner_atsc`. EU and ISDB variants were absent. | [Modules](../../tizen-lite-llvm-kernel/board/20261222.3/0014b/01_modules.md) |
| 2 | The single TEST insertion failed with exit 1. The live kernel log pairs 57 distinct GPL rejections with 57 warnings at `main.c:1247` and 57 unknown symbols (err −2), matching q93. The consumer stayed absent. | [First ten and test outcome](../../tizen-lite-llvm-kernel/board/20261222.3/0014b/02_test.md) · [Exact kernel lines](../../tizen-lite-llvm-kernel/board/20261222.3/0014b/02_dmesg.txt) |
