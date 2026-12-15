# Coreclr TEST-ONLY shelf kit

The operator can use this kit on Monday 14 December once PM approves the command and the Native GBS receipt shows both patched armv7l lanes passing with binary RPMs. Supply the Native `summary.json` pathname and its PM-verified SHA-256. The command checks the build.conf and SOS patch hashes, verifies the tested P4 head ledger, and compares the live head revisions and spec preimage before it creates the isolated client.

- The exact SOS patch changes one `ZeroMemory` destination in `src/SOS/Strike/disasm.h` to `(void*)this`. [Patch](../fix-clang22-disasm-nontrivial-memcall.patch)
- The spec change adds `Patch1001: fix-clang22-disasm-nontrivial-memcall.patch` after the existing `Source0` and adds `%patch -P 1001 -p1` after the existing `%setup -q -n %{name}-%{version}` in `%prep`. The command requires the tested 8.0.547301 spec and an available patch number. [Spec snippet](../coreclr-diagnostics.spec.snippet)
- The pending CL description begins with **TEST-ONLY – DO NOT SUBMIT**. [CL description](description.txt)

The Native paste block uses the operator's persistent client
`DEV-Toolchain-Tizen_Lite`. It reads the current user from `p4 -G info`. It creates
the client if absent, with that user as Owner, a fresh Root under
`/home1/chengkai/vd-tree/workspace/temp/` and two folder mappings. For an existing
client, it verifies the owner and checks that the client has no opened files.
It updates only Root and View and records the previous form in both
`previous-client.form` and the shelf receipt.

The server rejected the previous single-file View lines. The revised View follows the accepted folder mapping style and stays within diagnostics. The kit verifies both packaging file mappings before syncing the exact tested spec revision.
The sync uses `-f` for that file so an earlier sync under the old Root does not
skip writing the new local copy. The kit prints the exact commands and retains
the client and change forms. [P4 client](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_client.html) ·
[P4 sync](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_sync.html)

## Client form for PM review

For a new client, this is the exact submitted form with placeholders for the
fresh Root suffix. Owner comes from `p4 -G info`. An existing clean client
keeps its other fields and receives these Root and View values.
[Accepted Native folder View sample](../../hq_submission/evidence/20261215/native-20261215b-client-view.txt)

```text
Client: DEV-Toolchain-Tizen_Lite
Owner: hao.lin
Root: /home1/chengkai/vd-tree/workspace/temp/lite-coreclr-shelf-<UTC>-<suffix>/client
Description:
	Isolated Tizen Lite coreclr TEST-ONLY shelf.
LineEnd: unix
View:
	//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/... //DEV-Toolchain-Tizen_Lite/src/TIZEN/MAIN/TIZENPROD_Prj/INT/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/...
	//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/src/... //DEV-Toolchain-Tizen_Lite/src/TIZEN/MAIN/TIZENPROD_Prj/INT/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/src/...
```

The paste block supplies forms and resolves the paths, revision and CL in this command sequence.

```text
p4 -c DEV-Toolchain-Tizen_Lite client -i
p4 -c DEV-Toolchain-Tizen_Lite sync -q -f '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec#REV'
p4 -c DEV-Toolchain-Tizen_Lite change -i
p4 -c DEV-Toolchain-Tizen_Lite edit -c CL '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec'
p4 -c DEV-Toolchain-Tizen_Lite add -c CL '/WORKDIR/client/src/TIZEN/MAIN/TIZENPROD_Prj/INT/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/fix-clang22-disasm-nontrivial-memcall.patch'
p4 -c DEV-Toolchain-Tizen_Lite -G opened -c CL
p4 -c DEV-Toolchain-Tizen_Lite shelve -c CL '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec' '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/fix-clang22-disasm-nontrivial-memcall.patch'
p4 -c DEV-Toolchain-Tizen_Lite -G describe -S -s CL
```

The kit verifies the two actions before shelving and again in the shelved record.
The receipt contains the new shelved CL number. The pending CL and two files
stay open in the persistent client for operator follow-up. A later run requires
an empty opened-file list. If a command stops after allocating the CL, use the
printed CL and workdir to inspect the state before retrying. Copy the final
receipt header and JSON for the QB manifest generator. [P4 opened](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_opened.html) ·
[P4 shelve](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_shelve.html)

[Native paste block](native-coreclr-shelve-command.txt) · [SHA-256 manifest](SHA256SUMS) · [Embedded payload SHA-256](embedded-payload.sha256)
