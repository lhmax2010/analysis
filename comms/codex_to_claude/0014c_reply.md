# 0014c · HyperUART on .26, 20261222.3

| Step | Finding | Evidence |
| --- | --- | --- |
| 1 | `vdlinux-usb-modules-perf` owns the HyperUART scripts. The selector reads 0 and developer mode 1 exits early. The scripts and hotplug rule require `huart0`. The attached ASIX adapter is `huart10`, down. | [Startup](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/01_path.md) |
