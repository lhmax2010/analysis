- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 117.02 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=871 requested_start_present=0 intervals=628 / pre_userspace_us=3055983 userspace_us=108840296 finish_us=111896279
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030524] Memory: 787040K/1572864K available (9183K kernel code, 771K rwdata, 2776K rodata, 400K init, 3946K bss, 471328K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 106 个，lsmod 合计范围 27,746,304.00 [27,746,304.00, 27,746,304.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,101,936.00 [1,101,936.00, 1,101,936.00] |
| MemAvailable | 512,040.00 [502,104.00, 513,656.00] |
| Slab | 70,292.00 [70,116.00, 73,388.00] |
| SReclaimable | 15,820.00 [15,792.00, 19,124.00] |
| SUnreclaim | 54,416.00 [54,264.00, 54,604.00] |
| KernelStack | 9,920.00 [9,816.00, 9,948.00] |
| PageTables | 14,136.00 [13,968.00, 14,228.00] |
| VmallocUsed | 未验证 |
| Percpu | 912.00 [912.00, 912.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 27,668.00 [18,560.00, 31,040.00] |
| vd_memps TOTAL PSS | 464,327.00 [459,593.00, 484,304.00] |
| zram | 25,268.00 [24,916.00, 25,616.00] |
| 采集者 PSS | 3,129.00 [3,110.00, 3,133.00] |
| GPU/显示映射 PSS | 228.00 [228.00, 228.00] |
| D1 | 486,480.00 [481,850.00, 505,966.00] |
| vd_memps MemUsed | 775,428.00 [767,192.00, 792,896.00] |
| Netflix PSS | 68,353.00 [68,210.00, 68,392.00] |
| vd_memps MemUsed − Netflix PSS | 707,218.00 [698,848.00, 724,504.00] |
| MemTotal − MemFree | 775,208.00 [767,472.00, 793,508.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.02%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)

native-home 近似启动时刻 3.148 s（PID 438，/proc starttime 787 tick）。[B P2 原始进程采样](B-P2-t0.txt.gz)。
