---
id: final-candidate-2026-11-09
kind: evidence
status: current
owner: Neowyh
scope: 0.2.0 重出候选的安装包绑定、标准门禁与安装生命周期冒烟（#89 三层验收候选层首批行；非全量候选验收）
last-verified: 2026-11-09
verified-against: develop d0ed978（Merge PR #166）工作树；工作树差异仅 docs/acceptance/capability-ledger.json 记账刷新，无产品、Runtime 或打包字节差异
---

# 2026-11-09 候选绑定与安装生命周期冒烟

本记录把 2026-11-09 重出的 0.2.0 安装候选绑定到门禁与安装生命周期证据，并按
[#89 三层验收](capability-ledger.md) 把首个候选行如实记账。**这不是全量候选验收**：
46 项能力中只有生命周期冒烟直接触达的行被记录为 `部分验收`，其余行保持
`未记录`/`未执行`，Win7 真机专项未执行（iDeer #131）。

## 候选绑定

- 树基线：`develop d0ed978c35b89b583e0d221743978e45ed5e8fcf`（2026-11-09 09:57 +0800，
  Merge PR #166 检索问答引用到页）。工作树当时唯一差异为
  `docs/acceptance/capability-ledger.json` 的业务接线层刷新（纯记账文档），
  构建、产品与 Runtime 字节与该提交一致。
- 安装包：`dist/ideer-desktop-0.2.0-windows-x64-setup.exe`，
  102,846,139 字节，SHA-256
  `326D2F7ED2BE260A814C0B8D60C9B172E8E2A189C4C971A0B995137BAE84F53D`。
- 构建命令：`npm run dist:win`（含 predist 的 `runtime:prepare`——本次显式重跑，
  把当日并入的 #98/#103/#118 桥命令同步进 `.runtime`；详见下方门禁段）。
- 打包链在 CI `windows-package` 车道同流程构建（PR #166/#161/#165 均绿）。

## 标准门禁（构建前，本机 Windows 11 Pro 10.0.26300 x64）

| 门禁 | 结果 | 备注 |
| --- | --- | --- |
| `npm run typecheck` | 通过 | node + web 两个 tsconfig 无错误 |
| `npm test`（vitest 全量 107 文件/844 用例） | 843 通过，1 超时 | 唯一失败为 `test/session-sidebar.test.tsx` 10s 超时抖动；该文件单跑 17/17 全过（本会话复跑三次全量，超时集每轮不同，均为重 jsdom 用例满载超时）。三个"真实捆绑 Runtime"桥测试（#98/#103/#118）首轮超时的根因是 `.runtime` 为 #111 之前预编译（状态行缺 `agentTerminal`、无新桥命令），`npm run runtime:prepare` 重跑后三文件 8/8 全过 |
| `npm run test:runtime`（pytest） | **1192 通过，10 跳过** | `PYTHONPATH=local-runtime`（CI 同款），TEMP 走 checkout `.tmp` |
| `npm run verify:provenance` | 通过 | linz f88141bb3d3450a572fcc52e0f9b48a1e60d3b13 |
| `npm run verify:third-party` | 通过 | 92 项（89 随包，3 不随包）；人工门 `linz-license-grant` 仍待签（不阻塞候选） |
| `npm run verify:ledger` / `verify:matrix` | 通过 | 本记录配套的账本刷新后复验通过 |

## 安装生命周期冒烟（候选层证据）

`scripts/windows-install-smoke.ps1`（RUNNER_TEMP 指向 checkout `.tmp/install-smoke`，
一次性目录），对上表安装包执行：

1. **静默安装（/S，默认常用档）**：`resources/occt/occt-import-js.wasm` 与
   `resources/components/components-lock.json` 随装落盘（#119 的 CAD 查看器组件
   随默认档交付、版本锁就位）。
2. **desktop-smoke 全链（对已安装 exe，DESKTOP_EXECUTABLE 绑定）**：12 项检查全过
   —— unconnected-ui / session-directory / sandbox / ipc-rejection /
   navigation-popup-csp / sidebar / resize / second-instance / ui-quit /
   native-close-resident / resident-quit / close-to-exit；已安装应用报告
   electron 22.3.27 + Runtime node 16.17.1，sandbox/isolation/nodeIntegration=false/
   webview 门控全符合（#86 关窗=托盘、退出排空、关窗即退出三态都在内）。
3. **卸载与数据保留**：卸载器移除程序与 CAD 组件；`%APPDATA%\linz` 旧数据与
   `iDeer Desktop` 用户数据原样保留；无残留 ideer-desktop 进程。

证据文件：[evidence/install-smoke-transcript.log](evidence/install-smoke-transcript.log)
（含冒烟 JSON）、[evidence/desktop-processes.json](evidence/desktop-processes.json)
（八阶段进程生命周期）、[evidence/desktop-startup.png](evidence/desktop-startup.png)
（已安装启动截图）、[evidence/dist-win-tail.txt](evidence/dist-win-tail.txt)。

## 附录：验收驱动批次（2026-11-09 下午，同一候选包）

对 `scripts/acceptance/issue-112..123` 系列驱动（真实隔离 Gateway + 已装候选 +
playwright 场景，各驱动自带 server.py 编排，跑在 WSL 服务端候选
`591f80c-runtime-compat-20261025` 上）执行了 6 个驱动的已装候选场景。
**编号澄清**：这批驱动编排的是 iDeer 仓十二票时代（2026-10 旧编号）的场景，与
Desktop 同号子票无关；落账按场景内容归属，不按目录号。运行前把 5 个驱动里
断言旧版 UI 文案（`原文件与设备侧索引不会自动上传`）的正则放宽为不变量
（`原文件与[^。]*不会自动上传`），断言强度不变。

| 驱动 | 实际场景内容 | 结果（用例级） | 归属 |
| --- | --- | --- | --- |
| issue-117 | 冻结 Revision 上的范围化检索/问答 | **17/20 passed**；3 个真实模型答案链子例 unexecuted（与 10 月同形） | p3-19、p3-22、p3-18 部分证据 |
| issue-112 | 已装 UI 身份-only 导入 + 目录授权拒绝 + 所有者重启恢复 | **11/13 passed**；2 个草稿导入发布子例 unexecuted（发布链路环境阻断，见下） | p3-17 |
| issue-116 | 图谱生成/材料同意/跨账号隔离 | 5/9 passed；模型生成与设备漂移子例 unexecuted（与 10 月同形） | p3-22 辅助证据 |
| issue-113 | 未激活库/草稿导入的发布拒绝 | 3×409 拒绝 passed；R2 漂移演练 unexecuted | p3-22 辅助证据 |
| issue-115 | 知识本地发布确认链 | T115-01 2/2 passed；确认发布 complete 调用 **确定性 503**（见下） | 发布链路环境边界记录 |
| issue-118 | 冻结 Revision 生成预算拒绝 | 3/3 已跑用例 passed 后**驱动自身崩溃**（TypeError，驱动 bug 非产品断言） | 不归属，待修驱动 |

**发布 complete 的 503（复跑 2 次确定复现）**：确认 POST 200 → 文档上传 201 →
`local-publication/complete` 503。来源是服务端候选的
`KnowledgeProviderUnavailable`（该候选未配置 RAGFlow 知识提供者），属**服务端
候选环境边界**，非桌面缺陷；桌面侧确认门、预览、精确字节上传行为全部正确。
依赖平台侧知识服务（iDeer 仓规划），本候选的发布 complete 链路按"环境不可用"
如实止步，不翻状态。

本批次后候选层 `部分验收` 行累计 **8 行**：p1-01、p1-10、p5-37、p6-45（安装
冒烟批次）+ p3-17、p3-18、p3-19、p3-22（驱动批次）。证据 JSON 已固化于
[evidence/driver-115-result.json](evidence/driver-115-result.json) 等 6 份。

## 覆盖限制（防误用）

- 冒烟触达的账本行（候选层 → `部分验收`，2026-11-09）：p1-01（Dock 框架：候选启动
  + 三档尺寸稳定）、p1-10（平台未连接显式状态）、p5-37（托盘常驻/真退出/关窗即退出
  三生命周期）、p6-45（静默安装默认档组件、卸载保留）；驱动批次追加 p3-17（已装
  UI 导入+授权拒绝+重启恢复）、p3-18（导入即建索引+范围预校验+范围化检索）、
  p3-19（冻结 Revision 范围化检索问答）、p3-22（R1/R2 冻结隔离+发布 409 拒绝）。
  **均为部分验收**：各自票内其余场景（如托盘角标直达审批卡、八种排列预设人工走查、
  交互式安装向导三档自选、递归导入/批量/取消、过期/重建标注、真实模型答案链、
  离线快照）未在候选上执行。
- 其余 42 行候选层维持 `未记录`/`未执行`：检索引用、SQL 窗格、迁移向导等功能的
  已有验收证据产自各自工作树/分支候选（见各专票报告），与本次安装包不匹配，
  按 #131 规则 3 不得复用。
- Win7 列零执行：真机专项挂 iDeer #131，现代结果不替代。
- 已知脚本坑（复跑者读）：`windows-install-smoke.ps1` 以 `Select-Object -First 1`
  取 dist 下第一个安装包，dist 里残留旧版安装包时会装错对象（本次把 2026-10-17 的
  0.1.0 旧候选移入 checkout `.tmp/old-candidates/` 后重跑通过）。
