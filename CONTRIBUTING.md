# 参与贡献

欢迎中文或英文反馈。先说明最小复现、当前结果和预期结果。涉及隐私或权限漏洞时使用[安全报告流程](SECURITY.md)，不要公开真实日志。

1. 文档修订可直接提 PR。修改协议时请用[提案模板](PROPOSAL.md)指出受影响的规则、反例、兼容性和回退方式。单个团队的偏好请留在私有策略中。
2. 在 [tests/cases.json](tests/cases.json) 补充可复现的正反样本。行为评测用例放在 [tests/behavior.json](tests/behavior.json)。使用虚构输入，至少覆盖允许的动作和相邻的越界动作。
3. 同步修改中英文说明、参考实现和[变更记录](CHANGELOG.md)。标明哪些客户端实际测试过。草案阶段，破坏性修改提升次版本，兼容修订提升补丁版本。
4. 在源码根目录运行下方离线检查。PR 不需要真实模型账号。请勿在未审查的 PR 上运行联网模型评测。

提交前确认有权贡献这些材料，并愿意按本项目的 [MIT 许可证](LICENSE) 分发。不得提交内部策略、客户数据、密钥或无权再分发的第三方内容。请遵守[行为准则](CODE_OF_CONDUCT.md)。

## Contributing

Issues and pull requests are welcome in English or Chinese. Describe a minimal reproduction, actual behavior and expected behavior. Use the [security policy](SECURITY.md) for sensitive issues.

1. Submit small documentation changes directly. For protocol changes, use the [proposal template](PROPOSAL.md) to identify affected rules, counterexamples, compatibility and rollback. Keep team-specific preferences private.
2. Add fictional positive and negative examples to [decision cases](tests/cases.json) or [behavior cases](tests/behavior.json). Pair an allowed action with a nearby out-of-scope action.
3. Update both languages, the reference implementation and the [changelog](CHANGELOG.md). Distinguish tested clients from untested ones. During the draft phase, bump the minor version for breaking changes and the patch version for compatible fixes.
4. Run the offline checks below from the project root. Contributions require no model account. Never run live evaluation on unreviewed PRs.

Submit only material you have the right to share under the project's [MIT License](LICENSE). Exclude private policies, customer data, secrets and third-party content without redistribution rights. Follow the [code of conduct](CODE_OF_CONDUCT.md).

## 离线检查 / Offline checks

```sh
python check.py
python -m unittest discover -s tests -v
python release.py --check
```

## 本地打包 / Local packaging

```sh
python release.py --out ./dist
```

输出目录必须不存在。源码包和轻量包按白名单生成，不会上传。新增公开文件时同步维护 `release.py` 的 `SOURCE`。发布前人工复核文件清单、授权和敏感内容，通用扫描只能识别部分模式。

Use a new output directory. This creates two local archives and uploads nothing. Add new public files to `SOURCE` in `release.py`. Manually check the final contents, redistribution rights and sensitive information before publishing. Pattern checks have limited coverage.
