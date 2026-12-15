# Tizen Lite KantSU2E · 2026-12-11 PM 审核包

状态：PM 已批准每日命令，首次 Native 运行正确停在选版阶段，待确认每天首版的发布入口。Lite Clang 候选与源码补丁待 PM 审核。常规线隔离。

来源为本会话 2026-12-11 用户交接和后续的 Native 入口回传，原文另存于工作站。工作站测试覆盖父目录 403/404 不读 release、按数字序号选版、保留双架构原 XML、跨日变化、x86_64 独有 shelf 包、输出目录边界、坏 SHA 拒绝执行、真实 RPM 多段宏和 SRPM 索引哈希。以上不是 PM 审核回执。见 `SHA256SUMS`。

## 每日基线命令

12 月 11 日首次 Native 运行已验证 PRECEDENCE 父目录可列，但目录当时只发布了 `TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261117.2`。PM 已批准的 `7313349` 命令按预期在 `release-selection` 返回 HOLD（2）。操作员正在确认每天首版的实际发布入口。本轮未改动命令或其 payload。

把 `native-daily-command.txt` 的整个文件视为**一条**粘贴命令，替代旧审核稿。命令以 Bash heredoc 携带可审阅的 Python 源码，执行前校验 payload SHA-256。给操作员前，由 PM 审核整个粘贴块 SHA-256、payload SHA-256 和内嵌的 `source.lite.json`。无 GitHub 网络、P4、OBS 或 SDB 操作。对 Native 的写入仅限 `/home1/chengkai/vd-tree/manifest/lite/`。索引、锁、快照和临时归档都在这个目录下，不写入或重命名 `manifest/` 内其他条目，不迁移旧 workspace 文件。若父目录不是预期的实际目录，或 Lite 输出目录被符号链接重定向，则停止。

第一步从用户给出的父目录做无代理 GET。返回 403/404 时显示 `HOLD stage=release-index` 和 HTTP 状态，不尝试任何 release。成功后打印解析出的发布名单并保留原索引与完整名单，目录过长时只在终端展开最近 180 项，完整名单留档并可随压缩包回传。随后打印 `SELECTED` 与当天最小数字序号，之后才取该版文件。没有当天版本则显示 `HOLD stage=release-selection`，不回退到已知的 20261117.2 或 QB。发布日默认按 Native 本地时钟，终端显示日期和 UTC 偏移。当前命令不需要先创建 `source.json`，也不允许该文件覆盖内嵌发布源。

每个日快照含 armv7l 的 `base-manifest.xml` 和 `path-cl.tsv`、x86_64 的 `base-manifest.x86_64.xml` 和 `path-cl.x86_64.tsv`、发布 `build.xml` 与 build.conf、基线凭证和按架构的 D3 差异。aarch64 未读取。发布文件名中的 64 位 hex token 与实际 build.conf SHA-256 已知不同，命令只用 token 寻址，独立计算内容 SHA 并校验已知 @14404267 的发布哈希。首日 `previous_day=null`。以后对照最近一个已保存的较早日期，分别报告 Base 版本/URL、build.conf 内容 SHA/引用 CL 以及按 manifest 路径的新增、删除和 CL 变化。同日重跑不覆盖，若选中的首版或其内容变化，停止并保留先前快照供 PM 判定。

### 两份维护输入

基线 XML 存在 `/home1/chengkai/vd-tree/manifest/lite/baselines/YYYY-MM-DD/base-manifest.xml`。Lite 的有效 shelf 清单从 `/home1/chengkai/vd-tree/manifest/lite/shelve-manifest.txt` 读取，每行一项 `//depot/path/...@CL`。仅 PM / 操作员确认无适配 shelf 时才提供 0 字节文件。命令不写入活动清单，也不拷贝常规 930 行清单。

另用 `shelf-bases.tsv` 跟踪每个 shelf 每个源码包的实际适配基线。每行用 `shelf_scope`、`shelf_cl`、`project_path`、`source_package`、`adapted_base_cl`、`evidence`（适配制作时的只读回执或已审阅出处）。宜从实际制作该 TEST-ONLY shelf 的工作记录填写，不能把 `shelf_cl` 当作 `adapted_base_cl`。缺少该 shelf 的证据时标为 `missing_provenance`，不能标记当日无需重做。仅在两个架构都找不到该包时列为 `project_removed`，不会把仍在 x86_64 的包判为删除。CL 与当初适配不同则列为 `needs_readaptation` 并标明架构。D4 读不全时保留合格的 D1–D3，终端状态 3。发布源或基线校验出错则状态 2。

终端只回传精简摘要和有限长度的 zlib+base64 差异包。完整记录均留在 Lite 日归档。对于需要回传的大文件，可由 PM 确认 `source.json` 的 `return_snapshot` 和 `return_part`，然后用**同一**命令读回已归档的指定包。该模式默认打印不超过 180 个短分片，或指定单片。

## Lite Clang build.conf（PM 审核候选）

工作站已验证三份 conf 的 PM 哈希，并从 G GCC @14452502 到 Clang @14452507 的完整差异起草精确编辑配方。已生成候选文件、与 Lite GCC 的 diff 和双架构 RPM 凭证。三份原始 conf 不入库。仅供 PM 审核，最终由 HQ 提交。[候选与验证记录](candidate/README.md)

配方 JSON 包含 `donor_gcc_cl`、`donor_clang_cl`、两份 `donor_*_sha256` 和有序 `edits`。每个 edit 含 `group`（`toolchain_macros`、`clang_accel`、`dependencies`、`optflags` 或 `hooks`）、`before` 和 `after` 两段整行文本。上下文须唯一精确匹配。输入 GCC 更新时重新使用新凭证 SHA；若锚点变化则重审配方，不模糊套用。保留 `sec_buildconf`、`gcc_warning`、非目标架构的显式 Optflags 及无关的 Order。

生成前按 U1 的顺序提取所有有效 Macros 块，在 armv7l 和 x86_64 分别用 RPM 检查默认 Clang、GCC override、目标 Optflags 和有效的 prep/build/install 展开，确认原 hook 动作仍在，且新增受控 AR/CC 导出实际生效。在 armv7l 检查既有 `-mthumb` 只出现一次，不额外开启 U1 强制选项。对无法求值的条件停止并待真实输入核对。验证通过才生成候选 build.conf、diff 和展开凭证。只供 PM 审查，最终由 HQ 提交。

## LLVM 10.1 Base（只写方案，不执行）

首个 LLVM Lite QB 采用自己的 10.1 Base，复用 GCC QB 19641821 的
`tizen-10.1-base-standard_20261022.1`。已审计的 10.1 Base 20261210.3
已有 Clang 22.1.8-1.2、compiler-rt、libomp 和 clang-accel。先前 GBS
缺少的 85 项能力均属 Product，两份 Base 均无提供包，常规 Product 留存镜像
全部提供。须对 QB 的 20261022.1 快照和新 Product 复核。OBS Lite 迁移
不在首个 QB 的关键路径上，后续仍用下列五步引入常规 LLVM Base 的变更。
[证据和复核命令](repo_audit/README.md)

1. 确认内部 OBS 源项目、目标 Lite 隔离项目、可读的发布快照和授权。先仅核对项目与 package maintainer、配置和 build/publish 权限。不在 regular LLVM Base 上直接写，也不以旧项目名猜测 10.1 候选项目。用官方角色和流程说明作为参考。[OBS 协作方式](https://openbuildservice.org/help/manuals/obs-user-guide/cha-obs-best-practices-basics)
2. 固定 GCC `tizen-10.1-base-standard_20261210.3` 与 LLVM `tizen-10.0-base-dev-llvm-standard_20261113.1` 的两份完整 SRPM 源索引、源 RPM 文件及 SHA-256，并保留发布元数据。若只能读取二进制的 SOURCERPM 指针，可用来初筛，不据此宣称完整。包计数独立从权威源索引获得，851/852 的现有观测不能替代源索引。
3. 以源码包名、epoch、version、release 作全量 outer join；分列 GCC 独有、LLVM 独有、epoch/version 改动、同版 release 改动、同 EVR 内容不同及多版本。工作站工具 `base_srpm_delta.py` 固定双方 `path\tsha256` TSV 源索引，逐文件检查 SHA-256 和真实 SRPM header 后比较。不同 release 即列入同步评估；不假设一律覆盖 LLVM 专属补丁。若同 EVR 但 RPM 文件 SHA 不同，先核对 payload 和签名构建差异，再定位 spec/patch/source service 差异。LLVM 独有包不自动删除。
4. 在批准的 Lite 隔离测试项目，以 GCC 快照对应的 OBS **固定源码 revision** 为来源，逐包与现存的 LLVM spec、patch、服务及依赖合并，记录同版 release 差异的保留或同步理由。先验证 LLVM 工具链/运行库和基础依赖，再验证 TLS、认证、Rust 和其余包。OBS 的提交请求可以固定源 revision，避免审批期间分支漂移。该步只是草案，当前不执行提交请求或复制。[OBS 审查与固定源 revision](https://openbuildservice.org/help/manuals/obs-user-guide/cha-obs-request-and-review-system)
5. 按 armv7l 做依赖闭合、构建与 rootstrap/QB 输入验证，保留并核对 x86_64 依赖与构建结果。aarch64 不纳入工作范围。数据可用后按同日 Lite GCC/LLVM 对照，分离 QB 固有失败，确保同一产品基线再测性能、Size、Memory。最终交 PM/HQ 决策，不由本会话直接提交。

**待补**：已知 rust/cargo、openssl1.1/3、krb5、libcap、c-ares、libgcrypt、libgpg-error、libxcrypt、tzdata、xdgmime、hal-rootstrap-checker、qemu-linux-user-cross 是上游版本差异的线索，不是完整 SRPM 清单。两侧源索引和真实 SRPM 尚未收到，release-only 项不能从 851/852 或已知名单推断。

**GCC Lite QB 19619485**：更正后的 armv7l Build_Report 只有一个失败包 `coreclr-diagnostics-8.0.547301-37`（源 CL `12913071`）。实际错误是 Clang 的 `-Werror,-Wnontrivial-memcall`。已在公开 8.0.547301 tag 定位并验证 SOS 补丁。公开 tag 的两个 DAC private 头文件都没有该调用，第二个补丁待比对实际 Lite Source0 和原 OBS 补丁。[补丁、spec 草案和验证](coreclr-diagnostics/README.md)

## Regular → Lite shelf 只读对照

`shelf_mapping.py` 接收常规线 shelf 文本与单个 Lite repo XML，输出 TSV，列出项目存在且 CL 相同、存在但 CL 不同、明确缺失，或 depot 身份未确定。匹配按区分大小写的完整 depot 路径和目录边界。不按 basename 猜测。若真实 XML 使用相对 repo 名，可在确定前缀后传 `--depot-prefix`。比较的是 shelf 条目 CL 与 Lite manifest CL 的字面值，不推断原适配所基于的提交，也不检查 P4 实际改动文件。该工具只经工作站合成数据验证，尚未读 Native 真数据，不修改空的 Lite shelf 清单。
