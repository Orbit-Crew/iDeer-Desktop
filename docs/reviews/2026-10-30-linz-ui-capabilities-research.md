# linz 前端、会话与工作区能力差异研究

日期：2026-10-30。范围为原版用户可见页面、交互、会话、工作区和内容窗格；知识图谱/Wiki 算法、工程连接器和 Agent 执行引擎另行分析。本轮只读源码，未启动原版、未运行验收、未修改产品代码。下文“已接线”仅说明存在调用路径，不表示运行正确或达到发布条件。

## 来源与判定

原版固定为 [Neowyh/linz f88141b](https://github.com/Neowyh/linz/tree/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13)，版本 1.0.2。已读取递归源码树并核对路由、窗格注册表及代表页面/IPC，避免把名称、注释或依赖包当作成品能力。

Desktop 证据为当前工作树的 [DesktopBridge/ChatCommand](../../src/shared/desktop.ts)、[preload](../../src/preload/index.ts)、[AppLayout](../../src/renderer/src/components/Layout/AppLayout.tsx)、[ChatPanel](../../src/renderer/src/components/ChatPanel.tsx)、[RuntimePanel](../../src/renderer/src/components/RuntimePanel.tsx)、[window](../../src/main/window.ts)。未迁入判断同时依据 renderer 缺少对应页面和 bridge 缺少对应接口。

平台项目、会话和上传补充证据来自相邻 `G:\code\iDeer` 工作树的源文件，不声称该工作树的精确 HEAD、部署状态或运行验收。另对浏览器回源核对了远端固定提交 `a7037c3f98711116e5a5dc135ab8175816ed1b41`。平台已有源码能力与 Desktop 可用能力分别记录。

## 能力矩阵

| 能力 | linz 源码事实 | Desktop 差异 | 全纳入须决定 |
| --- | --- | --- | --- |
| 页面与侧栏 | [路由][router] 实接 Chat、Office、AutoTasks、Templates 及编辑器、Agents 及编辑器、AgentSkill 编辑器、Knowledge。侧栏含搜索、新建、最近对话、项目切换和底部设置。[侧栏][sidebar] | 单一平台连接页面，侧栏只有静态文字；现有功能堆叠为卡片。 | 原版全部栏目是否都可操作，缺失功能采用原位状态说明还是必须补齐后才交付；入口还原与后端能力完成分开验收。 |
| 欢迎页与输入习惯 | [ChatPage][chatpage] 有欢迎页、四个推荐任务和输入区；有消息后切换消息页和底部输入区。 | 必须先选 Agent 再点“新建平台聊天”，创建后才出现输入框；无欢迎页/任务卡。 | 已确认首发自动创建；推荐任务是静态提示词还是平台模板资源，点击直接发送还是先填入草稿。 |
| 默认与切换 Agent | [ChatInput][input] 在输入区选择 Agent 和单 Agent/协同模式；[useChat][usechat] 每次发送透传选择，默认 `general`。 | Agent/Skill 只在 `create` 指定，`send` 不接收变更，无默认 Agent 字段。 | 已确认既有会话换 Agent 开新会话；默认项来源、失效回退、协同模式是否映射平台 Workflow，不能假定平台存在 `general`。 |
| 输入快捷键与补全 | [ChatInput][input] 支持 Enter 发送、Shift+Enter 换行，`@Agent` 与 `/Skill` 搜索下拉、键盘导航和 Skill chips。原版无 `isComposing` 检查。 | 只有文本框和发送按钮，没有这些交互；Skill 是单个创建时选择。 | `@` 是文本提及、切换 Agent 还是平台委派；`/` 是本 Turn 显式选择还是会话依赖；多 Skill 与版本/依赖约束。中文输入法修正应保留。 |
| 本地附件输入 | [ChatInput][input] 支持选择/拖入文件、解析状态、移除、附件卡；解析文本拼入用户消息。 | 下载平台附件、上传本地任务生成结果已存在，任意本地附件选择/拖入和发送未接入，不能混为一种 upload。 | 本地解析后发送文本、上传原件或二者可选；数据去向确认、格式/大小、失败/取消、项目与 Thread 归属。平台 uploads 已有源码接口。 |
| 消息排版 | [ChatMessage][message] 使用角色气泡、Agent badge、附件卡、等待动画；[MarkdownRenderer][markdown] 支持 GFM 表格、数学公式、代码高亮、图片预览。 | 消息主要是 `Typography.Paragraph` 纯文本，缺富文本、公式、图像和原版消息样式。 | 采用原版渲染器还是复用平台消息模型；支持的内容类型、平台 Artifact URL 解析与鉴权、远程图片加载策略和超长消息限制。 |
| 思考、工具与进度 | [ChatMessage][message] 有折叠思考、Skill 触发和逐工具卡；[useStreaming][streaming] 分发 thinking/toolCall/stepProgress/panelActions；[StepProgressCard][step] 可拖动、双击复位。 | 有工具消息和服务端事件明细，但未恢复同等结构化卡片/悬浮步骤。审批已有平台适配，不能判为全部缺失。 | 仅展示平台提供的可公开解释/进度，不为还原 UI 而生成或推断隐藏思考；事件字段、Tool Call 对齐和历史恢复。 |
| 历史列表与操作 | [Sidebar][sidebar]、[conversation IPC][conversations] 接线列表、打开、创建、标题重命名、删除；搜索是当前列表标题过滤。 | 有 Thread 列表与打开，但只在下拉框；无重命名/删除命令和侧栏搜索。 | 前端当前页过滤还是服务端全历史搜索；删除、归档与回收站语义；删除会话不可删除未确认回执。平台已有 rename/delete/search 源码能力。 |
| 多会话切换与后台流 | [chatStore][chatstore] 按 conversation 缓存消息和流状态；切换时保存当前流视图，后台流写入对应缓存；[MessageList][messagelist] 只在接近底部跟随滚动。 | 当前是单个活动 `ChatSnapshot` 的轮询和命令，没有等价的后台多会话呈现。 | 是否同时运行多个会话、后台审批怎样提醒、切换和关闭窗格是否影响 Run、重新连接与显式停止的区别。 |
| 会话导出 | [ChatPage][chatpage]/[export IPC][exports] 支持整会话 Markdown、Word、PDF；[ChatMessage][message] 支持单条回复 Markdown/Word；Markdown bundle 保存 images 子目录。 | 无导出命令和菜单。平台已有 Markdown/JSON 格式器，不能认为所有格式都要从零写。 | 可见正文、工具结果、审批和公开进度哪些进入导出；本地结果与平台附件、图片/公式转换、断线可导出范围、Word/PDF 渲染和文件保存授权。 |
| 会话地图与分支 | [SynapsePanel][synapse] 用 webview 加载 DSH shim 的本机会话地图；[DSH IPC][dsh] 有订阅、prompt、fork、create/open session 等路径，并依赖插件就绪。 | 无 DSH 接口、地图面板和分支操作。平台已有 Thread branches API 源码。 | 保留会话地图体验并映射平台 Thread/Turn 分支，还是把 DSH 作为插件承载；分支是否复制文件/项目/Agent 绑定，地图跨账号隔离。 |
| 项目工作区 | [WorkspaceSwitcher][switcher] 有创建、切换、重命名、删除；[workspace][workspace] 为项目建立 data.db/kb.db/tables.db；[workspace IPC][workspaceipc] 切换数据库、自定义 Agent 与 MCP，并重载页面。 | 只有 `chooseWorkspace()` 的目录选择与授权，没有项目 API。 | 优先映射平台已有 Project，而非再建第二个项目真源；平台 Project 与设备目录、KB Revision、Agent 资源、布局偏好的关联；删除/归档和跨设备语义。不能用目录授权冒充项目隔离。 |
| Dock 布局 | [dockStore][dockstore]、[layoutPresets][presets] 支持拆分、比例、拖动窗格/页签、添加关闭、多实例和八种预设；[persistence][persistence] localStorage 保存布局并剥离失效 PTY 会话。 | 无 Dock 系统，只保留侧栏折叠宽度。 | 已确认恢复框架与预设；账号/项目/设备级偏好归属，重启恢复哪些内容，隐藏面板保活和关闭面板资源释放，以及低分辨率行为。 |
| 窗格集合与成熟度 | [registry][registry] 实接 chat/browser/terminal/files/kb/viewer3d/field/synapse 八类。`sql` 虽在 [panelMeta][meta] 有名字，却未注册组件。 | 除聊天和知识卡片的替代 UI 外，大多数原窗格未迁入。 | 以真实 registry 和实现验收为准；不能把 sql 元数据条目当作原版已交付独立 SQL 窗格。工程窗格能力另表核对。 |
| 人工浏览器 | [BrowserPanel][browser] 实接多页签、地址输入、前进/后退/刷新/主页、新窗口新页签和 webview；活动 guest 上报主进程，Agent browser 工具也复用。 | `webviewTag=false`、禁止 attach，preload 没有浏览器接口；平台登录外部浏览器不等于该能力。 | 人工浏览与 Agent 自动浏览分别授权和验收；账号/项目的网页会话隔离、登录态保存、上传/下载、权限请求、外链和本机页面访问；旧 webview 或其他隔离承载的技术选择。 |
| 人工终端与自动命令 | [TerminalPanel][terminal] xterm 经 node-pty 启动真实 shell；既接人工键盘，也把 panelCommand 的 run/exec/open 命令写入同一 PTY。 | 无 xterm/node-pty、终端 IPC 和窗格；当前技能脚本审批不等于通用交互 shell。 | 人工终端是否独立允许、Agent 能否控制同一会话、cwd/环境/命令范围、操作记录和停止进程语义；恢复任意 shell 需明确改变原规格排除项。 |
| 文件树与预览 | [FilePanel][files]、[file-browser IPC][fileipc] 支持目录树、刷新、选择根目录，Markdown/代码/图片/PDF/Word/Excel/CSV 等只读预览、外部应用打开和资源管理器定位。 | 有受控目录读取/搜索/写入工具，但没有人工文件树、多格式预览、外部打开/定位接口。 | 人工本地预览是否必须在线、与 Agent 读取权限怎样区分、二进制读取范围、跨根路径/链接拒绝、内容激活/外部程序启动；原版本身不是通用文件编辑器。 |
| 数据库与手动 SQL | [tables IPC][tables] 确有表格文件导入、数据集/表列表、预览、删除和只读 SQL 试查；KnowledgePage 数据库 Tab 接线。 | 无数据集/表和 SQL bridge；只读文本文件搜索、KB 导入不能视为该能力。 | 本地数据集身份/版本与平台 Project 的关系，SQL 引擎与只读范围、个人数据上行、表格格式/体量、查询结果送入会话和导出语义。 |
| 文档库的管理交互 | [KnowledgePage][knowledge] 有分类、标签、领域、统计、分页、检索、导入进度、批量删除、问答，以及数据库/图谱/Wiki Tab。 | 已有导入/发布、图谱/Wiki 和来源能力，但被组织为 Runtime 卡片；文档管理和可视浏览并不等价。 | 原文档列表如何映射平台 KB/Revision；标签/领域的所有者、删除文档是否生成新版本、问答选择范围与跨来源引用。算法差异另表。 |
| 系统菜单与快捷键 | [main menu][menu] 有文件/导出、编辑、搜索、视图缩放与主题、窗口布局、导航、帮助；[MenuActionHandler][menuhandler] 分发到 UI。 | 主菜单仅退出、复制、全选；其他原版动作未接线。 | 恢复哪些快捷键和动作，快捷键在 webview/PTY/文本框中如何分配焦点与避免冲突；受控外链和帮助链接。 |
| 外观和生命周期设置 | [SettingsModal][settings] 有主题选择、自定义背景、适配/平铺/透明度、关闭退出或托盘、模型与工具轮次配置；这些项有 settings IPC 调用路径。 | 固定主题；无原设置 Modal/背景/偏好接口；关闭窗口直接退出，Runtime 状态另有实现。 | 外观偏好和平台配置分开；托盘后台运行、任务与审批通知、退出时在途任务行为。主题选择存在不等于所有组件深色样式已完善。模型与安全设置由对应执行域分析。 |

## 平台已有而 Desktop 尚未接入的源码能力

以下均为本地 iDeer 工作树检查结果，未证明线上部署存在或完全满足原版语义。

- [Projects API](G:/code/iDeer/frontend/src/core/projects/api.ts) / [类型](G:/code/iDeer/frontend/src/core/projects/types.ts) 有 Project CRUD、归档/恢复、instructions/presentation、成员 Thread、项目文档上传、Thread 文件提升为项目文档、附加项目文档到 Thread、预览/下载/删除、会话文件汇总。可作为 linz 项目入口的主要适配对象；不能直接声称与 per-SQLite-DB 隔离等价。
- [Thread API](G:/code/iDeer/frontend/src/core/threads/api.ts) 有 metadata patch、分支、移动项目、压缩上下文、搜索；[hooks](G:/code/iDeer/frontend/src/core/threads/hooks.ts) 包含 useRenameThread/useDeleteThread。Desktop 的 rename/delete 缺口主要是桥接、权限和 UI 适配，非当然要求从零新造 Server 功能。
- [上传 API](G:/code/iDeer/frontend/src/core/uploads/api.ts) 已定义 Thread 文件 upload/list/delete/limits；Desktop 当前 `upload` 只上传已有本地任务结果。恢复输入附件时应选择明确语义，不直接开放物理文件路径给 renderer。
- [平台导出](G:/code/iDeer/frontend/src/core/threads/export.ts) 支持 Markdown/JSON，默认排除隐藏内部信息。原版 Word/PDF 与图片 bundle 仍需额外接入及输出验证。
- [平台浏览器路由](https://github.com/Orbit-Crew/iDeer/blob/a7037c3f98711116e5a5dc135ab8175816ed1b41/backend/app/gateway/routers/browser.py) 已有 `POST /api/threads/{id}/browser/navigate` 和双向 `WS /api/threads/{id}/browser/stream`，并校验开关、身份、Thread 所有权与 WS Origin。因此浏览器不能归为“全平台无接口”；Desktop 仍未接入。linz 的本机浏览器与平台的服务端浏览器位置不同，需要决定本机/远程/双模式，及设备内网、本机 SSO、文件下载的预期。

## 全部纳入前必须回答的产品决定

原版输入区还有“默认权限/完全访问”选择。[permission.service.ts](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/permission.service.ts)在full模式保留显式deny，其余多数非write风险可放行，write仍可要求确认。这个控件是待映射的用户交互，不代表新平台应恢复同样的自动放行范围。

1. **目标定义**：要求原版全部用户能力有平台等价实现，还是连原版本地引擎、数据库、密钥和执行机制也必须原样恢复？两者不是同一工作量；后者与已确认单一平台编排边界冲突。
2. **项目映射**：以平台 Project 为权威；设备目录授权、KB Revision、数据集、Agent 和布局分别如何关联 Project，切换项目期间的运行和审批如何处理。
3. **会话模型**：同会话换 Agent/多 Skill/协同调度、后台多会话、分支地图如何映射平台 Thread/Run/Turn。恢复 UI 不能改变已冻结的 Run 资源版本。
4. **会话管理与资料寿命**：历史搜索范围，删除/归档/恢复、附件与项目文档联动，未确认执行回执必须独立保存。
5. **人工与 Agent 操作**：浏览器、终端、文件预览、外部应用打开分别确定人工入口和自动执行权限。直接照搬同一 PTY/webview 控制通道会把两种授权混在一起。
6. **文件与数据去向**：附件、图片、表格、二进制预览和导出的大小/格式、离线可用范围、是否上传原件、是否进入项目文件架或 KB、用户看到的数据边界。
7. **渲染与内容**：原版富文本、公式、图像、工具卡片、步骤与地图的字段来源，隐藏信息规则，以及大消息/流式/低性能设备的行为。
8. **UI 状态归属**：布局、背景、终端/浏览器会话、草稿、最近选择以账号、项目还是设备分区，哪些可跨设备，哪些仅本机。
9. **生命周期与兼容**：托盘/退出/挂起、后台任务和审批通知、重启恢复；node-pty、WebGL、PDF viewer 与 Electron 22/Win7 的实际能力矩阵。
10. **“全纳入”的验收**：每项要有原版行为路径、平台等价路径、允许的差异、成功/失败/权限/断线场景。独立 SQL 窗格、DSH 未安装状态等不能因名称存在就计入原版成熟能力。

## 结论

现状不是仅缺少浏览器和终端两个接口。Desktop 保留了平台聊天与受控设备任务，以及部分知识/技能能力，但大量原版交互、窗格、人工文件浏览、导出、项目和数据库能力尚未接入。全面恢复应先决定原版用户能力到平台能力的映射，再拆实现票；保留栏目或恢复布局框架不能代替实际能力交付。

[router]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/router/index.tsx
[sidebar]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/Sidebar.tsx
[chatpage]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/pages/ChatPage.tsx
[input]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Chat/ChatInput.tsx
[usechat]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/hooks/useChat.ts
[message]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Chat/ChatMessage.tsx
[markdown]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Markdown/MarkdownRenderer.tsx
[streaming]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/hooks/useStreaming.ts
[step]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Chat/StepProgressCard.tsx
[conversations]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/conversation.ipc.ts
[chatstore]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/stores/chatStore.ts
[messagelist]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Chat/MessageList.tsx
[exports]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/export.ipc.ts
[synapse]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/panels/SynapsePanel.tsx
[dsh]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/dsh.ipc.ts
[switcher]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/WorkspaceSwitcher.tsx
[workspace]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/workspace/index.ts
[workspaceipc]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/workspace.ipc.ts
[dockstore]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/dock/dockStore.ts
[presets]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/dock/layoutPresets.tsx
[persistence]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/dock/persistence.ts
[registry]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/dock/panelRegistry.tsx
[meta]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/dock/panelMeta.ts
[browser]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/RightPanel/BrowserPanel.tsx
[terminal]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/RightPanel/TerminalPanel.tsx
[files]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/RightPanel/FilePanel.tsx
[fileipc]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/file-browser.ipc.ts
[tables]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/tables.ipc.ts
[knowledge]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/pages/KnowledgePage.tsx
[menu]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/menu.ts
[menuhandler]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/MenuActionHandler.tsx
[settings]: https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/Layout/SettingsModal.tsx
