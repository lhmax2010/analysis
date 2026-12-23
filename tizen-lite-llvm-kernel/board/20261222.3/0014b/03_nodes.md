# 3 · Tuner devices and the player count

**Board .26 has an unbound tuner platform device and no DVB frontend.** On boot `0893c57d-6e4f-48d0-b4d4-638670efa6e6` the pre-test and post-test checks at 6499.18 and 6666.47 s agree.

| Interface | Observation |
| --- | --- |
| `/sys/bus/platform/devices/tztv_tuner` | Present with compatible string `samsung,tztv-tuner`, matching the consumer's module alias. The device has no `driver` link. |
| `/dev/dvb/adapter0/` and `/sys/class/dvb/` | 18 entries for ATSC 3.0 demux and LMT, CA, demux, DVR, DVR HDR and TEMI. No frontend device or class entry. |
| `/dev/video50` and `/sys/class/video4linux/video50` | Absent. |
| `/prd/usr/lib/libtuner-control-impl-sec.so` | Board SHA-256 matched the pulled file. Its strings include `/dev/video50`, `/dev/dvb/adapter0/frontend` and `%s%d`. |

## Same-boot observations before the manual test

The original first-minute dlog on this boot includes `PrdTuner.cpp` reporting `frontend0 open err` at 5.980 s in PID 622. In PID 864 a retry count reached 149 at 37.821 s. At 38.780 s TVS reported one tuner for the antenna mode. At **38.917 s**, in PID 622, TID 2051, `tv_player_rm_get_number_of_tuner(473)` explicitly logged **get number of tuner = 0**. The next two player lines report `tuner_id[-1], tuner_num[0]` and `Invalid Tuner number[0]`.

A separate thread (1663) logged loading the tuner-control backend at 38.994 s, after the count was read. At 39.000 s it logged `tunerHandle :-1` on entry. The backend strings establish candidate paths. Which device that invocation attempted to open and exactly how the player derived zero remain unverified. The manual insertion test occurred much later on this boot.

[Device and library evidence](03_devices.txt) · [Same-boot dlog excerpts and source hashes](03_dlog.txt) · [Boot capture manifest](../0014a/A_raw_capture_sha256.txt)
