# 变更记录 / Changelog

## 0.9.0 — 项目惯例与按需加载 / Project conventions and on-demand reading

- 对照同一业务域的现行实现，按变化原因判断复用边界。仅本地自测选读工作流。对外访问和授权判断仍需协议。保留旧版策略兼容。
- Compare active implementations in the same domain and consider why they change before sharing logic. Local self-tests read the workflow module alone. External access and authorization decisions still require the specification. Existing policy formats remain supported.

- 开发中主动验证也要先核对外部副作用。Kit 说明补充私有文件保护。评测按模型分开汇总答案和读取证据。
- Check for external effects before developer-initiated tests. Kit guidance covers private files. Evaluation reports separate answer and reading metrics per model.

## 0.8.0 — Java 与设计取舍 / Java and design decisions

- 根据交付时限、规则的预期使用时间和失败代价选择改法。把必要重构限制在受影响的调用路径，避免无关格式调整，保留既有契约和用户未提交的修改。
- Java 规约明确固定业务阈值的命名、配置归属和参数对象的取舍。独立跨栈审查的接入示例与严格评测保持一致。
- 相比 v0.7.0，入口、选读方式和授权规则不变。支持从 v0.5.1、v0.6.0 和 v0.7.0 直接升级受管安装。

- Choose changes based on urgency, expected lifetime and failure cost. Limit refactoring to affected paths, avoid unrelated formatting, and preserve existing contracts and uncommitted work.
- Java guidance covers named business thresholds, configuration and parameter objects. The cross-stack review example now matches the strict evaluation.
- Entry points, rule selection and authorization are unchanged from v0.7.0. Managed installations can upgrade directly from v0.5.1, v0.6.0 and v0.7.0.

## 0.7.0 — 增量开发与维护 / Maintaining existing code

- 设计规约明确何时共用判断、如何复用单笔业务规则和简化主流程。审查时核对需要同步调整的入口和应保留的差异。
- 入口和六份规约的选读方式不变。继续支持 v0.6.0 策略与受管升级。

The design and review modules cover shared decisions, batch operations and changes across callers. The entry point and loading rules remain unchanged. Managed projects and policies from v0.6.0 remain supported.

## 0.6.0 — 按需使用工程规约 / Engineering rules on demand

- 六份规则补充设计取舍、并发写入、前端竞态、审查证据、修复回归和人工交接。普通文案无需加载专项文件。
- 入口按任务和技术栈选读。完整包与轻量包使用相同正文，私有映射和授权继续由使用方保管。
- 区分只读审查与执行验证。外部操作按动作核对授权，本地开发无需额外团队策略。
- 严格评测覆盖 25 个场景，重复读取仅作诊断。快速模式保持两次会话。兼容 0.5.1 单层与分层策略，受管安装可用新版工具原地升级。

The six modules now cover concrete failure cases and review evidence. Both packages share the same rules. Private policy stays outside the distribution. Review stays read-only. External actions require scoped authorization. Local work needs no extra team policy. Strict evaluation covers 25 sessions and reports repeated reads for diagnosis. Quick mode still uses two. Existing 0.5.1 policies and managed installations remain supported.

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
