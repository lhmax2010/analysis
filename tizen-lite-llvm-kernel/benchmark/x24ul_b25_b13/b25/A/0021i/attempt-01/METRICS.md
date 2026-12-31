- [A-HDMI1-bitmap.txt](A-HDMI1-bitmap.txt) · X keycode=371; evdev=363; device=/dev/input/event1; name=wt61p807 rc device / event0 MTK IRTX Transmitter word[11]=0x00000000 mask=0x00000800 supported=False
- [A-HDMI1-injection.txt](A-HDMI1-injection.txt) · INJECTION_UPTIME / 117.06 / HDMI1_PRESS_RELEASE / done
- [A-HDMI1-before-C.txt](A-HDMI1-before-C.txt) · CURRENT_SOURCE_RC / 0 / CURRENT_SOURCE / [memory] memory/eden/source/current_source = String: {"source_type":"tv-service","uuid":"SOURCE_TYPE_HDMI1"}
- [D-summary.txt](D-summary.txt) · units=871 requested_start_present=0 intervals=629 / pre_userspace_us=4019216 userspace_us=114169073 finish_us=118188289
- [A-kernel-memory-line.txt](A-kernel-memory-line.txt) · source=dmesg (A-early-kernel.txt) / [    0.030547] Memory: 787040K/1572864K available (9183K kernel code, 771K rwdata, 2776K rodata, 400K init, 3946K bss, 471328K reserved, 303104K cma-reserved, 225280K highmem)
- 模块 106 个，lsmod 合计范围 27,746,304.00 [27,746,304.00, 27,746,304.00] B。[模块明细](modules-per-sample.csv)

| 内存指标 | 中位数 [最小, 最大]，KiB |
| --- | --- |
| MemTotal | 1,101,936.00 [1,101,936.00, 1,101,936.00] |
| MemAvailable | 518,516.00 [510,504.00, 519,288.00] |
| Slab | 71,132.00 [70,968.00, 74,556.00] |
| SReclaimable | 16,452.00 [16,372.00, 20,104.00] |
| SUnreclaim | 54,600.00 [54,452.00, 54,864.00] |
| KernelStack | 10,116.00 [10,016.00, 10,136.00] |
| PageTables | 14,700.00 [14,552.00, 14,824.00] |
| VmallocUsed | 未验证 |
| Percpu | 912.00 [912.00, 912.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 33,704.00 [26,208.00, 36,944.00] |
| vd_memps TOTAL PSS | 427,693.00 [422,647.00, 445,606.00] |
| zram | 40,496.00 [40,160.00, 40,696.00] |
| 采集者 PSS | 2,082.00 [2,073.00, 2,084.00] |
| GPU/显示映射 PSS | 232.00 [232.00, 232.00] |
| D1 | 465,903.00 [461,030.00, 483,461.00] |
| vd_memps MemUsed | 772,016.00 [765,136.00, 792,704.00] |
| Netflix PSS | 65,217.00 [64,961.00, 65,262.00] |
| vd_memps MemUsed − Netflix PSS | 707,055.00 [699,929.00, 727,442.00] |
| MemTotal − MemFree | 772,444.00 [765,232.00, 792,324.00] |
| CSAccount PSS | 0.00 [0.00, 0.00] |

B600 vd_memps PSS 对 C600 smaps 全量 PSS 的差为 -0.17%。
[D1 分项](d1.csv) · [采集者 PID](d1-collector-processes.csv) · [设备映射](c600-device-pss.csv) · [可执行映射](c600-executable-pss.csv)

| 跑分 | 中位数 [最小, 最大] |
| --- | --- |

[B 进程 PSS 前 20](B-top20-pss.csv) · [C 进程 PSS](rollups.csv) · [B P2](B-P2.txt) · [E P2](E-P2.txt)

native-home 近似启动时刻 3.212 s（PID 430，/proc starttime 803 tick）。[B P2 原始进程采样](B-P2-t0.txt.gz)。
