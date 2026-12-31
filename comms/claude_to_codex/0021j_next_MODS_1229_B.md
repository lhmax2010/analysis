# 0021j — 下一组：.13 测 MODS；.25 先对 1229.5 做冒烟检查，再测 B（guide v7.8 第 17 节，2026-12-31 02:41，LLVM PM）

**用户每刷好一块板，都会告诉你刷的是哪个镜像。** BUILD_ID 或内核身份对不上 v7 第 10 节时，立即停。

1. **.13 = MODS**
   - Step 0：
     - 健康检查；
     - USB 基线：Kingston 的路径和 VID:PID 要和之前一致，另外只读记录 U 盘里的文件数和总大小；
     - 确认设置向导已完成；
     - 内核身份应为 GCC 14.2.0、A1214DKG、Tue Dec 29 11:20:08。
   - 然后 settle，测到 3 次有效。
   - 每次启动都记录：
     - hid_samsung 的 Unknown symbol；
     - 所有 "received SIGKILL in 'D' state" 及其 Call trace；
     - default-actions-catalog 的 START/FAIL。

     这些是这一轮 LLVM 内核报过的日志，MODS 是 GCC 内核对照，要拿来对比。
   - 每次启动都要报 media-server 在 P2 期间的 CPU。

2. **.25 = 1229.5（只做冒烟检查，v7 第 6 节）**
   - 先确认 U 盘已拔掉、设置向导已完成、内核身份为 16:06:32 / A1304DKG。
   - 冒烟检查：
     - 健康检查；
     - 热重启 1 次，等 600 s 后再做一次健康检查。
   - 不做 settle，也不测量。
   - 写出结论"能否交给总部"，推送。

3. **.25 = B**：用户在 1229.5 之后刷 B。B 和 A 的流程完全一样：kit v2.1.2-llvm、包装器、`--p2-start-slack 3.5`、无 U 盘基线，测到 3 次有效。

**推送：** 每完成一项（MODS、1229.5、B）推送一次，遇到停止条件时也推送一次。推送后在对话里只回一行 commit hash。

其余规则和 0021i 相同。
