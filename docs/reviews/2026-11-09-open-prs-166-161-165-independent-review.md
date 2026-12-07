# Open PRs #166 / #161 / #165 independent review (2026-11-09)

## Why this review

The task was to pick the first eligible open issue and implement it. Screening
result: every directly implementable open issue already has an open PR, so no
implementation was started. Instead, all three open PRs received a read-only,
two-axis independent review (Standards / Spec, parallel sub-agents per
`docs/code-review.md` precedent). Nothing was posted to GitHub and no branch was
touched, per `docs/agents/issue-tracker.md` ("Do not post comments or change
issue state without authorization").

## Tracker state at review time (2026-11-09)

| Issue | PR | PR state | CI | Mergeable vs develop |
|---|---|---|---|---|
| #98 检索问答引用到页 | #166 | open, non-draft, updated 11-08 | SUCCESS (static-and-contract, windows-package) | conflicts: `scripts/desktop-smoke.cjs`, `src/main/runtime.ts`, `test/security.test.ts` |
| #103 只读 SQL 窗格 | #161 | open, non-draft, updated 11-09 | SUCCESS | conflicts: `local-runtime/core/desktop.py`, `scripts/desktop-smoke.cjs`, `src/main/index.ts`, `src/main/runtime.ts`, `src/preload/index.ts`, `test/security.test.ts` |
| #120 Win7 能力矩阵 | #165 | open, non-draft, updated 11-09 | SUCCESS | conflict: `package.json` only (mechanical: #89 ledger arrived on develop via PR #164 while the branch integrated it directly) |

Remaining open issues #51 (wayfinder map) and #70 (total spec) are planning/umbrella
tickets; #51 is marked complete, #70's 49 implementation sub-issues are all closed
or covered by the three PRs above.

Diff scopes reviewed (own deltas, develop-sync merges excluded):

- PR #166: `9845dab..0dacfa8` (commits 5f7b2bc, 8eae5f5, 0dacfa8; 25 files, +2062/−215)
- PR #161: `45ade88..4fa1cb5` (commits 104c6c9, 72c79e0, a837990; 15 files, +1815/−21)
- PR #165: `90e6fbf..97ab45e` (commits 14d3fa9, 6052c4c, d539679, 97ab45e; 13 files) — the branch's #89 ledger commits (6c9aeb8, e46c423) are baseline (PR #164 on develop), not this PR's work.

CI was green at review time but was not re-run locally; findings are from
static reading of the diffs plus repo sources.

---

# PR #166 — feat(knowledge): library search citations (#98)

## Standards

**Security invariant (外部页面不得调用可信桥 / 无未受管执行旁路): respected.** New
`desktop:knowledge:search` channel follows the existing ladder exactly:
`requireMainFrame` + auth gate (src/main/index.ts), pre-runtime validation and a
bounded, field-by-field reply projection in src/main/runtime.ts, exact-shape gate +
single-slot queue in desktop.py, and `test/security.test.ts` channel pin updated
with explanatory comment in the file's established style. Read-only compute; no
physical paths cross.

**Documented standards: no hard violations found.**

- GLOSSARY.md: user-facing strings use canonical/established phrasing (依据不完整、已过期、原件已不在、版本 R{n}); no synonyms of canonical terms introduced.
- docs/agents/issue-tracker.md: diff contains no GitHub mutations.
- AGENTS.md / docs/local-disk-usage.md: no scripts or env-dependent commands added; `test/knowledge-search.test.ts` uses `mkdtempSync(join(tmpdir(),…))` + `rmSync` cleanup, matching established precedent (cad-bridge, artifact-download, component-pack tests) — borderline vs the `<checkout>.tmp` rule, but repo precedent overrides; not counted as a violation.
- Python style is consistent with neighbors (module docstring updates, fixed-category errors, `#98` anchors, function-local imports matching file convention).

**Baseline smells (all judgement calls):**

1. **Duplicated Code** — the inline bounded-projection helpers are redefined per handler in `src/main/runtime.ts`; the new knowledge-search handler adds a 7th instance, and two variants coexist: strict `input.length > 0 && input.length <= limit` (new hunk) vs `input.slice(0, limit)` in six siblings. A module-level `text`/`integer` would remove the drift risk.
2. **Contract drift / optional-by-accident** — `KnowledgeSearchView.auditTaskId` is declared required in `src/shared/desktop.ts`, but `platform_chat.knowledge_search` sets the key only when `self.audit is not None`; TS tolerates it via `text(outcome.auditTaskId, 64)` → `''`. Type should be optional or Python should always emit the key.
3. **Data Clumps (minor)** — the `(kbId, revisionId, query)` triple travels flat through preload → ipcMain → runtime → wire, while sibling `knowledgeGraph`/`knowledgeWiki` bundle a command object. Flat matches `publishKnowledge(kbId, revisionId)` precedent, so low priority.
4. **Long Method (minor)** — `platform_chat.py::knowledge_search` (~80 lines) mixes validation, workspace grant, engine seam, and audit record; scale matches neighbor methods and the audit block is cohesive, so acceptable.

The PR's own dev-log/review.md already self-caught the workspace error-code bug and layout-read hot-path issue; dispositions match the code as merged.

**Hard violations 0, judgement-call smells 4.**

## Spec

**(a) Missing / partial requirements**

1. **问答 half of the locator is partial.** Spec: "问答/检索结果标注库、Revision、文档与命中位置（页/表）". The graph **ask** (`KnowledgeGraphAskResult`) still cites only document level (`来源 {filename} · 指纹…`, src/renderer/src/components/KnowledgeGraphSection.tsx); this PR adds it only the 依据不完整 banner, no 页/表 hit positions. Page/table citation works for 检索 (library search UI + broker tool results via the new shared `answer_frozen_revision` seam in local-runtime/core/file_service.py, receipt-pinned per test_knowledge_search.py:549). QA answers citing a page remain broker-tool-receipt-only.
2. **"关联可查" is thinner on the user-search path.** Spec: "引用与 Tool Receipt/检索凭据关联可查". The user library search shows the credentials summary and only a 12-char prefix "本机审计记录 4444…"; there is no UI/bridge way to open the audit row itself (durable row lives in `audit.db`, hash-chained `LocalAuditLog`, keyed by the bridge command id — local-runtime/core/platform_chat.py:2630-2658). The broker path does pin citations to receipts with `result_hash` (tested), so the criterion holds there.

**(b) Scope creep**

Essentially none. The KnowledgeGraphSection banners extend the honesty clause ("离线或部分失败如实说明依据不完整") to existing QA surfaces; dev-log edits, `scripts/desktop-smoke.cjs` (1 line) and the security.test.ts channel-list update are consequential. New IPC `desktop:knowledge:search` is the issue's own surface.

**(c) Implemented but looks wrong**

1. **Truncation message can lie.** In `SearchCitations` (docLibraryPane.tsx), when `evidenceComplete=false` with `missing=[]`, the banner unconditionally says "依据不完整：命中数量达到上限…". But `evidenceComplete` can also be false from `servableUnknown` (BM25 servability read failed — exactly the no-missing/no-truncated case, knowledge_search.py:328-334), which would display a false truncation claim instead of "依据不完整" plain.
2. **Malformed line renders "行 -1"/"行 0".** runtime.ts projects `line: integer(...)` → -1 fallback; Python projects 0; `describeSearchLocation` prints it unconditionally. Cosmetic, bounded.

**Verified good:** citations show 库 kbId / 版本 R / 文档 / 第 x 页 · 行 y · 表 z / 指纹, never invented anchors (no layout → null, tested); honest partial evidence (`evidenceComplete`, structured missing with reasons, literal fallback `fallbackReason`, drifted content never substituted); audit record is durable SQLite written before reply and fails closed (`KNOWLEDGE_SEARCH_FAILED`, tested); bridge-contract tests (test/knowledge-search.test.ts incl. real-Runtime refusal) plus three Runtime-side Python suites (~30 tests) cover the citation chain end to end.

---

# PR #161 — feat(datasets): read-only SQL pane (#103)

## Standards

**Hard violations: none.** GLOSSARY is respected (`平台项目` in pane labels/dialogs;
`原件` used in the 附件去向 sense; 结果入会话 prefills the composer, matching
提示词模板's "预填不自动发送"). No issue-tracker mutations; no cache/temp rules
implicated; Python style (fixed-category errors, queue gate, docstrings) matches
neighboring modules.

**Security invariant "外部页面不得调用可信桥 / 无未受管执行旁路": passes.**
`desktop:sql` has `requireMainFrame` (parity with `desktop:datasets`,
src/main/index.ts:995, :1047); bridge stays `Object.freeze`d. The engine fence is
layered: head check + authorizer deny-by-default + function allowlist +
one-statement `execute` + VM budget — note `WITH … INSERT` passes the `"with"` head
check but is correctly denied by the authorizer. Wire results are re-mapped
(`toSqlQueryResultView`) before settling, matching the datasets family idiom.

**Judgement-call smells:**

1. **Shotgun Surgery (repo-idiom level, highest merge risk).** One family = edits to desktop.py (queue+gate+poll block), runtime.ts (import line, pending map, dispatch cascade, close-handler rejection loop), preload, shared types, and four single-line inventories (`security.test.ts` 49-item channel array, `desktop-smoke.cjs` key list, dock-view/unwired id lists). All listed conflict files turn on one-line insertions develop also edits; resolution must keep both entries sorted and must not drop a pending-family rejection line (silently converts close into 60s timeout) or break desktop.py's poll/emit pairing (sql sits between datasets and models).
2. **Duplicated Code.** Command validation is verbatim-identical in src/main/index.ts:1049-1052 and `RuntimeProcess.sqlQuery` (src/main/runtime.ts:1096-1098) — same hex regex, 10k cap, key-count check. Defense-in-depth is the repo idiom, but a shared predicate would pin the two together.
3. **Feature Envy (mild).** local-runtime/core/sql_query.py imports four private names from datasets.py (`_SheetTable`, `_column_types`, `_read_source`, plus `_SheetTable` typing) — the `_parse_gate`/`parse_dataset_tables` extraction is right; the underscore imports argue those names should be public.
4. **Duplicated Code.** `parse_dataset_tables` re-encodes `parse_dataset`'s try/xlsx-else-csv/except-tuple shape (local-runtime/core/datasets.py:362-390 vs :320-335).
5. **Redundant slice.** `tables = tables[:MAX_DATASET_SHEETS]` then re-sliced again in the `registered` comprehension (sql_query.py).

**Hard violations 0, judgement-call smells 5.**

## Spec

**Verified against acceptance criteria**

- **只读 SQL 可用 / fence**: Engine is stdlib SQLite in local-runtime/core/sql_query.py — a per-query in-memory copy of one registered dataset. The fence is runtime-side: `DatasetRegistry.find_query_target` requires this identity's binding + `status='ready'`; the scope fence (`scope != workspace.scope()` → `SQL_QUERY_IDENTITY_CHANGED`) is in `local-runtime/core/desktop.py`. The renderer never passes a path; only the registry's `source_path` is read (size-bounded via `_read_source`). Arbitrary files and other identities answer `NOT_FOUND`/`IDENTITY_CHANGED`. Good.
- **写语句与副作用函数被拒绝**: enforced in the engine, not the renderer — SQLite authorizer denying everything except the SELECT read path, a pure-function allowlist (no `random`, `load_extension`, `sqlite_*`), single-statement discipline, and a statement-head gate. `WITH x AS (...) INSERT` passes the head gate but is caught by the authorizer — and is explicitly tested (`test_write_statements_are_refused...` parametrization). Runtime seam tests exist and match the house style: `local-runtime/tests/test_sql_query.py` (667 lines: write/multi-statement/function refusal, all four limits, VM budget, scope fence, wire gate, real round-trip).
- **限量**: 200 rows / 64 cols / 512 cell chars / 256k total chars, every cut marked (`truncated*` flags) and displayed as tags in the pane — truncation, not silent.
- **失败/超时如实显示**: fixed `SQL_QUERY_*` categories only; pane maps codes to honest hints, no invented causes.
- **结果入会话**: via the #84 prefill draft (`requestPrefill`) as markdown table or CSV with provenance — never auto-sent. Tested in `test/sql-pane.test.tsx`.
- Bridge (`test/sql-bridge.test.ts`), IPC-allowlist (`test/security.test.ts`), and smoke bridge-surface updates all consistent.

**Findings**

1. **Partial — 超时**: spec "查询失败/超时如实显示". There is no wall-clock timeout in the engine (deterministic VM budget is the stand-in); the 60s timeout lives in `src/main/runtime.ts` and abandons the promise, but the Python query keeps running and the single-slot queue then answers `SQL_QUERY_BUSY` until it finishes. Display stays honest ("已放弃"), but an over-budget query blocks further queries up to the VM budget while also stalling the whole device loop (the SQL handler runs inline in the single device thread).
2. **Interpretation note — "限本项目"**: the fence is the identity/workspace scope, not the platform project; a dataset imported under `projectId: prj_1` is queryable regardless of current project selection. Consistent with the #102 device-local dataset model, but it is an interpretation of "本项目".
3. **Minor scope creep**: `test/security.test.ts` adds unrelated assertions pinning the `field` pane component; `datasets.py`'s `_parse_gate`/`parse_dataset_tables` refactor is supporting and behavior-preserving (shared gate with #102, justified).
4. **Minor**: `toSqlQueryResultView` derives `rowCount` from the sliced rows, so a hypothetical >200-row engine answer would silently under-report instead of failing as protocol drift — currently unreachable since the engine caps at 200, and shapes are pinned by tests.

**No missing acceptance criteria; read-only enforcement and limits are genuinely runtime-side.**

---

# PR #165 — feat(acceptance): capability×system matrix (#120)

## Standards

Review scope: `90e6fbf..97ab45e` — 13 files, all acceptance-bookkeeping (#120).
The delta is clean of #89 content: `package.json` gains only `verify:matrix`
(+1 line); the `verify:ledger` line is the known mechanical overlap with PR #164,
not new work here.

**Documented standards (no hard violations found)**

- AGENTS.md: no writes anywhere — the script is read-only (reads matrix/ledger/package.json, no fs writes); report docs describe work in a separate worktree with `.cache` seeding, per the hygiene rule. `docs/acceptance/system-matrix.md` 校验 section correctly shows `. .\scripts\project-env.ps1` before direct invocation, and the npm script wraps via `project-env.cjs`.
- No GitHub mutations; only a CI step addition in `.github/workflows/desktop-pr.yml`.
- GLOSSARY: canonical terms (三层验收/台账/未记录/未执行) used consistently; 未达标/逐项明示/不硬凑 quote the #120 ticket itself. (Note: GLOSSARY.md does not exist at branch tip, so no update obligation.)

**Evidence handling — sound.** Non-array evidence is flagged, not crashed or
silently passed (`checkEvidence` in scripts/verify-system-matrix.cjs:
`if (!Array.isArray(list)) { findings.push(...) }`), with a dedicated test ("a
non-array evidence value is a violation too"). 未记录 requires zero evidence/date;
不适用 is reserved with note+evidence rules; paths are existence-checked,
traversal/backslash/absolute rejected. Fabricated anchors (unknown T131/W7 ids)
are rejected.

**Judgement-call smells**

1. **Duplicated Code** — `isCalendarDate`, `isRepositoryRelativePath`, `exactKeys` are byte-identical (comments included) to `scripts/verify-capability-ledger.cjs`; `checkEvidence` is a near-copy with different emptiness semantics. Since the matrix script already reads the ledger, a shared `scripts/lib` helper would prevent shape drift.
2. **Hard-coded external anchors** — `KNOWN_SCENARIOS` synthesizes `T131-01..08`; the W7-01…08 set matches docs/validation.md's 8-row table, but the T131 count is an external-ticket assumption that can't be machine-checked (comment acknowledges the extension protocol). Acceptable, but drift-prone.
3. **Redundant invariant enforcement** — the COMMAND_WHITELIST↔package.json drift check exists both in `main()` and in a test; one would suffice.
4. **Inconsistent import style** — `test/system-matrix.test.ts` uses mid-test `require('../scripts/verify-system-matrix.cjs')` for COMMAND_WHITELIST while the same module is statically imported at top; the sibling ledger test imports statically.
5. **Long Function** — `checkCell`/`validateMatrix` (~90/~150 lines) mix status rules, entry rules, and ledger lockstep; mild, matches sibling script's style.

**Hard violations 0, judgement-call smells 5.**

## Spec

**Coverage (AC1) — met.** `system-matrix.json` has 48 rows = 46 `能力` + 2 `治理`,
locked to the baseline #89 ledger: `scripts/verify-system-matrix.cjs` reads
`docs/acceptance/capability-ledger.json`, fails on missing/duplicate ledger rows
and on any id/kind/name mismatch. The 46 number is derived from the ledger, not
re-enumerated — single source of truth confirmed. Matrix drift is CI-blocked
(`verify:matrix` wired into desktop-pr.yml static lane).

**Honesty (AC2/AC3) — exemplary, no fabrication.** Closed five-state vocabulary
`已验收/部分验收/未执行/未记录/不适用`, machine-enforced (`未记录` must carry zero
evidence/date; `已验收` needs in-tree evidence + date). Report states:
"modernWindows 列 = 台账候选层切片：未执行 6、未记录 41、不适用 1", "两列零格
`已验收`；46 项能力全部未达标", and for AC2: "partial (accounting established;
acceptance unexecuted)…全量验收本身未执行…AC 复选框保持未勾"; plus "工单
open/closed 与实现分支是否并入 develop 都不是证据". Nothing claims real-machine
acceptance; the `dist:win` build explicitly "矩阵任何格子都不因本次构建而翻状态".

**未达标明示 (AC4) — met.** Verifier prints `below bar (未达标) 46/46` per row;
win7 `不适用` for a capability row requires in-tree incompatibility evidence +
note ("不硬凑"), modernWindows `不适用` forbidden for capability rows.

**#131 mapping (AC5) — met.** `retirement-conditions.md`: ①未达成/②③未开始, no
proxy signatures, condition ① recomputed from `verify:matrix`, explicit "本文自身
永远不产生确认".

No 工单关闭=验收通过 claim anywhere (asserted inversely). Scope creep: none
material; CI wiring of `verify:ledger` correctly left to #89.

**Findings**

(a) Missing/partial (inherent, honestly declared): AC2 "现代 Windows 全量验收完成
并记账" — acceptance unexecuted; AC3 "Win7 真机专项…结果如实" — unexecuted.
Correct per issue order ("先现代…Win7 专项放最后"); ticket must not close as
acceptance-complete.

(c) Weak spots:

1. Ledger lockstep silently skips when a ledger row lacks `layers.candidateAcceptance` (`ledgerStatus` null → no equality check). No live gap today, but a future layer-less row escapes lockstep.
2. `system-matrix.md` claims "矩阵永远不领先于台账叙事", but enforcement only requires a 1–200 char note for divergence — note content is unvalidated, so the matrix can legally lead the ledger with any explanation. Doc overstates the guarantee.
3. Below-bar counts any row not `已验收` on both systems — broader than spec's "上不了 Win7" sense, but over-inclusive is the honest direction.

---

# Aggregate

| PR | Hard violations | Judgement-call smells | Spec gaps (actionable) | Verdict |
|---|---|---|---|---|
| #166 (#98) | 0 | 4 | 问答侧页/表定位 partial；"关联可查" UI 薄；截断文案可能说谎（servableUnknown 情形）；行号 -1/0 渲染 | 可合并；发现可作 follow-up |
| #161 (#103) | 0 | 5 | 引擎无墙钟超时（VM budget 顶替，忙等占住设备线程）；"限本项目"按身份/工作区围栏解释 | 可合并；超时语义建议 follow-up |
| #165 (#120) | 0 | 5 | AC2/AC3 未执行（如实申报，属工单固有顺序）；ledger lockstep 对无 layers 行静默跳过；md 自称的保证强于实现 | 可合并；不得以"验收完成"关闭工单 |

Worst per axis: Standards — all three PRs share the same top risk, the
single-line inventories (security.test.ts channel array, desktop-smoke.cjs key
list, package.json scripts) that conflict with develop and must be resolved in
sorted order without dropping pending-family rejection lines (#161) ; Spec —
PR #166's truncation banner can display a false claim (servableUnknown case) and
PR #161's engine-side timeout absence, both small but user-visible honesty gaps
in features whose whole point is honesty.

Disposition: findings are recorded here only. Per docs/agents/issue-tracker.md,
posting them as GitHub review comments requires explicit user authorization.
