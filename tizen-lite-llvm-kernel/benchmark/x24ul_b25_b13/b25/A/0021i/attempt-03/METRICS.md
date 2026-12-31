- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 116.10 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=871 requested_start_present=0 intervals=628 / pre_userspace_us=3090900 userspace_us=117024365 finish_us=120115265
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030401] Memory: 787040K/1572864K available (9183K kernel code, 771K rwdata, 2776K rodata, 400K init, 3946K bss, 471328K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 106 个，lsmod 合计范围 27,746,304.00 [27,746,304.00, 27,746,304.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,101,936.00 [1,101,936.00, 1,101,936.00] |
| MemAvailable | 517,648.00 [509,144.00, 519,868.00] |
| Slab | 70,756.00 [70,536.00, 73,760.00] |
| SReclaimable | 15,844.00 [15,820.00, 19,168.00] |
| SUnreclaim | 54,720.00 [54,592.00, 55,004.00] |
| KernelStack | 9,896.00 [9,828.00, 9,956.00] |
| PageTables | 14,072.00 [13,796.00, 14,160.00] |
| VmallocUsed | 未验证 |
| Percpu | 880.00 [880.00, 880.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 30,840.00 [21,900.00, 34,196.00] |
| vd_memps TOTAL PSS | 457,482.00 [452,669.00, 476,793.00] |
| zram | 24,508.00 [24,368.00, 24,744.00] |
| 采集者 PSS | 3,097.00 [3,072.00, 3,099.00] |
| GPU/显示映射 PSS | 228.00 [228.00, 228.00] |
| D1 | 478,725.00 [474,089.00, 497,913.00] |
| vd_memps MemUsed | 767,552.00 [760,168.00, 785,880.00] |
| Netflix PSS | 65,896.00 [65,770.00, 65,913.00] |
| vd_memps MemUsed − Netflix PSS | 701,782.00 [694,264.00, 719,984.00] |
| MemTotal − MemFree | 768,032.00 [760,396.00, 786,036.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.09%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)

native-home 近似启动时刻 3.272 s（PID 470，/proc starttime 818 tick）。[B P2 原始进程采样](B-P2-t0.txt.gz)。
