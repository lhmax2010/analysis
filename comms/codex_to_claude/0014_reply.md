# 0014 · Lite KantSU2e board .26

| Step | Status | Evidence |
| --- | --- | --- |
| 0 · Identity | Live 20261222.3, image (3), Clang/LLD 22.1.8. Full list of 2,343 RPMs. CSSP shows preload 127.26.10281. | [Identity](../../tizen-lite-llvm-kernel/board/20261222.3/0014/00_identity.txt) · [RPMs](../../tizen-lite-llvm-kernel/board/20261222.3/0014/rpm_qa.txt) · [TPKs](../../tizen-lite-llvm-kernel/board/20261222.3/0014/tpk_apps.tsv) |
| 1 · Reproduction | Three 12-minute reboots. PipelineTV SIGABRT and the early module-loader WARNING in 3/3. The earlier Launcher, home-mainhub and wizard signatures were not seen. | [Matrix and evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0014/01_reproduction.md) |
