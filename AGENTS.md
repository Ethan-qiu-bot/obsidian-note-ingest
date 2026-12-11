# 仓库维护规范

- `skills/obsidian-note-ingest/SKILL.md` 是公开分发的技能入口。技能目录按小写英文和连字符命名。仅在直接支持技能运行时添加脚本或参考资料。
- `README.md` 说明技能用途、安装和调用方式。仓库内的示例使用通用文件名与目录；在临时目录验证转换，真实笔记、附件和个人仓库路径不提交。
- `skills/obsidian-note-ingest/agents/openai.yaml` 保存 Codex 显示名称、简介和默认提示。发布版本的变更摘要记录在 `CHANGELOG.md`。
- 更新转换流程后，校验技能格式，并验证受影响格式的本地图片链接。移除确实废弃的示例或文件时遵循用户的删除授权规则。
- `scripts/check-conversion.py` 用临时生成的样例校验技能中的 Pandoc 命令。发版前运行脚本，样例和转换产物均在系统临时目录处理。
