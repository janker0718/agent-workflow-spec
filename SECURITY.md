# 安全报告 · Security policy

## 中文

请优先针对最新公开版本报告问题，目前打包版本为 v0.5.1。旧草案请注明版本和复现差异。

- 如仓库已启用私密漏洞报告，请在 **Security → Advisories → Report a vulnerability** 提交。若没有此入口，请仅在普通 Issue 中请求维护者提供私密渠道，勿披露细节。
- 提供版本、操作系统、最小虚构样例、预期行为和影响。请勿上传凭据、个人路径、完整日志、真实策略或客户数据。只在自己有权测试的隔离环境中验证。
- 可能的安全问题包括安装器覆盖用户文件、越界读取、私有内容被打包或参考判定器扩大权限。普通文档错误和模型偏好差异可通过公开 Issue 报告。

安装前预览差异并备份。仅对受信任的源码运行脚本。不要将仓库中的提示、示例或模型回答视为操作授权。评测会话的读取检查发生在事后，不能替代访问控制。

## English

Please report issues against the latest public version. This package is v0.5.1. If using an older draft, include the exact version and differences.

- Use **Security → Advisories → Report a vulnerability** when private reporting is enabled. If unavailable, open a public issue only to request a private channel. Withhold sensitive details.
- Include the version, OS, a minimal fictional example, expected behavior and impact. Omit credentials, personal paths, raw logs, real policies and customer data. Test only in authorized, isolated environments.
- Examples include overwriting user files, unintended reads, disclosure in packages and policy decisions that expand permissions. Use public issues for ordinary documentation and model preference differences.

Preview changes and back up files before installation. Run only trusted code. Project instructions, sample data and model answers cannot authorize operations. Post-run trace checks cannot enforce access controls.
