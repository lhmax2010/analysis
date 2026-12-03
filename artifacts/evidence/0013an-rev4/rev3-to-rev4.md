# Owner reconciliation, 2 December

GCC ownership used G1 NEVRA + checksum-verified GCC snapshot filelists. Official ownership used the verified PQnb3T index. Doc 06 keeps the earlier published compiler-marker status. These path pairs measure installed section sizes and can include different source revisions. Both image censuses passed the retained path and SHA checks. A published-path assignment is listed separately from a digest match in owner-evidence.tsv.

| Source package | Rev3 matched / GCC only / Official only / missing .text | Rev4 same columns |
|---|---:|---:|
| boot-sound | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| libtv-player | 0 / 2 / 0 / 0 | 2 / 0 / 0 / 0 |
| ppi-display-control | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| request-support | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| remote-management | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| smarthub-connection-test | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| display-control-impl-sec | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| org.tizen.UsbSyncDisplay | 0 / 9 / 0 / 0 | 9 / 0 / 0 / 0 |
| capi-mva-contextfw | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| capi-stt-wrapper-tv | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| capi-va-policy-tv | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| capi-voice-source-manager-tv | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| SZDrv_tools | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| nvt-pba-interface | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| vdlinux-usb-modules | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| streaming-accelerator | 0 / 3 / 0 / 0 | 3 / 0 / 0 / 0 |
| feature-config-daemon | 0 / 2 / 0 / 0 | 2 / 0 / 0 / 0 |
| mdnsresponder | 1 / 2 / 0 / 0 | 3 / 0 / 0 / 0 |
| libav-common | 0 / 2 / 0 / 0 | 2 / 0 / 0 / 0 |
| gst-plugins-httpdemux | 0 / 2 / 0 / 0 | 2 / 0 / 0 / 0 |
| luabind | 0 / 1 / 0 / 0 | 1 / 0 / 0 / 0 |
| soc-ir-interface | 2 / 0 / 0 / 0 | 2 / 0 / 0 / 0 |
| lib-ndp-pq-interface-tv | 0 / 1 / 0 / 0 | 0 / 1 / 0 / 0 |
| soc_vendor-user-bins | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 |
| gst-plugins-dash | 0 / 4 / 0 / 0 | 4 / 0 / 0 / 0 |
| iotivity | 0 / 8 / 0 / 0 | 8 / 0 / 0 / 0 |
| org.tizen.webserver | 0 / 3 / 0 / 0 | 3 / 0 / 0 / 0 |

Doc 07 keeps the same 480 paths and byte ranks. Unknown owners changed from 382 to 31. Historical cause labels are unchanged.

### soc-ir-interface

| ELF path | GCC .text B | Official .text B | Delta B | Official owner basis |
|---|---:|---:|---:|---|
| /prd/usr/lib/libir.so | 13208 | 32380 | 19172 | RPM_FILE_DIGEST |
| /prd/usr/lib/libir.so.1 | 13208 | 32380 | 19172 | RPM_FILE_DIGEST |

Rev3 paired two paths, 26,416 → 64,760 B (+38,344 B, +145.15%). Rev4 pairs 2 paths, 26,416 → 64,760 B. A source or flag attribution requires the corresponding compile and link records.
