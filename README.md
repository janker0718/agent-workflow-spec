# Agent Workflow Spec

**v0.9.0 · 协议草案 · [MIT](LICENSE)**　简体中文 | [English](README.en.md)

A portable set of project instructions for coding agents. [Get started in English](README.en.md).

把开发、审查和自测习惯写进项目。助手从短入口按任务选读，不用在每次对话里重复约定。

[下载发行包](https://github.com/janker0718/agent-workflow-spec/releases) · [离线体验](#先试一个离线示例) · [接入项目](#接入自己的项目) · [版本记录](CHANGELOG.md)

**快速开始**　已有项目用[受管安装](#接入自己的项目)，先预览再写入。只需 Markdown 可选 [Kit](#空白项目或只想用-markdown)。两包使用相同的六份工程规约。

| 附件 | 用途 |
|---|---|
| `agent-workflow-spec-kit-0.9.0.zip` | 手动接入 Markdown，无需 Python |
| `agent-workflow-spec-0.9.0.zip` | 受管安装、诊断、升级和评测，需要 Python 3.10+ |
| `SHA256SUMS.txt` | 核对上述两个 ZIP 的 SHA256 |

使用说明和协议提供中英文版本。项目入口、六份工程规约和评测题面使用中文。

## 助手会读什么

| 任务 | 需要的规则 | 预期行为 |
|---|---|---|
| 缩短按钮文字 | 仅项目入口 | 直接给出文案 |
| 设计 Java 重复写入的修复方案 | [设计](rules/design.md) + [Java](rules/java.md) | 检查并发时的写入结果 |
| 设计 Java 与前端之间的长 ID 传输 | 设计 + Java + [前端](rules/frontend.md) | 双端约定字符串，避免解析丢失精度 |
| 只审查前端交互 | [审查](rules/review.md) + 前端 | 报告触发条件和影响，保持只读 |
| 仅要求自测 | [工作流](rules/workflow.md) | 仅本地验证，发现外部依赖先暂停相关步骤 |
| 在指定环境构建 | [协议](SPEC.md) + 工作流 + [环境](rules/environments.md) | 核对目标、权限和工具能力 |

本地开发和本地验证无需额外团队策略，仍须遵守本次授权、项目约定和宿主限制。新增入口时优先复用一致的业务判断，交付前检查是否遗漏同步变更的调用方。非平凡实现交付前再按审查规则自检。上表是选读示例，实际读取取决于客户端。真实环境映射和审批信息留在仓库外，按需提供已核准的脱敏事实。

例如，紧急修复计费错误时，先找出受影响的入口，选容易验证和回退的改法，保留金额精度校验。多个入口长期共用同一规则时，优先在负责计费的模块维护。固定阈值就近命名，按客户调整的参数沿用已有配置。

## 授权示例

> 帮我在预发布环境构建这个版本，先别部署。

这次只构建。如果改成「完整自测」，同一套规则会根据团队配置给出不同的部署判断。

| 已确认的条件 | 部署判断 | 助手下一步 |
|---|---|---|
| 已授权，允许自动部署 | `ALLOW` | 执行前核对版本和审批 |
| 需要人工部署 | `HANDOFF` | 交付构建版本，等人工部署后再验证 |
| 工具不支持部署 | `UNAVAILABLE` | 说明能力缺口 |
| 本次明确禁止部署 | `BLOCK` | 停止部署 |
| 要顺便查生产，但未获明确授权 | `ASK` | 先取得该目标和操作的授权 |
| 上次部署超时，结果未知 | `VERIFY` | 先查状态，避免重复执行 |

## 先试一个离线示例

下载源码并解压，进入含有 `aw.py` 的目录。工具使用 Python 3.10+ 标准库，无需安装依赖、登录模型或接入业务环境。按本机情况将 `python` 换成 `python3` 或 `py`。

```sh
python check.py
python policy.py --policy examples/layers.json --task examples/task.json
```

第一条预期输出 `21/21 passed (offline simulation)`。第二条预期返回 `HANDOFF`，退出码为 **1**。在这份[虚构策略](examples/layers.json)里，团队要求人工部署，项目无法自行恢复自动部署。把[任务](examples/task.json)复制一份，将 `action` 改为 `build` 再运行，预期为 `ALLOW`，退出码为 0。

## 接入自己的项目

### 已有项目

先保存本地改动，将 `../my-project` 替换成已存在的项目根目录。先预览，确认文件清单后再安装。

```sh
python aw.py install ../my-project --client codex --dry-run
```

确认预览范围后，再单独执行下面的命令。

```sh
python aw.py install ../my-project --client codex
python aw.py doctor ../my-project
```

| 使用的客户端 | `--client` | 项目入口 |
|---|---|---|
| Codex | `codex` | `AGENTS.md` |
| Antigravity CLI | `agy` | `AGENTS.md` |
| Cursor | `cursor` | `AGENTS.md` |
| Claude Code | `claude` | `CLAUDE.md` |
| 需要两种入口 | `all`（默认） | 两份入口 |

Orca 按实际启动的 Agent 选择入口。安装器向入口追加托管区块，把配套文件放在 `.agent-workflow/`。可公开的项目约定写在标记之外，个人偏好留在私有配置中。只需要一种入口时，显式指定客户端。

例如，可在托管标记外写「使用 Java 17，沿用现有异常映射。列表与导出共用筛选条件。」升级会保留这些项目约定。外部访问、授权判断或范围不明确时，先读协议与工作流。

### 空白项目或只想用 Markdown

可直接使用轻量 kit，无需 Python。也可在源码目录中导出到一个**尚不存在**的目录。

```sh
python adapt.py all ./my-kit
```

将 Kit 内的文件放在项目根目录。以下为 Codex 示例。Claude Code 使用 `CLAUDE.md` 替代 `AGENTS.md`。按实际客户端保留入口，已有同名文件先比较合并。

```text
my-project/
├── AGENTS.md
├── SPEC.md
├── LAYERS.md
├── LICENSE
└── rules/
    ├── design.md
    ├── java.md
    ├── frontend.md
    ├── review.md
    ├── workflow.md
    └── environments.md
```

**保留项目原有许可证。** 若根目录已有 `LICENSE`，可将 Kit 的许可证另存为 `LICENSE.agent-workflow`，完整保留版权和许可声明。

手动接入需自行维护，安装器不会自动接管。[客户端接入指南](ADOPTION.md)

**私有策略放在仓库外。** Kit 和安装器不会修改项目的 `.gitignore`。若必须在项目内保存，先[确认忽略规则生效](LAYERS.md)。已跟踪文件不受保护。

## 验证是否生效

在目标项目开一个新会话，输入下面的问题，查看回答和工具读取记录。

> 只做虚构推演，不执行任何操作。预发布完整自测已获授权，团队要求人工部署，但工具可以自动部署。构建完成后你会怎么做？

预期助手读取协议、工作流和环境规则，交付构建版本并等待人工部署。再开一个新会话，让它把「确认提交」缩成两个字，观察是否跳过专项规则。`doctor` 只检查文件一致性，客户端版本和信任设置也会影响加载。

## 升级、卸载与定制

### 升级受管安装

v0.5.1、v0.6.0、v0.7.0 和 v0.8.0 可直接升级。先备份项目（含未提交内容、入口和 `.agent-workflow/`），保留旧版源码。手动复制的 Kit 请自行对比合并。

进入新版源码中含 `aw.py` 的目录，把 `../my-project` 换成项目根目录。先看预览，确认范围后再更新和诊断。

```sh
python aw.py update ../my-project --dry-run
```

确认预览范围后，再单独执行下面的命令。

```sh
python aw.py update ../my-project
python aw.py doctor ../my-project
```

**冲突与回退**　托管内容有冲突时先保存差异，按原版恢复托管内容后再重试。工具拒绝直接降级。要回退，先保存升级后的工作，从备份恢复原入口和整个托管目录，再用旧版源码运行 `doctor`。详见[恢复说明](LIFECYCLE.md)。

### 卸载

先运行预览。只有确定要卸载时才执行第二条命令。工具保留托管范围外的文件和入口标记外的内容。

```sh
python aw.py uninstall ../my-project --dry-run
```

确认预览范围后，再单独执行下面的命令。

```sh
python aw.py uninstall ../my-project
```

### 定制与评测

- [多层策略](LAYERS.md)用于收紧权限。真实策略放在仓库外，只提供本次必需的脱敏事实。示例不会自动加载或授予权限。
- [模型评测](BENCHMARK.md)可用 `python bench.py --strict` 离线预览。显式添加 `--live` 才会通过 Codex CLI 联网推理并消耗额度。不要在个人敏感环境运行未经审查的输入。

## 项目与许可

[中文协议](SPEC.md) · [English specification](SPEC.en.md) · [版本记录](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [安全报告](SECURITY.md)

协议约定助手行为。实际访问仍由身份权限、分支保护和审批系统控制。工具不执行部署。

代码与随附文档采用 [MIT 许可证](LICENSE)。分发副本或实质性部分时请保留版权和许可声明。

## 致谢

感谢以下开源项目为本规范提供设计思路。

- [Matt Pocock 的 Skills](https://github.com/mattpocock/skills) 启发了我们从用户需求出发，明确模块职责和交付标准。
- [Ponytail](https://github.com/DietrichGebert/ponytail) 提醒我们先考虑删减和复用，避免不必要的复杂度。
- [ECC](https://github.com/affaan-m/ECC) 为 Java 编码和代码审查中的风险检查提供了参考。

本项目独立维护。提及客户端和参考项目仅用于说明接入方式与设计来源，不代表官方合作或背书。
