# Issues 112–123 独立审查与验收复核

审查日期：2026-10-29，Asia/Shanghai。

结论：现有证据不能支持“12 票已全部完成现代 Windows 验收”的结论。实现中确认了生产接线、审批入口、环境验证和跨进程合同缺陷；安装记录存在空场景写 passed、失败轮次写 incomplete、外层命令失败和未完成场景关票的问题。建议按原票规则重新评估关闭状态，修复后追加复验记录。

本轮执行独立审查与隔离最小复现，没有重做完整安装验收，没有调用真实模型，没有修改产品代码或历史验收记录，也没有重开或修改既有功能票。

## 固定范围与方法

| 仓库 | 审查提交 | 实现 diff 起点 |
| --- | --- | --- |
| Orbit-Crew/iDeer | b885014730dfae067998d60f40fdee16b68bb1b4 | 3113ddb7b |
| Orbit-Crew/iDeer-Desktop | 22d968f8363a2609c48970eabbaacaac557a65bf | 78731f0 |

主工作区落后于交接锚点，因此读取独立固定副本。检查了12份 issue 正文和关闭评论、12份安装补记、原始结果与命令记录、驱动、服务端附记与 policy。code-review 技能的 Standards / Spec 两轴由两个独立子代理完成；下文保留两轴结论，不将重复出现的撤销缺陷重复计票。

机器核对结果见 [逐票审计快照](2026-10-29-issues-112-123-audit.json)。完整审查脚本、两轴笔记和最小复现保存在本工作区忽略目录 `.cache/`，没有作为产品提交。

## Standards

独立规范轴发现2个具体合同缺陷，未新增启发性代码气味结论。

1. **P1，SkillSection 持续重载并覆盖编辑。** [SkillSection.tsx:57](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/src/renderer/src/components/SkillSection.tsx#L57) 每次渲染重建两个 fallback API。它们变化会重建 reload，重新触发 effect，list 结果又设置新数组并触发渲染。生产父组件没有提供稳定注入函数。循环会覆盖未保存偏好，并反复占用单槽 IPC。安装证据中的 SKILL_SCRIPT_BUSY / SKILL_PREFERENCE_BUSY 与该链一致。现有技能 UI 测试只做静态 HTML 渲染，没有运行 effect。独立 Electron 挂载复现受本机启动异常影响，未取得动态结果；此发现依据明确的 React 依赖链及既有运行证据。[跟踪 Desktop #40](https://github.com/Orbit-Crew/iDeer-Desktop/issues/40)。

2. **P2，撤销授权回包不匹配。** [runtime.ts:829](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/src/main/runtime.ts#L829) 强制响应包含 authorizations，而 [desktop.py:550](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/local-runtime/core/desktop.py#L550) revoke 返回 `{revoked: bool}`。实际撤销可能已落库，界面仍报 SKILL_SCRIPT_FAILED 并保留旧行。安装驱动已留 candidate finding，但没有完成真实成功链。主审使用固定候选真实 RuntimeProcess 解析代码和模拟子进程回包，复现成功撤销形状被拒绝。[跟踪 Desktop #41](https://github.com/Orbit-Crew/iDeer-Desktop/issues/41)。

没有确认其他文档化架构硬违规。异步授权路由直接同步 read_bytes 仅保留为观察，未测量影响，未据此新增缺陷票。

规范轴共2项，最严重项为偏好重载循环。

## Spec

独立规格轴确认4项问题，逐项对照原 issue 要求。

1. **P1，生产 Gateway 没有接入本地取材 broker。** #116 要求 Server 编排并由设备授权取材，#118 要求生成可阅读 Wiki。[knowledge_seam.py:45](https://github.com/Orbit-Crew/iDeer/blob/b885014730dfae067998d60f40fdee16b68bb1b4/backend/app/gateway/knowledge_seam.py#L45) 的生产工厂没有传 graph_broker_factory；Facade 默认保留 None，图谱生成、Wiki 生成及问答共享的 [graph_generation.py:243](https://github.com/Orbit-Crew/iDeer/blob/b885014730dfae067998d60f40fdee16b68bb1b4/backend/app/agentplatform/knowledge/graph_generation.py#L243) 随即返回 GRAPH_DEVICE_UNAVAILABLE。全仓没有找到生产补线。该问题阻断本地 Revision 的成功取材，影响 #116–#118 和 #119 的上游产物。四组 API 集成测试都覆盖替换真实 knowledge_facade，并注入 FakeBroker，所以没有验证生产接线。[跟踪 Server #169](https://github.com/Orbit-Crew/iDeer/issues/169)，[Gitea #66](https://gitea.com/TechCode/iDeer/issues/66)。

2. **P1，设备审批入口不可达。** #122 要求“默认不执行；有效授权才执行”，并完成代表脚本和记住授权。[platform_chat.py:432](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/local-runtime/core/platform_chat.py#L432) 只投影 local.files.write，过滤脚本及知识取材审批；Desktop 模式没有可决定请求的 tray UI。缺入口是产品问题，不能只归为 fixture dependency。现有 signed-wire 测试直接签发同意，真实执行测试预写 registry.remember，都绕过用户审批。[跟踪 Desktop #39](https://github.com/Orbit-Crew/iDeer-Desktop/issues/39)。

3. **P1，缺少声明的环境依赖仍放行执行。** #122 AC1 原文为“设备离线或依赖不符明确不可用不跨环境降级”。[skill_script.py:443](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/local-runtime/core/skill_script.py#L443) 只核对目标和 OS，dependencies/software/tools/data 只用于指纹。Server [skill_script_execution.py:99](https://github.com/Orbit-Crew/iDeer/blob/b885014730dfae067998d60f40fdee16b68bb1b4/backend/app/agentplatform/resources/skill_script_execution.py#L99) 只核对目标，未核对声明 OS 及依赖。隔离复现声明 python>=999 和不存在的软件、工具、数据，仍得到 completed、executor_calls=1。使用 FakeExecutor 只证明门控放行，没有声称在真实 Windows 执行了脚本。[跟踪 Server #170](https://github.com/Orbit-Crew/iDeer/issues/170)，[Gitea #67](https://gitea.com/TechCode/iDeer/issues/67)。

4. **P2，设备脚本撤销成功仍被当失败。** 与 Standards 第2项相同，违反 #122 “能审批、记住和撤销授权”。共用 Desktop #41，不重复立票。

规格轴共4项，最严重项为生产取材、设备审批和环境门控缺失。

## 主审补充的实现发现

**P1，#115 发布预览字段断裂。** Server [local_publish.py:224](https://github.com/Orbit-Crew/iDeer/blob/b885014730dfae067998d60f40fdee16b68bb1b4/backend/app/agentplatform/knowledge/local_publish.py#L224) 使用 destination.display_name。Runtime 的 publish_local_revision 原样转发 destination，Electron [runtime.ts:537](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/src/main/runtime.ts#L537) 却要求 displayName，因而在打开确认框前拒绝 KNOWLEDGE_PUBLISH_FAILED。与安装 exec-r11 只见 preview GET、没有确认 POST 或上传的事实吻合。固定 RuntimeProcess 的真实解析代码加生产回包形状已复现此拒绝。现有 Runtime fixture 本身使用 snake_case，未连接到 Electron 的成功解析路径。[跟踪 Desktop #42](https://github.com/Orbit-Crew/iDeer-Desktop/issues/42)。

## 安装记录的真实性与可复验性

### 原始逐票矩阵

下表严格读取归档 result.json 的场景状态，不把 HTTP 状态或领域任务状态当验收 verdict。

| Issue | 原始整轮状态 | Txx-01 / 02 / 03 / 04，122另有05 | 外层命令退出码 |
| --- | --- | --- | --- |
| 112 | incomplete | passed / passed / incomplete / passed | 1 |
| 113 | incomplete | unexecuted / unexecuted / unexecuted / unexecuted | 1 |
| 114 | incomplete | incomplete / passed / incomplete / incomplete | 1 |
| 115 | incomplete | passed / unexecuted / unexecuted / unexecuted | 1 |
| 116 | incomplete | incomplete / incomplete / passed / incomplete | 1 |
| 117 | incomplete | passed / passed / incomplete / passed | 1 |
| 118 | failed | unexecuted / unexecuted / unexecuted / unexecuted | 1 |
| 119 | incomplete | incomplete / passed / incomplete / passed | 1 |
| 120 | passed | passed / passed / passed / passed | 1 |
| 121 | incomplete | passed / incomplete / passed / passed | 1 |
| 122 | incomplete | incomplete / passed / passed / passed / incomplete | 1 |
| 123 | failed | unexecuted / unexecuted / unexecuted / unexecuted | 1 |

49个场景共21个 passed、13个 incomplete、15个 unexecuted。整轮为9个 incomplete、2个 failed、1个内层 passed。#120仍有两个 model-echo 子例明确 unexecuted，外层命令也没有成功；不能将此概括成没有任何保留项的全 passed。

### P1，报告与原始结果矛盾

- #118 [补记:42](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/docs/acceptance/issue-118/installed-20261029.md#L42) 将 T118-03、T118-04 写 passed；[原始结果](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/docs/acceptance/issue-118/evidence/installed-20261029/result.json#L114) 对应 cases 为空且均为 unexecuted，整轮 failed，错误为 Timeout: wiki refusal alert。截图也只显示 GRAPH_DEVICE_UNAVAILABLE 的跳过页，没有成功 Wiki 正文。本地可见后续轮同样失败，未找到支持补记断言的成功原件。
- #123 补记 T123-01 写 incomplete，归档为 unexecuted，整轮 failed，存在读取 undefined.detail 的 TypeError。补记称 T123-02..04 在后续执行，但仓库没有收录该后续证据。只读检查本地后续轮也没有发现三场景成功，不能把未来计划当完成记录。
- #113 补记 T113-01 为 incomplete，归档为 unexecuted。已执行的三个409拒绝可单独采信，但不能因此把整个 chat/run 场景改为已执行。
- #115 T115-01、#119 T119-04、#120 T120-04、#121 T121-01/04、#122 T122-02/03/04 均存在场景 passed 与子例 unexecuted 混合。部分子例可能是辅助观测，必须先映射到原规格必需项，不能一律忽略。

这些纠错与重评义务由 [Server #171](https://github.com/Orbit-Crew/iDeer/issues/171)、[Gitea #68](https://gitea.com/TechCode/iDeer/issues/68) 跟踪。历史 JSON 和正文保持原样。

### P1，关闭规则没有满足

已读取全部12票原文与关闭评论。原文规定“必需场景失败/未执行/不完整不得关闭本票”，唯一明确后置的平台验证为 Win7。12票实际均已关闭，其中11份原始整轮不是 passed。关闭评论披露 staged 不等于获得对现代 Windows 必需项的豁免。

自动套件可以证明领域合同、隔离和泛型恢复机制，但不能自动抵消真实审批入口缺失、生产接线缺失及未执行的安装链路。应逐票核对可复用证据是否真正满足同候选、依赖、配置、环境和场景的条件，再重新评估关闭状态。未在本轮擅自重开旧票。

### P2，PowerShell 驱动错误使外层验收无法成功

[issue-120/run.ps1:42](https://github.com/Orbit-Crew/iDeer-Desktop/blob/22d968f8363a2609c48970eabbaacaac557a65bf/scripts/acceptance/issue-120/run.ps1#L42) 未指定 UTF-8 就读取中文 JSON。独立复现使用 Windows PowerShell 5.1.26100.9711、默认 gb2312，读取同一归档文件：

```text
defaultRead: parsed=false, System.ArgumentException
utf8Read: parsed=true, status=passed
```

多份 command.error 与此一致，installed-scenarios 步骤甚至没有登记。12份 command.exitCode 全为1。server/proxy cleanup 的进程 ExitCode 全为 null；独立清理文件确实记录 credential removed=6、failures=[]，Gateway exited=true、proxy closed=true、remainingSockets=0，可证明对应清理事实，但不能据此填造进程退出码0。[跟踪 Desktop #43](https://github.com/Orbit-Crew/iDeer-Desktop/issues/43)。

### P2，证据结构、来源与净化仍有缺口

- 46条带 dependency 的未执行子例都有文字说明，但将补记去掉 Markdown 标记并折叠空白后，仍没有一条完整逐字匹配。交接文档所称“逐字一致”不成立。多数补记是摘要，不据此推断其依赖不存在。
- 14个 case.status 被写成 HTTP 数字。驱动把详情字段展开到 verdict 后，HTTP status 覆盖 passed，造成数据结构无法可靠汇总。另有领域任务状态与验收状态混用。审计快照保留原值，本报告的统计只使用 scenario.status。
- #116/#123 没有归档 request-summary.json 和 server-source-files.json。它们有顶层哈希和 ready 绑定，但缺本票逐文件证据，完整性比其他10票弱。
- 驱动逐字节核对必须区分 LF/CRLF。大多数记录在规范化换行后可匹配。#112和#123的历史驱动可在对应路径历史找到；#114/#118的记录 driverSHA256 未在当前版本及该路径可达历史中找到对应字节，应追加执行版本来源，不能只引用后来修改的驱动。
- 12份 ready 仍含 profile-A/profile-B settings 绝对路径；installation 仍含用户 AppData 临时安装路径，违反交接要求的“无 profile/appdata 引用”。对固定候选1315个 tracked docs 扫描，100个文本文件有 profile/AppData 路径引用，未发现 tracked 原始 profile 目录文件，也未命中私钥或非脱敏 token/password 字段标记。此扫描不等于穷尽式秘密检测；没有证据支持“泄露了有效凭据”的指控。

## 自动化覆盖声明核对

| 声明 | 找到的对应覆盖 | 不能由此推导的结论 |
| --- | --- | --- |
| #113 冻结版本检索 | Server test_local_knowledge_retrieval 的 LIVE/PINNED、绑定、dispatch/receipt；Runtime test_knowledge_search 的冻结片段、漂移、外人/未知 revision、签名回执 | 未执行的安装聊天和真实模型问答已完成。CHAT_NOT_FOUND 发生在建聊天阶段，不能仅凭引用 #37 SSE 和 #167 发布残留就断定同根因。 |
| #116–#119 图谱/Wiki | 领域/路由合同、来源与版本隔离、部分失败、导航边界有测试 | 四组集成 fixture 替换生产工厂，因此无法证明真实取材 broker 已接线或审批入口可用。 |
| #121 触发与冻结 | Server 匹配、上限1、可见性/闭包校验、旧Run V1、新Run V2；已收录 selection snapshot 与 applied audit | 快照证明选择与冻结，不独立证明模型工具目录已挂载内容或模型最终读到标记。 |
| #122 审批与恢复 | 内容/依赖指纹、signed-wire、泛型持久 outbox、旧身份不重传、ACK与持久账本 | 直接签同意或预写记住授权不证明 UI 可批准；泛型 outbox 不证明真实 Skill 完成、上传中断、Server重启、只补传不重做这一完整链。 |
| #123 T123-02..04 | 包/入口校验、未知依赖、版本下限、身份隔离、真实固定件 stdio echo、DENY优先、移除后不启动 | 安装版后续场景已经完成。固定件 server 自身实现 ../ 拒绝，也不能推广为任意 MCP 工具都受同一目录约束。 |

实际运行现有 Runtime 聚焦套件 `test_skill_script.py`、`test_connector_install.py`、`test_desktop_connectors.py`、`test_receipt_replay.py`，WSL 结果为 **37 passed、1 skipped，5.22s**。跳过项是 Windows junction 专项。这些结果是分层测试结果，不能写成安装应用或现代 Windows全场景通过。

聚焦套件的实际入口为固定 Desktop 副本目录下的以下命令：

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=local-runtime /home/neowyh/code/iDeer-Desktop/.venv/bin/python -m pytest local-runtime/tests/test_skill_script.py local-runtime/tests/test_connector_install.py local-runtime/tests/test_desktop_connectors.py local-runtime/tests/test_receipt_replay.py -q -p no:cacheprovider
```

独立复现入口为本工作区 `.cache/review-runtime-contracts.cjs`、`.cache/review-skill-environment.py`、`.cache/review-json-encoding.ps1`。前者通过 Node 加载固定 RuntimeProcess，第二个通过既有 WSL venv 运行，第三个须用 Windows PowerShell 5.1 对归档 #120 result.json 运行，才能验证默认 gb2312 与显式 UTF-8 的差异。

## 通过的独立核验

- 12票 installerSHA256 一致为 `5bb8fb587d25e1705cd21f7753d105c6d9c9f6abae46767b6fe9ead206f18ba2`。已对本地实际安装包重新计算，匹配。
- 12票 appASARSHA256 一致为 `2d1c60436a0bfc702dc29b3d5291caf92e3837c591620ea0cb4dce691efdc391`。已对本地实际 app.asar 重新计算，匹配。
- 12票 serverSourceSHA256 一致为 `3e8a3923ba727770b9cdcc98bf5f26bd38b95edf1ce283d2dee24bf52a1c5745`。10份归档清单各2195个 backend Python 文件，与 Git f77261ce blob 内容逐个比对，零缺失、零差异。该绑定只覆盖清单中的 Python 文件，不等于全部配置和部署依赖都相同。
- Server f77261ce 到 b885014 的 backend diff 为空，本轮发现的生产缺陷没有在这段记录合并中修复。
- Server治理前提通过，policy可解析，28对 agent 指引镜像同步；check_documents.py 为 **0 findings / 0 errors / 0 warnings**。
- 12份 Server report 的 policy SHA-256 与行数全部匹配；#113 为 `fc6c3cbb2714af52aa055ed40e8c5c461cfc8e5e93da7448de2e8bdcd1c95a67`、146行。指纹一致只能证明登记文件没变，不能证明内容结论正确。
- Server b885014 的 [E2E](https://github.com/Orbit-Crew/iDeer/actions/runs/40883103093)、[Lint/治理](https://github.com/Orbit-Crew/iDeer/actions/runs/40883102976)、[4组 Unit](https://github.com/Orbit-Crew/iDeer/actions/runs/40883102899)、[Frontend Unit](https://github.com/Orbit-Crew/iDeer/actions/runs/40883102856) 核心检查 success；backend-full/serial/coverage、frontend-core 等扩展项为 skipped，未改写为 success。
- Desktop PR #38 终头 d1cd994 的 [static-and-contract 与 windows-package](https://github.com/Orbit-Crew/iDeer-Desktop/actions/runs/40881575472) 均 success。workflow 的 push 仅覆盖 main，develop 合并头本身不自动跑该工作流，交接关于此边界的说明成立。
- Desktop #37 和 Server #167 仍 open。#37 中的15秒读超时/无重连路径仍在固定源码；#167未在指定后端树之后修复。本轮没有重新启动真实模型去复现这两个已知缺陷。

## 新缺陷索引与交付边界

交接中的类型化错误 envelope 观察仍成立。Server `_http_exception_payload` 仅保留白名单中的结构化 detail，新的 SCRIPT_* 类别会走 `str(detail)` 分支。安装驱动对这些403/409做的是 HTTP状态和类别文本匹配，没有证明客户端能读取结构化 `detail.code`。本报告没有把文本匹配写成完整 envelope 合同通过；此项保留为已知接口改进观察，未与环境放行缺陷混为同一根因。

| 工单 | 内容 |
| --- | --- |
| [Server #169](https://github.com/Orbit-Crew/iDeer/issues/169) / [Gitea #66](https://gitea.com/TechCode/iDeer/issues/66) | 生产图谱/Wiki 取材 broker 漏接线 |
| [Server #170](https://github.com/Orbit-Crew/iDeer/issues/170) / [Gitea #67](https://gitea.com/TechCode/iDeer/issues/67) | Skill 环境依赖未验证 |
| [Server #171](https://github.com/Orbit-Crew/iDeer/issues/171) / [Gitea #68](https://gitea.com/TechCode/iDeer/issues/68) | 安装证据冲突与关票规则重评 |
| [Desktop #39](https://github.com/Orbit-Crew/iDeer-Desktop/issues/39) | 脚本与知识取材审批入口缺失 |
| [Desktop #40](https://github.com/Orbit-Crew/iDeer-Desktop/issues/40) | 技能偏好/授权反复重载 |
| [Desktop #41](https://github.com/Orbit-Crew/iDeer-Desktop/issues/41) | 撤销回包不匹配 |
| [Desktop #42](https://github.com/Orbit-Crew/iDeer-Desktop/issues/42) | 知识发布目标名称字段不匹配 |
| [Desktop #43](https://github.com/Orbit-Crew/iDeer-Desktop/issues/43) | Windows PowerShell 读取 UTF-8 JSON 失败 |

立票前检索了两仓全状态近期工单、对应关键字和 Gitea 镜像。GitHub连接器写入返回403，随后使用已登录 gh 成功创建8票，Server3票按惯例同步Gitea。没有修改原功能票、既有验收记录或产品代码；本报告和审计快照尚未提交。修复与完整重新验收由上述工单承接。

