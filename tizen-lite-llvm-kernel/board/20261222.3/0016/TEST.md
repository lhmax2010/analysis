# 0016 • Actions and undo

Target only `192.168.108.26:26101`, image 20261222.3, developer mode 1. No flash, Factory calls, mode, network, unit or signing-policy changes. A and B read-only. No service restarts. Read service, journal, kernel, USB and dlog evidence as needed with `sdb -s 192.168.108.26:26101 root on`. Undo with `sdb -s 192.168.108.26:26101 root off`, verify UID 5001. No board-side output files for A/B. Do not read or install a root-level or G/ RPM. The Part C command and rollback plan below preceded installation.

## C · Approved persistent change, only on .26

Capture the old RPM metadata and both deployed files with numeric owners to the workstation. GNU tar 1.17 lacks xattr support. ACLs and xattrs saved separately in metadata.txt via getfacl, xattr_view and ls -lnZ. Require exactly the two tuner files, absent perf staging directory, same package and scriptlets, named L/ MD5, matching vermagic and a byte-verified private backup. With SDB root enabled as above, issue the following once, checking the on-disk module hashes before reboot.

```sh
rpm -Uvh --force /opt/media/USBDriveA1/L/tztv-tuner-perf-0.0.08-1.armv7l.rpm
/usr/sbin/reboot
```

Keep s99 installed. No insmod or live unload. If rollback is separately authorized, use the workstation archive `/home/toolchain/Desktop/temp/input-backups/20261223/0016/undo-26-fa38fef9/deployed.tar` after checking its SHA-256 and target. Restore the two relative members under /lib/modules/linux/kernel with numeric owners, checking mode 0644 and the original security.SMACK64 value _ against metadata.txt, check the old hashes and reboot. File recovery alone does not restore RPM metadata. For full package rollback, require the matching original 14379278 RPM, then verify both original hashes after its scriptlets. No rollback requested or run.
