- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 118.36 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=887 requested_start_present=0 intervals=644 / pre_userspace_us=3053826 userspace_us=117574361 finish_us=120628187
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030519] Memory: 787232K/1572864K available (9076K kernel code, 770K rwdata, 2708K rodata, 384K init, 3945K bss, 471136K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 108 个，lsmod 合计范围 27,779,072.00 [27,779,072.00, 27,779,072.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,102,112.00 [1,102,112.00, 1,102,112.00] |
| MemAvailable | 495,924.00 [486,688.00, 497,304.00] |
| Slab | 72,720.00 [72,652.00, 76,060.00] |
| SReclaimable | 17,532.00 [17,508.00, 21,204.00] |
| SUnreclaim | 55,136.00 [54,856.00, 55,344.00] |
| KernelStack | 10,228.00 [10,148.00, 10,280.00] |
| PageTables | 14,960.00 [14,880.00, 15,116.00] |
| VmallocUsed | 未验证 |
| Percpu | 912.00 [912.00, 912.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 21,060.00 [10,096.00, 22,156.00] |
| vd_memps TOTAL PSS | 480,108.00 [475,069.00, 499,431.00] |
| zram | 27,432.00 [27,112.00, 27,640.00] |
| 采集者 PSS | 3,125.00 [3,109.00, 3,129.00] |
| GPU/显示映射 PSS | 232.00 [232.00, 232.00] |
| D1 | 504,191.00 [499,351.00, 523,398.00] |
| vd_memps MemUsed | 807,580.00 [799,800.00, 824,504.00] |
| Netflix PSS | 69,376.00 [69,276.00, 69,382.00] |
| vd_memps MemUsed − Netflix PSS | 738,296.00 [730,418.00, 755,228.00] |
| MemTotal − MemFree | 807,836.00 [800,136.00, 825,664.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.11%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)
