# Coreclr TEST-ONLY shelf kit

The operator can use this kit on Monday 14 December once PM approves the command and the Native GBS receipt shows both patched armv7l lanes passing with binary RPMs. Supply the Native `summary.json` pathname and its PM-verified SHA-256. The command checks the build.conf and SOS patch hashes, verifies the tested P4 head ledger, and compares the live head revisions and spec preimage before it creates the isolated client.

- The exact SOS patch changes one `ZeroMemory` destination in `src/SOS/Strike/disasm.h` to `(void*)this`. [Patch](../fix-clang22-disasm-nontrivial-memcall.patch)
- The spec change adds `Patch1001: fix-clang22-disasm-nontrivial-memcall.patch` after the existing `Source0` and adds `%patch -P 1001 -p1` after the existing `%setup -q -n %{name}-%{version}` in `%prep`. The command requires the tested 8.0.547301 spec and an available patch number. [Spec snippet](../coreclr-diagnostics.spec.snippet)
- The pending CL description begins with **TEST-ONLY – DO NOT SUBMIT**. [CL description](description.txt)

The Native paste block is the single operator entry point. It opens two packaging files in a fresh two-file client rooted under `workspace/temp/`. It prints the commands with their actual argument values and retains the client form, change form, and shelf receipt. The literal command sequence below uses placeholders for the generated client, CL, verified spec revision and isolated local patch path. The paste block supplies the forms on standard input.

```text
p4 -c CLIENT client -i
p4 -c CLIENT sync -q '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec#REV'
p4 -c CLIENT change -i
p4 -c CLIENT edit -c CL '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec'
p4 -c CLIENT add -c CL '/WORKDIR/client/packaging/fix-clang22-disasm-nontrivial-memcall.patch'
p4 -c CLIENT -G opened -c CL
p4 -c CLIENT shelve -c CL '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/coreclr-diagnostics.spec' '//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics/packaging/fix-clang22-disasm-nontrivial-memcall.patch'
p4 -c CLIENT -G describe -S -s CL
```

The kit verifies the two actions before shelving and again in the shelved record. The pending CL and two files stay open in the isolated client for operator follow-up. If a command stops after allocating the CL, use the printed CL and workdir to inspect the partial state before a retry. Copy the final shelf receipt JSON for the QB manifest generator. [P4 opened](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_opened.html) · [P4 shelve](https://help.perforce.com/helix-core/server-apps/cmdref/current/content/CmdRef/p4_shelve.html) · [P4 describe](https://help.perforce.com/helix-core/server-apps/cmdref/current/Content/CmdRef/p4_describe.html)

[Native paste block](native-coreclr-shelve-command.txt) · [SHA-256 manifest](SHA256SUMS) · [Embedded payload SHA-256](embedded-payload.sha256)
