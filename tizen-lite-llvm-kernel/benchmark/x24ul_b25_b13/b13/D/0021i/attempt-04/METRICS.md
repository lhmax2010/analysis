- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 117.55 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=887 requested_start_present=0 intervals=647 / pre_userspace_us=2795802 userspace_us=107277361 finish_us=110073163
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030486] Memory: 787232K/1572864K available (9076K kernel code, 770K rwdata, 2708K rodata, 384K init, 3945K bss, 471136K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 108 个，lsmod 合计范围 27,779,072.00 [27,779,072.00, 27,779,072.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,102,112.00 [1,102,112.00, 1,102,112.00] |
| MemAvailable | 476,828.00 [466,504.00, 479,436.00] |
| Slab | 74,072.00 [73,944.00, 77,608.00] |
| SReclaimable | 17,904.00 [17,884.00, 21,596.00] |
| SUnreclaim | 56,060.00 [56,012.00, 56,332.00] |
| KernelStack | 10,532.00 [10,496.00, 10,572.00] |
| PageTables | 15,788.00 [15,732.00, 15,904.00] |
| VmallocUsed | 未验证 |
| Percpu | 896.00 [896.00, 896.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 22,028.00 [14,432.00, 25,340.00] |
| vd_memps TOTAL PSS | 455,286.00 [450,320.00, 473,053.00] |
| zram | 35,424.00 [35,108.00, 35,688.00] |
| 采集者 PSS | 2,056.00 [2,054.00, 2,061.00] |
| GPU/显示映射 PSS | 236.00 [236.00, 236.00] |
| D1 | 488,413.00 [483,716.00, 505,931.00] |
| vd_memps MemUsed | 807,172.00 [797,760.00, 823,096.00] |
| Netflix PSS | 67,034.00 [66,964.00, 67,061.00] |
| vd_memps MemUsed − Netflix PSS | 740,208.00 [730,726.00, 756,035.00] |
| MemTotal − MemFree | 807,808.00 [798,000.00, 823,220.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.16%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)

native-home 近似启动时刻 3.692 s（PID 505，/proc starttime 923 tick）。[B P2 原始进程采样](B-P2-t0.txt.gz)。
