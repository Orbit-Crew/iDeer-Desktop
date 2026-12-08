# Issue #97 Linux 验收补充

执行日期为 2026-10-18，Asia/Shanghai。执行人为 Codex，全部为自动执行，没有人工签字。
本次拉取 `origin/develop`，本地 `develop` 与远程候选均为
`2fbfa8528a3f77b11cbf68b8e3f338ec08c1db94`。未修改应用、Runtime 原实现或原测试。
Server 协议固定件与迁移来源为 `Orbit-Crew/iDeer` 的
`ccb251e07e5f5934b851e4c3df00224718f28123`，未修改或启动 Server 应用。
前置票 [#96](https://github.com/Orbit-Crew/iDeer/issues/96) 本次只读复核为 CLOSED，
关闭时间为 2026-10-17T12:27:43Z，见 [前置状态](evidence/linux/prerequisite.json)。
其原验收记录见 [主报告](report.md)，本次不重新声明 Windows 安装步骤已执行。

Linux 适用的自动回归、协议/MCP 合同、独立 wheel 和 UI 安全检查均 passed。
这不是 Linux 安装包的完整验收。当前候选随附 Windows `python.exe`，
生产凭证后端仅实现 Windows Credential Manager。
因此，T97-01 与 T97-04 中 Linux 安装包所拥有的已配对 Runtime 启停/崩溃恢复仍为 incomplete。
未通过修改平台判断、伪造系统凭证后端或调用开发机解释器来声明这些产品功能通过。

## 环境与候选绑定

系统为 Ubuntu 24.04.1 LTS / WSL2，x86_64，内核
`5.15.167.4-microsoft-standard-WSL2`。Python 3.12.3，Node 22.23.2，npm 10.9.8。
真实 UI 使用 Xvfb、Electron 22.3.27、Electron 内置 Node 16.17.1 和软件渲染。
这次结果只覆盖此环境，不宣称已在原生 Linux 桌面发行版、Windows 或 Win7 重验。

`pyproject.toml` 固定的 cryptography 43.0.3、websockets 13.1、pytest 8.3.5、
pytest-asyncio 0.24.0、pytest-timeout 2.3.1、pydantic 2.10.6 和 ruff 0.11.13 均符合。
Linux 实际解析的 cffi 为 2.1.1，pycparser 为 3.11；完整实际依赖、安装源码逐文件
SHA-256 见 [Python 环境](evidence/linux/python-environment.json)，Desktop 依赖见
[npm 依赖树](evidence/linux/dependency-graph.txt)。Linux 解析结果不等同于 Windows
`distribution.lock.json` 中的解释器和平台 wheel。

候选、实际系统版本、包锁、构建输出及解释器 SHA-256 见
[environment.json](evidence/linux/environment.json)。此次 wheel 为
`artifacts/issue-97/linux/wheels/ideer_local_runtime-0.1.0-py3-none-any.whl`，SHA-256 为
`71f841502d9a3b7dca7b878c884e2b58ad4a58370188e6dcb008f8825f62370f`。
Linux 安装包 SHA-256 为不适用，本候选没有交付受支持的 Linux Runtime 安装包。
原 Windows 安装包哈希及验证范围保留在主报告中，不作为本次 Linux 证据。

测试仅使用隔离临时目录、临时密钥、内存测试身份和 loopback 受控对端。
没有真实账号、持久化生产凭据或专业软件。提交证据将工作区路径替换为 `<repo>`，
并移除 JUnit 主机名。原始日志保留在 `artifacts/issue-97/linux/`。

## 逐场景记录

| 场景 | Linux 自动结果 | 实际步骤、预期与实测 | 证据 |
| --- | --- | --- | --- |
| T97-01 | passed，独立 wheel；incomplete，完整 Linux 安装包 | 将 wheel 及依赖装入 `.cache/Linux wheel with spaces`，以系统 Python 的 `-I` 从临时工作目录启动 `core.desktop`，配置路径也含空格。两次启动均输出 `not-configured`、空任务列表，shutdown 与 EOF 均退出 0。导入来自安装目标，未从 Server/Runtime 源码导入。未执行 Linux 随附解释器安装验收 | [wheel-smoke.txt](evidence/linux/wheel-smoke.txt)、[复现脚本](evidence/linux/wheel-smoke.py)、[UI 截图](evidence/linux/desktop-startup.png) |
| T97-02 | passed，Linux 协议/真实 MCP 合同 | 用原 Server 协议固定件签名 HELLO/echo/MCP，经真实 WebSocket 和 MCP stdio 子进程传输。固定 echo 返回 `T97-linux-echo-marker`，MCP 返回 `T97-linux-mcp-marker`。验证设备响应签名、原 task ID 及 `run-97-linux` 回执；实际执行账本只有一行 | [signed-mcp.json](evidence/linux/signed-mcp.json)、[用例](evidence/linux/test_signed_mcp.py)、[JUnit](evidence/linux/signed-mcp.xml) |
| T97-03 | passed，Linux 协议/副作用检查 | 分别替换签名为无效值、设过期时间、重放合法任务、设置本地 DENY。返回 `SIGNATURE_INVALID`、`MESSAGE_EXPIRED`、`TASK_REPLAYED`、`LOCAL_POLICY_DENIED`，回执为 denied。每次检查账本仍恰好一行。重新创建客户端、MCP supervisor 与 TaskGuard，沿用 SQLite 数据库，重放仍被拒绝且计数为 1 | [signed-mcp.json](evidence/linux/signed-mcp.json)、[执行日志](evidence/linux/signed-mcp.txt) |
| T97-04 | passed，UI/边界及独立进程；incomplete，已配对 Linux Desktop Runtime 崩溃恢复 | 真实 UI 为 `missing/offline`，启停按钮禁用、无任务记录。验证旧桥接缺失、仅四个受控接口、非可信窗口 IPC 拒绝、sandbox/contextIsolation、无 Node integration、导航/弹窗/CSP 限制、界面退出及原生窗口关闭。向独立 wheel 进程发送通用 execute 消息不创建标记文件。无 OS 凭证后端时配置身份后返回 error、退出 1。原 POSIX MCP 后代清理及 Python 取消清理回归通过。未声称 Linux 拥有已安装的已配对 Runtime，也未声称补测了 Windows 的未确认回执崩溃窗口 | [desktop-smoke.txt](evidence/linux/desktop-smoke.txt)、[runtime-lifecycle.json](evidence/linux/runtime-lifecycle.json)、[wheel-smoke.txt](evidence/linux/wheel-smoke.txt)、[全量 JUnit](evidence/linux/runtime-tests.xml) |
| T97-05 | passed，Linux 迁移接续及独立安装 | 原测试与来源逐项校验通过，Runtime 静态门禁通过。以 `python -I -m pytest` 运行已安装的非 editable Runtime，228 passed / 5 Windows-only skipped。wheel 目标与候选 core 源码逐文件哈希一致，cryptography/websockets/cffi 从独立目标加载。旧仓实现未删除，迁移覆盖映射沿用原文档 | [runtime-source.txt](evidence/linux/runtime-source.txt)、[runtime-static.txt](evidence/linux/runtime-static.txt)、[Python 环境](evidence/linux/python-environment.json)、[迁移映射](../../runtime-migration.md) |

T97-02/03 使用进程内 Runtime 客户端及真实 MCP 子进程，没有伪装生产系统凭证后端。
客户端重建后的持久化重放验证不是整个 Desktop 应用的强制崩溃测试。
这些范围与 T97-01/04 未完成的 Linux 安装包步骤分开记录。

## 实际命令与结果

全部命令的参数、UTC 开始时间、墙钟耗时和退出码见
[commands.json](evidence/linux/commands.json)。以下命令从仓库根目录运行，均退出 0。

| 命令/检查 | 结果 | 墙钟耗时 |
| --- | --- | --- |
| `.venv/bin/python scripts/verify-runtime-source.py` | 固定来源验证通过 | 0.066 秒 |
| `.venv/bin/python -m ruff check local-runtime --select E9,F63,F7,F82` | passed | 0.095 秒 |
| `.venv/bin/python -I -m pytest local-runtime/tests -q -rs --junitxml=artifacts/issue-97/linux/runtime-tests.xml` | 228 passed，5 skipped，1 warning；pytest 报告 9.38 秒 | 9.641 秒 |
| `uv --cache-dir /tmp/ideer-97-uv-cache build --wheel --out-dir artifacts/issue-97/linux/wheels local-runtime` | 独立 wheel 构建通过 | 1.573 秒 |
| `uv --cache-dir /tmp/ideer-97-uv-cache pip install --offline --target '.cache/Linux wheel with spaces' artifacts/issue-97/linux/wheels/ideer_local_runtime-0.1.0-py3-none-any.whl` | 独立目标安装通过 | 0.132 秒 |
| `/usr/bin/python3.12 docs/acceptance/issue-97/evidence/linux/wheel-smoke.py '.cache/Linux wheel with spaces'` | 含空格路径、启停重开、EOF、IPC 拒绝、无凭证后端拒绝通过 | 2.889 秒 |
| `npm run verify:provenance`、`npm run typecheck`、`npm test`、`npm run build`、`node scripts/acceptance-graph.cjs artifacts/issue-97/linux` | 全部 passed；Desktop 4 passed，1 Windows-only skipped；IPC/依赖边界检查 passed | 合计 15.719 秒 |
| `DESKTOP_EVIDENCE_DIR=artifacts/issue-97/linux/ui xvfb-run -a npm run test:desktop` | 真实 Electron UI 检查 passed | 3.403 秒 |
| `IDEER_TEST_EVIDENCE=artifacts/issue-97/linux .venv/bin/python -I -m pytest docs/acceptance/issue-97/evidence/linux/test_signed_mcp.py -q --junitxml=artifacts/issue-97/linux/signed-mcp.xml` | 新补签名/真实 MCP/拒绝/持久化重放 1 passed | 1.506 秒 |
| `npm ls --all --json` | 当前依赖图完整，退出 0 | 1.117 秒 |

固定预期取自用例输入、既有协议错误码及操作系统权限规则，不从实测结果反推。
签名 MCP 用例连接/HELLO 等待上限 5 秒，任务回复上限 10 秒。
独立进程的状态与退出等待上限 5 秒。原 Desktop UI 状态等待上限 15 秒，
启动上限 30 秒。字符串、哈希、权限位、退出码和执行计数精确比较，无数值容差。

Linux 本次执行了 Windows 主报告剩余的四项非 Windows 用例：
`test_stdio_close_reaps_grandchildren_of_the_server_process`、
`test_written_private_key_is_never_world_readable`、
`test_default_store_is_unavailable_without_an_os_backend`、
`test_cli_auto_backend_reports_unavailability_as_a_stable_code`。全部 passed。
两个符号链接安全用例和 Python 取消时清理后代的原回归也均 passed。

五项 Runtime skip 均是原平台标记：随附 Windows 解释器/凭证端到端、Windows 路径大小写、
junction、Windows 独占文件句柄、Windows Credential Manager 往返。
Desktop skip 为 `test/runtime.test.ts` 中的 Windows 随附解释器拥有进程测试。
保留这些 skip，没有将其计为 Linux 已执行。

原回归有 websockets 的 `ConnectionClosed.code` 弃用警告，新独立用例有 pytest-asyncio
默认 fixture loop scope 提示，Desktop 有 Vite CJS API 弃用提示，均未造成失败。
`npm.cmd run dist:win` 和真实 Windows 安装流程本次为 unexecuted，沿用主报告原平台证据。
Win7 仍为 unexecuted，待验场景、依赖/兼容补丁与负责人 Neowyh 的归属保留在
[#131](https://github.com/Orbit-Crew/iDeer/issues/131) 和主报告的 Win7 handoff。
原生 Linux 打包及生产凭证后端缺口未转交 Win7 收尾票。

证据文件及补充用例的 SHA-256 索引见 [manifest.json](evidence/linux/manifest.json)。
补充 Python 用例的同级静态检查和 `git diff --check` 通过。
