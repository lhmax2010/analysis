# Image-size receipt · 12 December 2026

G 37564293 uses product 20261113.1. Official 38075781 and Custom 38075783 use products 20261211.1 and 20261211.4, respectively, with the same configurations as A′ and C′ and without `-moutline`. The `platform.img` differences are exact whole MiB, −27 MiB for Official and −25 MiB for Custom. `do_not_use.img` is the data image. Each `uImage` is 324 B larger than the corresponding kernel `Image` size in appendix B2. The two LLVM archive DTB entries have identical byte counts. G's staged receipt supplies only its staged `dtb.bin`.

| File | G (B) | Official (B) | Δ Official vs G (B, %) | Custom (B) | Δ Custom vs G (B, %) |
| --- | ---: | ---: | ---: | ---: | ---: |
| PERF tar.gz | 1,806,199,092 | 1,775,590,944 | -30,608,148 (-1.69%) | 1,777,127,958 | -29,071,134 (-1.61%) |
| platform.img | 1,233,125,376 | 1,204,813,824 | -28,311,552 (-2.30%) | 1,206,910,976 | -26,214,400 (-2.13%) |
| data image | 1,118,674,944 | 1,118,445,568 | -229,376 (-0.02%) | 1,118,461,952 | -212,992 (-0.02%) |
| systemrw.img | 1,630,208 | 1,630,208 | 0 (0.00%) | 1,630,208 | 0 (0.00%) |
| dtb.bin | 1,564,672 | 1,564,672 | 0 (0.00%) | 1,564,672 | 0 (0.00%) |
| dtb_RW.bin | — | 1,564,672 | — | 1,564,672 | — |
| factory_peq.img | 589,824 | 589,824 | 0 (0.00%) | 589,824 | 0 (0.00%) |
| uImage | 12,218,608 | 11,348,968 | -869,640 (-7.12%) | 11,085,240 | -1,133,368 (-9.28%) |
| zImage | 5,664,248 | 5,326,504 | -337,744 (-5.96%) | 5,222,032 | -442,216 (-7.81%) |

## Raw receipt

```text
G 37564293 staged updateSU2E: data.img 1118674944, dtb.bin 1564672, factory_peq.img 589824, platform.img 1233125376, systemrw.img 1630208, uImage 12218608, zImage 5664248; PERF tar.gz (20261113.1) 1806199092.
38075781-20261211.1 archive 1775590944: do_not_use.img 1118445568, dtb.bin 1564672, dtb_RW.bin 1564672, factory_peq.img 589824, platform.img 1204813824, systemrw.img 1630208, uImage 11348968, zImage 5326504.
38075783-20261211.4 archive 1777127958: do_not_use.img 1118461952, dtb.bin 1564672, dtb_RW.bin 1564672, factory_peq.img 589824, platform.img 1206910976, systemrw.img 1630208, uImage 11085240, zImage 5222032.
```
