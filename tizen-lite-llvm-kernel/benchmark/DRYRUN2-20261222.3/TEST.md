# 0015 Update 2 • TEST and rollback, written before changes

One DRYRUN boot on .26, 20261222.3. No image run, tuner, Factory, HyperUART, package install, benchmark execution, signing change, developer-mode change or persistent network change. No writes to USB. All artifacts go to the workstation. Remote shell commands are scoped to `sdb -s 192.168.108.26:26101`.

1. `sdb -s 192.168.108.26:26101 root on` for privileged collection, reboot and temporary filtering. Undo with `sdb -s 192.168.108.26:26101 root off` and verify UID 5001. Run `/usr/sbin/reboot` once. No inverse or persistent change. Require new boot ID and same BUILD_ID. Capture dmesg immediately, then current boot journal and iomem. The early kernel log is a boot receipt. No benchmark memory sampling or cache drops.
2. Read the live TCP peer and rules before any insertion. SDB is via eth0 from 192.168.107.10, outside 192.168.108.0/24. The requested DROP alone would cut the control channel. First allow only replies from TCP 26101 on eth0 to that host and verify rule hits. Put the requested IPv4 drop immediately behind this exception. Refuse duplicates. If insertion is refused, undo partial changes and use no other isolation mechanism. No firewall flushes, policy, DNS or route changes.

```sh
/sbin/iptables -I OUTPUT 1 -o eth0 -d 192.168.107.10/32 -p tcp --sport 26101 -j ACCEPT
/sbin/iptables -I OUTPUT 2 ! -d 192.168.108.0/24 -o eth0 -j DROP
/sbin/ip6tables -I OUTPUT 1 -o eth0 -j DROP
```

Undo by exact rule only, removing only successfully inserted rules. Restore before F and on abort. Reapply the same test after F if supported and remove again for handoff. Confirm original OUTPUT chains and SDB. Test outside reachability with a limited ping to 1.1.1.1 and compare firewall counters. No other isolation methods.

```sh
/sbin/ip6tables -D OUTPUT -o eth0 -j DROP
/sbin/iptables -D OUTPUT ! -d 192.168.108.0/24 -o eth0 -j DROP
/sbin/iptables -D OUTPUT -o eth0 -d 192.168.107.10/32 -p tcp --sport 26101 -j ACCEPT
```

3. Only as owner with no existing Cobalt session, test `app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=LXb3EKWsInQ"`. Undo own launch with `app_launcher -t com.samsung.tv.cobalt-yt` and check process exit. Record any additional manifest-backed variant and its undo before testing it. No account, playback preference or application setting edits.
