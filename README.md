# Auto Issue Fix Codex Plugin

一个面向 Codex 的 Auto Issue Fix 插件：把 GitHub issue 转化为可治理、可审查、可回滚的自动修复流程。

它不是“让 AI 直接改代码并开 PR”的演示脚本，而是一个围绕真实维护场景设计的 AI agent workflow product：先理解 issue，再限定修改范围，运行验证，经过自动审查门，最后才允许创建 draft PR；如果任何环节不满足条件，就生成 fallback evidence，而不是继续冒险推进。

```text
Plugin repo: https://github.com/Conradgui/auto-issue-fix-codex-plugin.git
Product scope: dry-run evidence + review-gated / draft-auto issue fixing
Runtime: vendored RepoHarness snapshot under vendor/repo-harness
Default posture: dry-run first, live side effects require explicit maintainer authorization
```

## 产品定位

AI coding agent 的难点不只是“能不能写代码”，而是能不能进入真实工程维护流程。

真实的 issue fixing 需要回答这些问题：

- 这个 issue 的目标、边界和风险是什么？
- Agent 修改了哪些文件，是否越界？
- 测试是否真的运行，失败时留下了什么证据？
- PR body、commit message、分支名里是否泄露了内部路径、token 或 agent 痕迹？
- Maintainer 能否在 commit、push、draft PR 之前看到清晰的检查点？

Auto Issue Fix Codex Plugin 的产品目标是：**把 AI 修 issue 从一次性代码生成，升级为有证据、有门禁、有维护者控制权的自动化工作流。**

## 核心能力

| 能力 | 产品价值 | 风险控制 |
| --- | --- | --- |
| Dry-run preview | 在没有 GitHub 副作用的情况下预览修复计划和证据结构。 | 不 clone、不 push、不创建 PR。 |
| Review-gated execution | 让 agent 执行真实修复，但在高风险节点暂停。 | commit、push、PR 前保留人工确认点。 |
| Draft-auto PR | 在自动审查门通过后创建 draft PR。 | PR 永远是 draft，失败时生成 fallback evidence。 |
| Evidence package | 每次运行留下可审计记录。 | 支持复盘、交接、面试展示和维护者 review。 |
| Vendored runtime | 插件自带已验证的 RepoHarness snapshot。 | 不依赖用户本机全局 `repo-harness`，降低环境漂移。 |

标准 evidence 包括：

- `run-record.md`
- `run-record.json`
- `formal-report-summary.md`
- `pr-ready-fallback.md`
- `checkpoint.json`
- review gate artifacts

Evidence 默认写入目标 workspace 的 `.repo-harness/auto-issue-fix/<run_id>/`，也可以通过 `--evidence-dir` 指定。

## 用户流程

```text
GitHub Issue
  -> Codex 调用 Auto Issue Fix plugin
  -> dry-run evidence preview
  -> maintainer 确认授权和风险边界
  -> isolated clone + RepoHarness fix turn
  -> tests + diff scan + security / PR readiness gates
  -> draft PR 或 fallback evidence
```

推荐使用顺序：

1. 先 dry-run，确认 issue、证据结构和风险提示。
2. 确认你有目标仓库的维护权限。
3. 对授权仓库运行 `review-gated` 或 `draft-auto`。
4. 审查 evidence、diff、test logs 和 draft PR。
5. 由 maintainer 决定是否继续修改、关闭或合并。

## 安全与治理设计

Live mode 是有副作用的能力，因此默认设计偏保守：

- live execution 必须显式传入 `--confirm-maintainer-access`。
- 用户必须确认自己有权在目标仓库 push branch 和 open PR。
- live mode 可能 clone repo、修改文件、运行测试、push branch、创建 draft PR。
- 自动审查门可以阻断 PR 创建，并输出 fallback evidence。
- PR-facing 内容会阻断或脱敏 secret-shaped strings、本地绝对路径和不适合公开的 agent 痕迹。
- `.repo-harness.toml`、`.pytest-temp-*`、`.venv`、provider keys、GitHub tokens、session JSON 和本地路径 dump 不应提交。

这个插件不是“自动修任何公开仓库”的工具。它面向的是用户维护或被明确授权修改的仓库。

## 为什么拆成独立插件仓库

`Conradgui/repo-harness` 是核心 runtime；本仓库是面向 Codex 安装和分发的产品化封装。

这样拆分有几个产品和工程收益：

- 用户只需要安装一个 Codex plugin repo URL。
- 插件不依赖用户全局安装的 `repo-harness`。
- `vendor/repo-harness` 通过 git subtree 管理，既能继承主仓库进度，又不会自动漂移。
- RepoHarness 可以继续快速迭代；plugin 只在经过 release gate 后同步升级。
- 插件层只维护产品入口、skill、adapter、测试和文档，不污染核心 runtime。

当前 vendored source 记录在：

```text
vendor/REPO_HARNESS_SOURCE.txt
```

## 安装

把这个仓库 URL 提供给 Codex 作为 plugin 安装源：

```text
https://github.com/Conradgui/auto-issue-fix-codex-plugin.git
```

插件入口：

- Manifest: `.codex-plugin/plugin.json`
- Skill: `skills/auto-issue-fix/SKILL.md`
- Adapter: `scripts/auto_issue_fix.py`
- Diagnostics: `scripts/doctor.py`

安装后，建议让 Codex 先执行一次 dry-run preview，而不是直接进入 live mode。

## 快速开始

在目标 workspace 中检查环境：

```powershell
python <plugin-root>\scripts\doctor.py
```

无副作用预览：

```powershell
python <plugin-root>\scripts\auto_issue_fix.py --repo owner/name --issue 123 --dry-run
```

授权仓库的 live draft PR workflow：

```powershell
python <plugin-root>\scripts\auto_issue_fix.py --repo owner/name --issue 123 --mode draft-auto --test-command "python -m pytest -q" --confirm-maintainer-access
```

如果从插件仓库目录内调用 adapter，需要显式指定目标 workspace：

```powershell
python scripts\auto_issue_fix.py --repo owner/name --issue 123 --dry-run --workspace-root C:\path\to\target-repo
```

## 架构

```text
Codex Plugin
  -> skills/auto-issue-fix/SKILL.md
  -> scripts/auto_issue_fix.py
  -> vendor/repo-harness/repo_harness.auto_issue_fix
  -> GitHub issue context
  -> isolated workspace
  -> fix turn + tests + review gates
  -> draft PR / fallback evidence
```

关键设计：

- **Plugin adapter boundary**：插件层只负责 Codex 入口、workspace guard、vendored import 和 evidence 兼容。
- **Vendored RepoHarness**：运行时来自 `vendor/repo-harness`，adapter 会校验 import 来源，避免误用全局包。
- **Evidence-first product contract**：无论 completed、blocked、failed、paused，终态都应留下可审查证据。
- **Subtree upgrade path**：后续同步主仓库时必须记录 upstream SHA，并重新跑 release gate。

## 质量与验证

当前版本发布前完成了以下验证：

```text
plugin adapter tests: 7 passed
vendored Auto Issue Fix focused tests: 66 passed
vendored RepoHarness full regression: 310 passed, 1 skipped
plugin manifest validation: passed
ruff: passed
git diff --check: passed
plugin-maintained sensitive scan: zero hits
subagent code review: P0/P1 cleared
```

Release checklist:

```text
docs/release-checklist.md
```

## 维护与同步

`vendor/repo-harness` 来自：

```text
https://github.com/Conradgui/repo-harness.git
```

同步命令：

```powershell
git fetch repo-harness main
git subtree pull --prefix vendor/repo-harness repo-harness main --squash
```

每次同步后必须：

- 更新 `vendor/REPO_HARNESS_SOURCE.txt`。
- review live mode、provider config、evidence、maintainer access 相关变化。
- 运行 focused tests 和 full regression。
- 运行敏感信息扫描。
- 不直接在 `vendor/repo-harness` 中做 plugin-only 修改。

完整流程见：

```text
docs/syncing-repo-harness.md
```

## 这个项目展示了什么

从 AI 产品经理视角，这个项目重点展示的不是“我让 AI 写了代码”，而是：

- 如何把 AI coding capability 包装成可安装、可维护、可升级的 plugin product。
- 如何为高风险 agent action 设计 dry-run、review-gated、draft-auto 三种模式。
- 如何把 evidence、fallback、checkpoint、maintainer trust 变成产品要求，而不是事后补丁。
- 如何在快速迭代的 core runtime 和稳定分发的 plugin repo 之间设计边界。
- 如何把 focused tests、full regression、subagent review 和 release gate 组合成质量闭环。

目标不是让 AI 修 issue 看起来“很神奇”，而是让它在真实工程环境里足够可信、可控、可复盘。
