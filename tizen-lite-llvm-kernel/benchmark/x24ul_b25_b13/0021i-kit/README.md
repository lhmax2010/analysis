# X24UL kit v2.1.2-llvm

基于 v2.1.1-llvm 提交 79ed6d1bcd0a722323475eec45ef15400eec1a2f。只在 collect_u11.py 和 fixed_state.py 加入 --p2-start-slack，另加开窗单元测试。默认 0 保留 B 原判定和 E 原流程。设 3.5 时，B 首样允许 540.00–545.00 s，E 以执行采样前的板上 uptime 为动态起点，允许同样的 5.00 s 开窗范围。首样、目标和上限另有原始收据。P2 时长、单核 10% 阈值、Kit 传输及 .25 包装器均沿用原有版本。

Python 3.10 主机测试 **70/70**。541.51 s 和 544.99 s 通过。545.01 s 不通过。覆盖低于起点、上限、E 以自身起点判定、原默认路径和 P2 CPU 拒绝逻辑。[顶层测试](test-kit.txt) · [round 测试](test-round.txt) · [完整 diff](v2.1.2-llvm.diff) · [kit SHA-256](KIT-SHA256SUMS)
