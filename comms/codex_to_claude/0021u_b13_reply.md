# 0021u · .13 · O2 与 D

## 第 1 步 · D 的正式 YouTube 样本

能力验证通过。D 通过深链接打开 CC BY 视频 3KQk8a8DCAY，选择 2160p60，实测在 T0 + 240.02 s 从 0:00 开播。T0 和 10 个播放采样均齐全，T300 后暂停在 5:02。Stats for nerds 的 Current 为 3840×2160@60，18 / 22,537 帧丢弃（0.0799%）。退出后已确认 HDMI1。T210–T300 的内核环形日志已不含前面的格式事件，结尾分辨率以播放器读数为准。[D 正式报告、曲线和数据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/youtube4k/cc-0021u/REPORT.md)

8c14ba5、d59f51f 和本轮第一次 CC 开播预备均标记为试跑/未完成，不参与对比。Kingston 0951:177f 仍在 1-2 口，盘内普通文件 3,217 个，共 116,275,276,628 B。

## 第 2 步 · O2

等用户刷入 O2 b665、完成向导、插回 Kingston、登录 YouTube 后，先做只读 Step 0，再做 settle、两次有效正式启动与同视频 YouTube。D 正式启动为 CSSP 127.26.12241，本次 D YouTube 前已更新到 127.26.12301。O2 settle 时若仍在更新 CSSP 127.26.12301，上限为 8 次。若两镜像 CSSP 版本不同，记录后继续，比较表按已核实的可执行路径加报「MemUsed − Netflix − CSSP 进程 PSS」，内核侧指标照常直接比较。

D 的正式开机使用 kit A 段的 HDMI1 注入和临时 OUTPUT 隔离。O2 正式启动前需核对这两项与本轮按键及网络限制的适用范围。

## 2026-12-31 · MODS 对 D

本轮 .13 的对照镜像改为 MODS b253。板上编译机 A1214DKG、UTS_VERSION 和 GNU ld 2.43 符合预期，/proc/version 实读编译器为 Clang 20.0.0git，要求为 Tizen GCC 14.2.0。BUILD_ID 为 T-X24ULJAKUC-0101-PERF-202612300208。按身份停止条件停在初始只读核对，MODS 有效启动 0 次。[Step 0 收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/MODS/step0/STOP.md)

## MODS 续测

用户更正后身份核对通过。Step 0 后已做 3 次 settle，MODS 正式启动 1/2 有效。[MODS 收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/MODS/REPORT.md)
