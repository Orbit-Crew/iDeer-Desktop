# linz Agent、平台能力与应用行为盘点

日期：2026-10-30。本文供前端还原需求讨论使用，仅记录源码事实和待决策边界，不是实施授权，也不声称功能已运行验收。

## 来源与证据限制

原版固定为 [Neowyh/linz f88141bb3d3450a572fcc52e0f9b48a1e60d3b13](https://github.com/Neowyh/linz/tree/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13)，GitHub 默认分支 master 当前也指向该提交，package 版本 1.0.2。通过 GitHub 仓库树和具体源文件交叉核对调用链。平台对照来自本机 `G:/code/iDeer` 的可读源码；其 Git 元数据读取被拒，本文不能将该工作树绑定到一个已核验提交。

当前约束以 [iDeer #95](https://github.com/Orbit-Crew/iDeer/issues/95)、[建仓移植 #96](https://github.com/Orbit-Crew/iDeer/issues/96) 为需求来源，本仓的[移植记录](../porting.md)说明历史处理。Server 唯一编排、排除 Desktop 本地 Agent/多 Agent/办公室与任意 shell，是需要明确处理的范围边界。现有边界不自动证明人工浏览器、人工终端或办公室只读可视化永远不能加入；也不能因恢复外观，就视作批准恢复旧执行链。

本文没有安装依赖、启动原版、调用模型、执行脚本或验证桌面安装包。下文“已接线”只表示已找到静态调用链。

## 主要结论

“完整纳入”包含不同性质的工作。对话、Agent/Skill 管理、模型目录、长期记忆、MCP、定时任务等领域，iDeer 已有平台服务可对接，不能按原版本地实现全部再做一套。相反，原版本地 AgentEngine、Pi Session、Ollama 兜底和本地 cron 会恢复第二套编排，若要求照搬，必须修订现有范围。

应把“原版位置和操作习惯”“平台提供相同业务能力”“照搬原版本地执行实现”分别验收。三者不是同一个承诺。

## 能力与接线矩阵

| 能力 | 原版已确认事实 | Desktop / 平台现状与迁移判断 |
| --- | --- | --- |
| 普通对话与本机 AgentEngine | `chat:sendMessage` 调用 `AgentEngine.handleUserMessage`，加载本地数据库历史并进入 Orchestrator；不是纯远程平台客户端。[chat IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/chat.ipc.ts)、[AgentEngine](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/index.ts) | Desktop 的 `chat` 经 Runtime 使用平台 Thread/Run，当前有发送、流式恢复、停止、澄清回答和本机审批。恢复聊天交互不要求恢复 AgentEngine。[Desktop 合同](../../src/shared/desktop.ts)、[平台聊天说明](../platform-chat.md) |
| 默认 Agent 与协同调度 | 默认 `general`、`single`；Orchestrator 支持 `@` 直达、下拉指定 Agent、协同模式识别并并发执行专业 Agent，还包含 Agent 消息总线和状态变化。[chatStore](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/stores/chatStore.ts)、[Orchestrator](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/orchestrator.agent.ts) | 平台已有 subagent runtime 与调用配置。Desktop 创建会话必须指定平台 Agent，发送命令不含 `dispatchMode`。需要决定默认平台 Agent 映射、协同控件映射到哪个平台能力，以及切换是否新建会话；不能直接透传原版字符串后认为已完成。[Desktop 命令](../../src/shared/desktop.ts)、[平台 subagent 执行器](G:/code/iDeer/backend/packages/harness/deerflow/subagents/executor.py) |
| Pi coding agent | 有动态加载的 SDK、持久会话、事件流适配、自定义工具适配和主模型失败后的 Ollama 兜底。Pi 默认禁用原生工具，改用经过原版安全门的工具，不应把 Pi 等同于默认开放 bash。[运行器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/pi/agent-runner.ts)、[会话管理](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/pi/session-manager.ts) | Desktop 当前没有 Pi 引擎。若仅要求编程能力，应先评估平台 Agent/工具是否满足；若要求在 Desktop 直接运行 Pi，是编排边界变更，而非恢复一个输入框按钮。 |
| 内置、自定义 Agent 管理 | 原版有内置 Agent 覆盖/重置，自定义 Agent CRUD、导入导出、提示词/工具/关键字配置，并注册到本机 registry。[管理 IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/customAgents.ipc.ts) | Desktop 只有可用 Agent 目录和选择，未接管理接口。iDeer 已有 Agent 管理及 UUID-first Resource facade；迁移应复用平台身份、资源版本和权限，不另存一套同名本地 Agent。[平台 agents](G:/code/iDeer/backend/app/gateway/routers/agents.py)、[canonical resources](G:/code/iDeer/backend/app/gateway/routers/resources.py) |
| 模型供应商、密钥、模型设置 | 原版保存供应商、Base URL、模型、备用模型和工具轮数，提供 API Key 配置；密钥优先走 Electron safeStorage，源码也保留不可用时的明文兜底路径。[设置界面](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/SettingsModal.tsx)、[配置存储](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/store/app-config.ts)、[模型工厂](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/llm/index.ts) | 平台已有按权限过滤的模型目录，返回内容排除密钥。Desktop 没有模型设置管理桥。保留设置位置可以改为平台模型选择/状态；是否允许桌面私有密钥、谁可更改平台模型、配置作用域都需要决定。[平台模型接口](G:/code/iDeer/backend/app/gateway/routers/models.py) |
| Ollama | 原版有本地地址、模型名、启用开关、连通检查，并在不同运行路径中作为本地/备用模型。[SettingsModal](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/SettingsModal.tsx)、[LLM](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/llm/index.ts) | 是否保留“Server 不可用时仍在本机聊天”是新的离线产品承诺，不能当作现有平台模型目录的一项普通设置。若仅让 Server 使用受控 Ollama 模型，则仍需模型部署与访问边界决策，不能自动解释为桌面离线执行。 |
| 会话记忆与长期记忆 | 已确认的是本地消息历史、早期消息摘要压缩、Pi 会话持久化和自动压缩。原版树中未发现独立 memory 模块；这些证据不足以声称有完整的跨会话长期记忆管理。[上下文压缩](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/llm/context-compressor.ts)、[Pi 会话](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/pi/session-manager.ts) | iDeer 已有读取、增删改事实、导入导出、清理和配置/状态的记忆路由。Desktop 未接管理界面。应决定平台记忆展示和编辑范围，不能把导入原历史直接等同于导入账号长期记忆。[平台记忆](G:/code/iDeer/backend/app/gateway/routers/memory.py) |
| 自动任务 | 本地 node-cron 调度，读数据库任务，后台调用本机 AgentEngine，消息保存在 `auto_<taskId>` 对话，发送 Electron 通知，支持手动测试与同任务重入保护。[调度器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/scheduler/index.ts) | Desktop 未接。平台真实定时任务已有 CRUD、暂停/恢复、手动触发、cron 预览、执行记录和线程关联，是优先映射方向。需要决定任务在 Server 还是本机计时、桌面关闭/设备离线行为、设备任务是否等待上线、通知位置。[平台 scheduled_tasks](G:/code/iDeer/backend/app/gateway/routers/scheduled_tasks.py)、[scheduler service](G:/code/iDeer/backend/app/scheduler/service.py) |
| 模板广场 | 原版本地模板 CRUD、分类、变量提取、使用次数及模板编辑界面已有接线；不是仅静态推荐卡片。[模板 IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/templates.ipc.ts)、[模板页](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/pages/TemplatesPage.tsx) | Desktop 没有模板管理桥。平台已有 Workflow Resource，但“提示词模板”“工作流”“自动任务模板”语义不同，不能自动合并。需要决定模板是个人提示词资产还是受平台治理的共享资源，使用时预填还是立即发送。 |
| 办公室 | 原版确有 OfficeCanvas，加载 Agent roster，订阅状态和 Agent 间消息，将消息映射为访问工位、群体访问和人物状态；不是只一张装饰图片。[OfficePage](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/pages/OfficePage.tsx) | 当前合同排除本地 Agent 办公室。若要恢复，应先决定是平台 Run/subagent 的只读可视化，还是恢复原本本地团队运行。前者仍需事件语义映射和新范围，后者同时改变编排归属；平台 subagent 事件不保证逐项等同原消息总线。 |
| MCP 管理 | 原版有配置 CRUD、连接/断开、连接测试、工具枚举、模板、Python/CATIA/Abaqus 探测，连接在本机 MCP manager 中运行。[MCP IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/mcp.ipc.ts) | 平台已有 MCP 配置、工具缓存及配置校验接口，Desktop 也有本地连接器安装，但这两者不等同任意 MCP 本机进程启动。需决定平台 MCP 与设备连接器的展示、配置作用域及凭据归属。[平台 MCP](G:/code/iDeer/backend/app/gateway/routers/mcp.py)、[Desktop 接口](../../src/shared/desktop.ts) |
| Skill 管理与脚本 | 原版有 Skill CRUD、启停、ZIP/文件夹导入、导出、Agent 绑定/关键词匹配、主动注入，脚本运行总开关及审批。[Skill IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/agent-skills.ipc.ts)、[匹配服务](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/agent-skills.service.ts) | Desktop 已有包预览导入/发布、触发偏好、脚本授权查看/撤销和会话脚本审批；平台还有 canonical Skill Resource。主要是恢复入口、信息层级和补充管理接线，不应重复实现客户端关键词编排。[SkillSection](../../src/renderer/src/components/SkillSection.tsx)、[Desktop 合同](../../src/shared/desktop.ts)、[平台 Resources](G:/code/iDeer/backend/app/gateway/routers/resources.py) |
| 通用代码与计算工具 | 原版 `python` 接受模型生成的代码，写临时脚本后调用 Python；`node` 同样接受代码并以 `process.execPath` 启动脚本。它们与执行已导入包内脚本的 `run_skill_script` 不同。普通计算器有表达式解析器，航空计算器是独立固定工具，二者也不等于通用代码执行。[Python](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/python.tool.ts)、[Node](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/node.tool.ts)、[普通计算器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/calculator.tool.ts)、[航空计算器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/aero-calculator.tool.ts)、[包内脚本](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/run-skill-script.tool.ts) | Desktop 模式明确不建立通用 Python service，已有 Skill 脚本不代表已恢复任意代码执行。应分别决定固定计算工具的平台注册/适配、平台沙箱代码能力、设备任意代码执行。恢复后者不能借 Skill 脚本开关默认放行。 |
| 权限、审批、记住批准 | 原版工具风险分 read/write/execute/delegate/network，默认 read allow，其余 ask；有工具策略 deny/ask/allow、指纹记忆、超时拒绝、审计和保护文件。[风险表](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/security-policy.ts)、[策略引擎](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/permission.service.ts)、[审批管理](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/security/approval-manager.ts) | Desktop 已有按账号/设备/任务摘要约束的文件写入、目录持续授权、脚本授权及知识取材审批。界面可恢复习惯，但旧批准记忆、粗粒度 python 指纹和工具 allow 不能直接覆盖现有 Server/RBAC/Runtime 决策。[现有审批说明](../platform-chat.md)、[Runtime policy](../../local-runtime/core/policy.py)、[ChatPanel](../../src/renderer/src/components/ChatPanel.tsx) |
| 设置、菜单、主题与背景 | 原版设置弹窗包括模型、主题、自定义背景、Ollama、关闭行为、高级脚本、安全和更新；原生菜单含新建/关闭/搜索会话、导出、缩放、主题和面板快捷入口。[SettingsModal](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/SettingsModal.tsx)、[menu](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/menu.ts) | Desktop 现有桥不提供通用偏好、主题/背景或菜单动作接口。恢复位置和键位属于界面工作；模型/安全设置必须展示实际平台和设备策略。主题选择器存在不等于每个旧组件都已验证深色模式。 |
| 生命周期与托盘 | 原版生产模式创建托盘；关闭是否退出由 quitOnClose 控制；退出时停止 scheduler、清理 Pi/MCP 等资源。[应用启动退出](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/index.ts)、[tray](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/tray.ts) | Desktop 当前关闭即退出，拥有 Runtime 子进程和更新排空流程。若恢复托盘常驻，需要决定关窗后设备任务/审批/通知是否继续，以及真正退出如何停止；这会改变现有生命周期验收，不能只迁移一枚托盘图标。[Desktop main](../../src/main/index.ts)、[window](../../src/main/window.ts) |
| 更新与离线补丁 | 原版有在线检查/下载/重启、离线 ZIP 选择/校验/应用及启动时待处理更新路径。[更新 IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/update.ipc.ts)、[离线补丁](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/updater/offline-patch.ts) | Desktop 已有签名 manifest、兼容性校验、排空、安装、恢复核实和回退。可以恢复更新设置的入口，不应还原旧补丁执行实现。[UpdatePanel](../../src/renderer/src/components/UpdatePanel.tsx)、[安装协调](../../src/main/installer.ts)、[恢复](../../src/main/recovery.ts) |

## 已知限制与占位，不能作为“照搬即完成”的基准

1. 原版 Orchestrator 源码明确注释“Phase A 共存”：协调器走 LangChain，专业 Agent 可走 Pi，Ollama fallback 为两条独立路径，尚待 Phase B 统一。这是已知架构分裂，不是已经完成的统一 Pi 架构。[Orchestrator 第 328 行附近](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/orchestrator.agent.ts#L328)。
2. 原版 `executeTask(taskId, name, description, agentsStr)` 接收配置中的 Agent 列表，但所读实现调用 `engine.handleUserMessage(convId, prompt, signal)` 时未传 `agentsStr`；不能声称自动任务已按所选团队执行。`getNextRun` 也是对少量 cron 形态的简化估算，不能当完整下次运行时间算法。[scheduler](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/scheduler/index.ts)。
3. iDeer 的 `frontend/src/core/automations/index.ts` 明确 TODO，并返回硬编码数据；`backend/app/gateway/routers/automations.py` 列表返回空数组、创建返回固定 `automation-new`、删除为 `pass`。这组文件不是已完成的自动任务服务。应对接另一个真实的 scheduled_tasks 路由与 scheduler 服务，再核对与 canonical Resource/Run 的兼容性。[前端占位](G:/code/iDeer/frontend/src/core/automations/index.ts)、[后端占位](G:/code/iDeer/backend/app/gateway/routers/automations.py)、[真实定时任务接口](G:/code/iDeer/backend/app/gateway/routers/scheduled_tasks.py)。
4. 当前平台源码、既有测试文件或既往验收报告，都不等于新还原界面已通过端到端验收。需要在确定范围后，逐个用户路径验证实际候选包。

## 当前 Runtime 的执行边界

Desktop 入口调用 `load_controller(..., desktop_mode=True)`，为客户端挂上任务守卫、回执账本、身份绑定和兼容性门；不是只把旧托盘 Runtime 换一个名字启动。[Desktop Runtime 入口](../../local-runtime/core/desktop.py:341)。

Desktop 模式使用受限能力集合，`python_service=None`，静态能力来自 Skill 脚本和已授权工作目录；连接器安装可提供受控 MCP 工具并动态公告能力。因此不能把目录里存在 `python.py`、`mcp.py` 理解为桌面已开放任意 Python/MCP 命令，也不能写成 Desktop 完全没有 MCP。[控制器初始化](../../local-runtime/core/tray.py:435)、[设备能力公告](../../local-runtime/core/transport.py)、[连接器刷新及能力集合](../../local-runtime/core/tray.py:484)。有效能力还要取 Agent、调用者、设备、兼容性、工作流和平台集合的交集，单独恢复一个开关不应绕过这些条件。[能力交集](../../local-runtime/core/capabilities.py)。

## 需要用户决定的事项

以下是决策问题，不是本文替用户作出的选择。

- **执行归属**：保留 Server 唯一编排并在原界面映射平台能力，还是新增本机独立 Agent/Pi/Ollama 离线模式。后一项需要修订 #95 范围和身份、数据、资源、权限边界。
- **办公室**：是恢复平台运行的只读可视化，还是恢复原本本地 Agent 团队；两者均超出当前“排除办公室”的交付范围，但变更程度不同。
- **自动任务**：平台定时还是本机定时；关窗、退出、断网、设备离线时是否继续；任务必须绑定哪个 Agent/版本/设备、审批如何唤起。前端不应默默选定其中一种。
- **模型设置**：普通用户只选择平台授权模型，还是允许配置桌面私有密钥和 Ollama；修改影响本次会话、个人偏好、Agent 版本还是全平台。
- **Agent/Skill/模板资产**：哪些可个人编辑，哪些按平台版本发布/共享；原版模板是否只做提示词预填，能否触发工作流，是否复用 canonical Resource 而非旧本地表。
- **长期记忆**：是否新增平台记忆管理页面、谁可编辑/清理；旧会话迁移是否允许进入记忆抽取。不要把上下文压缩、聊天历史和长期记忆混称为同一项。
- **本机工具与审批**：是否要恢复任意 Python/Node、通用 MCP、人工终端和 Agent 控制终端。人工交互与 Agent 执行应分别决定；旧 allow/remember 不自动等于平台授权。
- **关窗与通知**：继续关闭即退出，还是可隐藏到托盘；后台任务、待审批、设备断线和更新排空应使用一致的状态说明。

## 可以作为迁移任务推进的部分

在维持现有平台边界的前提下，默认聊天首页、侧栏新建/搜索/历史、输入习惯、设置位置、菜单动作、外观偏好、已有 Skill/知识/更新功能的重新组织，属于可拆分的界面迁移。Agent/模型/MCP/记忆/定时任务管理则主要需要增加受限 Desktop 接口和平台适配，而非复制旧本机服务。它们是否本轮全部纳入、验收顺序和资源投入，仍应由整体范围决定。

本报告只写入此研究文件；没有修改产品代码，没有发布远程 issue，也没有把需要修订的合同视为已经修订。
