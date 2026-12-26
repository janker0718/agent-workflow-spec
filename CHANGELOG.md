# 变更记录 / Changelog

## 0.5.1 — 开源发行包 / Open-source distribution

- 安装只检查选定入口，支持换行符转换和卸载保留未知文件后重装。保留旧版策略兼容性。
- 发布包统一白名单，离线检查版本、文档链接和常见敏感内容。
- 评测新增 --strict 逐题会话和三种策略对照，分开报告答案与读取证据。

This patch supports LF and CRLF, scopes lifecycle checks to selected clients and allows reinstalling alongside unknown files. Packaging checks cover versions, links and common sensitive strings. Strict evaluations add fresh sessions and three policy controls.

本开源发行包补充了双语文档、社区模板和离线 CI 配置。安装器、评测器、规则及协议正文与冻结版一致。
This distribution adds bilingual documentation, community templates and offline CI configuration. The installer, evaluator, rules and normative text are unchanged.

## 0.5.0 — 历史草案 / Earlier draft

- 新增 R11、两组共十道行为样本、随机读取标记和脱敏报告。仅显式 --live 调用真实模型，CI 默认不联网推理。
- 从 0.4.0 升级使用新版 aw.py update，策略输入仍兼容。报告格式为实验性，详见 [评测说明](BENCHMARK.md)。

Added opt-in behavioral simulation and redacted reports.

## 0.4.0 — 历史草案 / Earlier draft

- 新增 R10 与 aw.py 项目级安装、预览、诊断、升级、卸载。保留适配包导出。
- 原有无清单入口需先人工核对，参见 [迁移说明](LIFECYCLE.md)。0.3.0 分层输入继续有效。

Added project installation, diagnostics, updates and removal.

## 0.3.0 — 历史草案 / Earlier draft

- 新增 R8 权限收紧与偏好继承，R9 明确客户端导出的公开边界。
- 新增 policy.py、分层策略和任务示例。单层测试兼容旧版。分层输入须显式使用 0.3.0 基线，迁移和回退见 [LAYERS.md](LAYERS.md)。
- 导出包增加 LAYERS.md。旧版本无法解释新增限制，回退前须恢复对应策略并重新核验。

Added policy layers, permission limits and export boundaries.

## 0.2.0 — 历史草案 / Earlier draft

- 新增离线项目适配器，支持 Codex、agy、Cursor、Claude Code 和组合入口。Orca 跟随实际 Agent。
- 新增导出边界检查，拒绝覆盖现有目录。单层策略格式和 21 个行为样本不变，接受 0.1.0 策略。
- 升级时保留本地入口和策略，在空目录比较新版。回退可使用 0.1.0 源包和原策略。

Added client-specific entry files and offline exports.

## 0.1.0 — 历史草案 / Earlier draft

- 七条核心规则、六个可选模块、虚构团队策略和离线判定器。

Introduced seven core rules, six optional modules and an offline evaluator.
