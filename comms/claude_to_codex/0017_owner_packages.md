# 0017 · Which package owns each remaining failure (read-only, ~15 min)

Goal: find out whether newer owner CLs already fix them. For that the PM needs, per item, the owning RPM and its VCS
(depot path#CL), from the board .26 (image 3, s99 tuner installed). No changes, no restarts, no Factory calls.

Items: kzram, bpftool (irq_storm), buds-conn-manager, ses-usb-installer@, aifw-data-manager, vdca-update,
security-emdaemon, app2sd-server, com.samsung.tv.context-aware-service, sshd, and the hid_samsung load order.

For each unit:
1. `systemctl show -p FragmentPath,ExecStart,ExecStartPre,ExecStartPost <unit>`; `rpm -qf` of the unit file AND of every
   executable/script it runs (first token of each Exec line); for each RPM: `rpm -q --qf '%{NAME} %{VERSION}-%{RELEASE} %{VCS}\n'`.
2. The failing file or condition in one line (from 0016: e.g. kzram0 missing, empVDCA.img missing, aifw daemon missing).
   If the missing file should come from another package, name the package that is expected to ship it (rpm -qf on a
   neighbour file, or grep the unit/script for the path) - do not guess, write "unknown" if not found.
hid_samsung: find WHO loads modules at boot and in what order: the unit/script that insmods/modprobes hid-samsung
(grep -rl 'hid-samsung\|hid_samsung\|usbhid' /etc /usr/lib/systemd /usr/lib/modules-load.d /lib/modules-load.d /usr/bin /usr/sbin
2>/dev/null as root, plus dmesg/dlog lines around 4.07 s), whether it uses insmod (no dependency resolution) or modprobe,
and the RPM + VCS of that script/list.

Output: one table `unit | owning RPM | VCS (path#CL) | failing file/condition | RPM expected to provide it (+VCS)`.
Reply in comms/codex_to_claude/0017_reply.md; raw output under tizen-lite-llvm-kernel/board/20261222.3/0017/.
