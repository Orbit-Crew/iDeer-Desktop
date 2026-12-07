# linz 知识、技能与工程能力差异核对

日期：2026-10-30，Asia/Shanghai。仅做源码与已有验收证据分析，未运行原版或 Desktop、未安装依赖、未调用模型或工程软件。本文件是完整能力盘点的分组研究材料，不是实施规格或新范围承诺。

## 基准与判定

- 原版为 [Neowyh/linz 固定提交 f88141b](https://github.com/Neowyh/linz/tree/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13)，package 1.0.2。已检查递归 Git tree 及对应 IPC 注册、实现文件；不以目录名、依赖名或说明文字代替实际接线。
- Desktop 当前检出源码为比较对象；知识/技能/连接器源码存在不代表所有安装场景通过。
- [2026-10-30 验收纠错](../acceptance/corrections-2026-10-30-issues-112-123.md)记录 49 个场景中 21 passed、13 incomplete、15 unexecuted，12 份外层命令均 exit 1。#118/#123 原始整轮 failed，#120 内层整轮 passed 仍有未执行子例。修复与计划复验不能写成已经通过。
- 本地 Server 源码只用于证明平台已有边界与实现候选，未验证其部署或实际服务可用性，不把 Desktop 缺口扩称整个 iDeer 平台缺口。

## 能力矩阵

| 能力 | linz 源码事实 | Desktop 当前状态 | 全纳入需决定的内容 |
| --- | --- | --- | --- |
| 文档库管理 | Knowledge IPC 已注册文档列表、文件与递归目录导入、SHA-256 去重、标签、分类、统计、单个/批量删除、导入进度与状态。[K1][K2] | Runtime 面板按平台 KB UUID 显式选择文件，登记版本清单与导入记录。没有原版完整文档管理页，也没有等价标签/分类/文档 CRUD 桌面命令。 | 原版标签和分类如何映射平台元数据；删除文档是追加新 Revision、移出项目还是删除源文件；是否支持受授权目录的递归导入、进度与取消。 |
| PDF/Word/Excel/CSV/DAT 文本解析 | parseFile 接入 PDF、DOCX、XLSX、CSV、DAT、TXT；MD/JSON 等按可解码文本兜底；知识导入使用独立 utilityProcess worker 池，解析超时与重建。`.doc` 虽列在导入过滤器，但没有专用 DOC 解析器，不能宣称稳定支持。[K2][K3] | knowledge_import.py 允许 PDF/DOC/DOCX/XLS/XLSX/PPT/PPTX 等后缀，但 build_manifest 只冻结原始字节身份。knowledge_search.py 和 knowledge_material.py 直接 UTF-8 解码，失败分别标 not_searchable/not_text；没有迁入上述二进制文档解析链。[D1] | 要恢复哪些真实格式；设备侧解析还是经用户明确上传后 Server provider 解析；解析产物如何绑定原文件 hash、解析器版本和页/表格定位；大文件与旧格式的失败、超时、重试语义。 |
| 图片与扫描件 OCR | image.parser.ts 明确返回尺寸/大小及“OCR 暂不可用”，不是 OCR；import-manager 中旧 OCR 注释不代表实际实现。[K4] | Desktop 本地知识导入未接图片 OCR；平台 provider 的能力需单独验证，不能从 provider 类型推导已支持扫描件。 | 若“全部纳入”包括 OCR，应列为新增能力，选择本地/服务端模型、扫描 PDF 与图片范围、语言和离线要求，不能作为原版现成能力照搬。 |
| 本地全文检索与问答 | FTS/BM25 搜索已通过 kb:search、Agent knowledge_search 接线，支持标签/分类约束；kb:ask 检索后调用本地模型生成答案。[K1][K5] | 已有冻结 Revision 的设备检索与回执协议，但当前实现是 UTF-8 文本逐行字面子串匹配，非原版 BM25 索引；问答由平台编排，客户端不驱动模型。[D1] | 恢复本地索引还是仅保留按需扫描；索引归属、构建/重建/删除与内容漂移规则；保持 Server 唯一编排时如何恢复相同检索体验；离线只检索还是也回答。 |
| 向量检索与 RRF | hybridSearch 实现 BM25+向量的 RRF 合并，但 readiness 不满足即退化 BM25。embedding/index 动态引用 @xenova/transformers，package 未声明该依赖；本轮不能将向量模型视为已具备运行能力。Agent knowledge_search 实际调用 FTS 函数，不是 hybridSearch。[K1][K5][K6] | 没有同等本地 embedding/向量/RRF 管线。Server 已有 KnowledgeProvider/RAGFlow 接入边界，不能写成全平台无向量检索。[P1] | 是否补完原版尚未就绪的向量能力；模型来源、缓存体积、许可证、是否允许联网下载、索引升级和 Server/本地检索结果合并规则。 |
| 文档相似度图与实体图 | graph-builder 构建本地文档关系、标签/分类相似度及可选 LLM 实体层；GraphCanvas/工具栏含选节点、重新布局、导出 PNG、清除/重做实体增强。[K7] | 已有按平台 KB/Revision 的实体关系生成、来源定位、范围搜索和问答接口；UI 为关系/实体/来源列表与勾选文档，没有原版交互图画布、阈值/过滤与图导出。安装成功链仍须复验。[D2] | 原版文档相似层是否与平台实体层并存；图布局/过滤是否纯展示偏好；清除增强是创建新版本还是删除历史产物；图像导出的内容边界。 |
| Wiki 生成与导航 | wiki-generator 基于实体逐页调用模型，维护双链、索引及来源；原版含 WikiGraphCanvas、页面阅读器、概览/邻域切换、重新生成与清空。[K8] | 已有冻结版本 Wiki 页面、生成、索引、链接/反链与关联数据，当前界面主要是按钮、文字列表和正文，非原版图导航；#118 历史安装整轮 failed，后续修复需实证复验。[D2] | 是否恢复图导航及原版页面组织；Wiki 的重生成/删除如何保留版本与引用；未生成/部分失败的可访问性；是否允许离线阅读已同步且仍获授权的内容。 |
| 表格数据集与精确查表 | tables IPC 与 tables.db 真实接线，导入 XLSX/XLS/CSV/TSV/TXT、多 sheet，建 SQLite 表，预览/删除/只读 SQL；Agent 有 db_tables/db_query。按命名工作区隔离。手工 CSV/TSV 拆分不是完整通用 CSV 引擎。[K9] | Desktop 没有表格数据集/SQL 桌面接口或库；知识文件登记中的 XLSX 后缀不等于表格数据库。 | 数据集是平台 Resource、KB 附属产物还是项目私有数据；本机只读 SQL 与模型可见 schema/行的边界；类型推断、公式/日期/合并单元格、同名替换、结果行数与导出要求。 |
| 技能包导入、编辑与触发 | 原版支持 Markdown、ZIP、递归目录候选预览，多技能包、正文与 references/scripts 物化，技能 CRUD/导出、目标 Agent、关键词、优先级、启用与明确强制选用。[K10] | 已有 Markdown/ZIP/目录预览确认上传 private 草稿、发布版本、触发偏好及脚本授权 UI；平台统一资源/版本、每 Run 最多注入一个是现有显式差异。原版完整本地 CRUD/多选强制注入并未等价恢复。[D3] | 保留平台单技能上限还是支持原版多技能组合；完整包逐文件渐进读取与依赖闭包；编辑使用平台草稿/版本而非本地真源；多技能导入、同名处理、导出和内置技能升级方式。 |
| 技能脚本运行与办公依赖 | run_skill_script 支持 Python、JS/MJS、BAT/CMD、PS1、SH、EXE/COM，脚本执行开关默认关闭；原版脚本工具逐类型选解释器。另有内联 Python/Node 工具。prepare-skill-deps 准备 Office/PDF 的 Python 包、Poppler 和 docx/pptxgenjs。[K11] | 已有内容/声明绑定的 local.skill.script 授权和 Runtime PythonExecutor；执行收到的 script 文本，在临时工作目录运行。导入主动拒绝 EXE/DLL/BAT/CMD/PS1/SH 等后缀。当前分发锁为 CPython 3.12.10 和少量通信/密码学包，并未等同原版 Python 科学/Office/Node/外部工具环境。[D3][D4] | 脚本语言/二进制支持矩阵、环境安装与固定版本、离线依赖包、子进程和文件/网络权限、临时目录与项目输入/输出映射；是否允许内联任意代码；完整包依赖如何送到执行环境。不能把“包已上传”和“脚本可运行”合并验收。 |
| 3D STEP/STL/OBJ 查看 | Viewer3DPanel 使用 STEP 主进程 OpenCASCADE WASM 三角化，以及 STL/OBJ 读取，ThreeMeshViewer 与软件 2D 回退；读授权目录相对路径，接收面板加载命令。[K12] | 未迁入 3D viewer、mesh IPC、OCCT/vtk/three 资源与结果自动打开接口。Connector 安装接口不能替代几何显示。 | 仅查看还是编辑/测量；格式、大小、单位、精度、WebGL/软件渲染、Win7资源边界；原始文件和派生 mesh 的授权/hash/缓存；结果怎样关联 Thread/Run 并打开正确窗格。 |
| Tecplot 仿真结果显示 | SolverResultsPanel 与 tecplot-reader 已接线，仅明确支持结构化 IJK 的 Tecplot ASCII .dat，POINT/BLOCK、Zone 与标量选择，表面/线框/点显示。不能扩称二进制 PLT、非结构化 FE、完整 Tecplot 软件替代。[K13] | 未迁入求解结果 panel、解析器或可视化依赖。 | 是否只要求原版格式子集；是否新增 FE/二进制、时间序列、切片/等值面；大数据采样、单位、色标、结果来源/权限和性能验收。 |
| CATIA/Abaqus 自动化 | 原版 mcp/templates.ts 有 CATIA V5/Abaqus 配置模板和路径探测，依赖外部工具仓及已安装软件；模板含开发路径，名称中的工具数量不是本轮实测。原版没有把商业软件本体变为自带能力。[K14] | 已有通用受管 Python Connector 的校验、身份登记、受控配置、MCP supervisor/工具发现通道。包限制 `.py` 入口、仅探测 Python 版本，拒绝 native/shell；不证明 CATIA/Abaqus 特定组件、依赖/许可/软件探测、调用与工程结果面板已接入。#123 安装验收仍失败/未执行。[D5] | 固定工具仓/协议和版本；COM/软件/插件/许可证探测；受管组件需要哪些外部依赖和授权；作业停止、超时、崩溃恢复及不明执行效果；本地工程文件和截图/网格产物如何返回。catia-smart SDK/分发权另作决定。 |
| Office/PDF 产物与格式导出 | 原版有对话 DOCX/PDF/Markdown 图片包导出；Word exporter 处理表格/公式/图片，PDF 由隐藏 BrowserWindow printToPDF；html_to_word 工具支持 Pandoc、参考 DOCX/DOTX 模板和本地图片内联。另有 docx/pdf/pptx/xlsx 技能资源与运行依赖。[K15] | Desktop 有本地任务结果、明确上传为 Artifact 和附件下载，但没有原版对话格式导出及 HTML→Word 专用入口，也没有等同的办公生成环境。Server/资源仓可能已有办公技能，不能据此保证设备端可执行或原交互已恢复。 | 对话导出与模型生成文档分开定义；生成在 Server 还是设备、哪些格式/模板/公式保真、字体/图片来源权限；默认本地保存还是明确上传；是否需要可编辑 Office 与渲染验证。 |

## 最先需要用户决策的分支

1. **能力等价还是原实现等价。** 建议恢复用户能完成的任务与原交互，平台身份、资源版本和统一 Runtime 保持权威；不直接恢复主进程本地模型与脚本旁路。若要求原样本地离线全功能，必须重开编排、身份、数据和执行范围决定。
2. **本地数据处理边界。** 设备侧解析/索引是否必须保留；哪些原文、片段、图谱/Wiki 和办公输入允许送 Server/模型；图片OCR和embedding模型是否允许下载或须离线包。
3. **项目与知识归属。** 一个项目如何引用多个平台 KB、表格数据集、技能版本和目录；删除/重导入/重生成如何保留历史 Run 的证据与可重现性。
4. **执行环境与语言。** Python-only 还是恢复原版 JS、shell、二进制、内联代码；已上传完整技能包如何在正确环境运行 references、同级模块、Office及科学依赖；软件探测与许可证归谁维护。
5. **原版未完成能力的范围。** OCR、可用embedding及未承诺Tecplot格式应明确为新增开发，不能伪装为照搬即可完成。
6. **工程桌面范围。** 3D/仿真只是查看，还是包含建模/求解/商业软件操控；选择实际软件版本、工具组件、样例、数值/几何容差与取消恢复预期。
7. **离线、跨设备与版本。** 当前平台离线不可编排的边界是否保留；是否允许只读缓存、缓存失效与账户隔离；软件/索引升级与内容漂移怎样呈现。
8. **平台兼容和交付门槛。** 全能力是否都要求 Win7；Electron22/Node16、Python3.12 与原版Python3.8/原生模块/WASM/软件渲染的组合需要逐项选择和真实验证。不能把现代Windows源码或测试通过扩称Win7交付。
9. **验收与迁移。** 需要“导入真实PDF→可检索引用页码”“XLSX→结构化SQL→可核对结果”“批准完整技能→产物可打开”“工程任务→结果面板→停止/恢复”等端到端场景；先补纠错后复验，旧库/旧技能/旧图谱迁移采用人工确认与可追溯导入，不自动带入旧账号密钥和授权。

## 源码索引

以下原版链接均固定到同一提交，便于总报告引用。

- [K1：knowledge IPC 与检索/图谱/Wiki 接线](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/knowledge.ipc.ts)
- [K2：知识导入与 worker](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/kb/import-manager.ts)
- [K3：格式解析入口](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/parsers/index.ts)
- [K4：图片 OCR 占位](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/parsers/image.parser.ts)
- [K5：Agent 实际走 FTS](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/knowledge-search.tool.ts)
- [K6：embedding readiness 与动态依赖](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/embedding/index.ts)
- [K7：图谱生成](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/graph/graph-builder.ts)、[图工具栏](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/graph/GraphToolbar.tsx)
- [K8：Wiki 生成](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/wiki/wiki-generator.ts)、[Wiki 工具栏](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/wiki/WikiToolbar.tsx)
- [K9：表格 IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/tables.ipc.ts)、[表格数据库](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/database/tables.ts)、[Agent SQL](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/db-query.tool.ts)
- [K10：技能导入](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/skill-import.service.ts)、[技能管理与触发](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/agent-skills.service.ts)
- [K11：技能多解释器执行](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/run-skill-script.tool.ts)、[Office/PDF依赖准备](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/scripts/prepare-skill-deps.cjs)、[工具注册](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/index.ts)
- [K12：3D查看器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/panels/Viewer3DPanel.tsx)、[STEP读取](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/step.ipc.ts)
- [K13：求解结果窗格](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/panels/SolverResultsPanel.tsx)、[Tecplot解析器](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/renderer/src/components/panels/tecplot-reader.ts)
- [K14：外部工程MCP模板与探测](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/mcp/templates.ts)
- [K15：格式导出IPC](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/ipc/export.ipc.ts)、[HTML→Word](https://github.com/Neowyh/linz/blob/f88141bb3d3450a572fcc52e0f9b48a1e60d3b13/src/main/agents/tools/html-to-word.tool.ts)

本地对照文件：

- D1：`local-runtime/core/knowledge_import.py`、`knowledge_search.py`、`knowledge_material.py`。
- D2：`src/shared/desktop.ts`、`src/renderer/src/components/KnowledgeGraphSection.tsx`、`WikiSection.tsx`、`ChatPanel.tsx`。
- D3：`local-runtime/core/skill_import.py`、`skill_script.py`、`src/renderer/src/components/SkillSection.tsx`。
- D4：`local-runtime/distribution.lock.json`、`local-runtime/core/python.py`。
- D5：`local-runtime/core/connector_install.py`、`mcp.py`、`desktop.py`、`src/renderer/src/components/ConnectorSection.tsx`，及 issue-123 原始验收/纠错。
- P1：`G:/code/iDeer/backend/app/agentplatform/knowledge/provider.py`、`ragflow.py`、`documents.py`、`local_import.py`，已有平台 provider 与本地版本注册边界；`resources/skill_script_execution.py`、`skill_environment.py` 已有脚本版本与环境声明执行合同。
