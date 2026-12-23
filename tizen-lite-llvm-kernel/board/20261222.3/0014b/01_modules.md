# 1 · Board .26 tuner inventory

At uptime 6498.75 s on 20261222.3, boot `0893c57d-6e4f-48d0-b4d4-638670efa6e6`, both `/sys/module` and `/proc/modules` showed only **tztv_tuner_drv_atsc**, Live with zero references.

| Internal name | Installed path under `/lib/modules/linux/kernel/` | modinfo license | modinfo depends | Loaded |
| --- | --- | --- | --- | --- |
| tztv_tuner_drv_atsc | tztv_tuner_drv.ko | Proprietary | empty | yes |
| tztv_tuner_atsc | tztv_tuner.ko | GPL | tztv_tuner_drv-atsc | no |
| tztv_tuner_eu, tztv_tuner_isdb | absent from the installed module and product trees | unavailable | unavailable | no |

The live directory resolves to `/usr/lib/modules/6.12.60/kernel/`. The RPM inventory names regional files under `perf/`. The board supplies the two files above at the paths used by fastinit. The internal name, vermagic and SHA-256 identify the ATSC consumer for the single test.

Both `/usr/apps/fastboot/bin/fb.sh` and `fb_common.sh` line 64 launch `/usr/bin/fastinit` unless skipped. Its binary contains the tuner task and index paths. The installed `/prd/usr/bin/lists/index.json` lines 241–246 and `index_ew.json` lines 115–120 both specify the provider first and the consumer second. Which index ran at boot is unverified.

[On-board inventory and hashes](01_inventory.txt)
