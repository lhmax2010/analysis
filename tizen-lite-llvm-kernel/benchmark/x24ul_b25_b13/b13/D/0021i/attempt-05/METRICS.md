- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 115.92 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=887 requested_start_present=0 intervals=645 / pre_userspace_us=3135094 userspace_us=117661462 finish_us=120796556
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030522] Memory: 787232K/1572864K available (9076K kernel code, 770K rwdata, 2708K rodata, 384K init, 3945K bss, 471136K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 108 个，lsmod 合计范围 27,779,072.00 [27,779,072.00, 27,779,072.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,102,112.00 [1,102,112.00, 1,102,112.00] |
| MemAvailable | 496,460.00 [487,568.00, 499,284.00] |
| Slab | 73,704.00 [73,472.00, 76,748.00] |
| SReclaimable | 17,548.00 [17,512.00, 21,000.00] |
| SUnreclaim | 55,972.00 [55,748.00, 56,196.00] |
| KernelStack | 10,220.00 [10,140.00, 10,268.00] |
| PageTables | 14,976.00 [14,908.00, 15,060.00] |
| VmallocUsed | 未验证 |
| Percpu | 880.00 [880.00, 880.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 24,072.00 [14,812.00, 25,988.00] |
| vd_memps TOTAL PSS | 483,530.00 [480,102.00, 503,081.00] |
| zram | 25,968.00 [25,736.00, 26,380.00] |
| 采集者 PSS | 3,092.00 [3,075.00, 3,100.00] |
| GPU/显示映射 PSS | 232.00 [232.00, 232.00] |
| D1 | 506,262.00 [503,154.00, 525,526.00] |
| vd_memps MemUsed | 803,140.00 [794,008.00, 821,900.00] |
| Netflix PSS | 65,618.00 [65,513.00, 66,847.00] |
| vd_memps MemUsed − Netflix PSS | 737,627.00 [728,390.00, 755,053.00] |
| MemTotal − MemFree | 803,636.00 [794,252.00, 821,880.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.01%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)

native-home 近似启动时刻 2.912 s（PID 433，/proc starttime 728 tick）。[B P2 原始进程采样](B-P2-t0.txt.gz)。
