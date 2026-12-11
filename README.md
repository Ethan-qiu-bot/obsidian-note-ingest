# Obsidian 笔记入库

用 Codex 把 Word、HTML 或 Markdown 笔记整理进指定的 Obsidian 知识库。转换时提取图片，按目标仓库的约定归档，验证最终的图片和索引链接。

## 安装到 Codex

将下面这句发给 Codex。

> 用 `$skill-installer` 安装 `Ethan-qiu-bot/obsidian-note-ingest` 仓库中的 `skills/obsidian-note-ingest`。

想固定使用首发版本，可以把 [v1.0.0 技能目录](https://github.com/Ethan-qiu-bot/obsidian-note-ingest/tree/v1.0.0/skills/obsidian-note-ingest) 发给安装技能。有需要也可以将整个 [技能目录](skills/obsidian-note-ingest/) 手动放进 `$CODEX_HOME/skills/`。如果没有设置 `CODEX_HOME`，使用 `~/.codex/skills/`。安装后重新启动 Codex。

转换 DOCX 或 HTML 需要 [Pandoc](https://pandoc.org/installing.html)。已有 Markdown 可以直接整理。运行 `pandoc --version` 可检查是否安装成功。

## 使用

把「路径」换成原文件路径，指定目标知识库、库内目录和笔记名称。

> 把这“路径”文件转换成 Markdown，导入「我的知识库」的 `IELTS/课程笔记/`，命名为 `IELTS-词汇-第二课`。

也可显式调用 `$obsidian-note-ingest`。

- DOCX 会提取内嵌图片；HTML 会处理内嵌图片和相邻目录中的本地图片。
- 已有知识库规范时，按规则处理附件位置、原始导出、索引和日志。
- 同名文件内容不同或仓库有歧义时，按技能流程处理。缺失的图片会在交付时列出。

## 更新和反馈

[变更记录](CHANGELOG.md)列出各版本的更新。安装后的技能是本地副本。已有同名技能时，`$skill-installer` 会保留现有目录并报错。可以先把新版下载到临时目录，对照并保留自己的改动，再同步到原技能目录，最后重启 Codex。

反馈转换问题时，请注明输入格式、Pandoc 版本，以及图片是内嵌还是单独存放。有条件时附上可公开的最小样例。

## 常见问题

- **图片没有显示**。请提供原始 DOCX，或把 HTML 和旁边的图片文件夹一起交给 Agent。导入后让 Agent 核对图片文件与链接是否一一对应。
- **Obsidian 看不到笔记**。核对应用当前打开的仓库根目录。同名仓库要以完整路径为准。
- **找不到 Pandoc**。安装后在终端运行 `pandoc --version`。已有 Markdown 的导入可以继续进行。

## 发布前验证

在仓库根目录运行 `python3 scripts/check-conversion.py`。脚本用临时样例验证正文标题和图片链接，覆盖 Word 内嵌图、HTML 内嵌图，以及路径含中文和空格的 HTML 本地图片。

## 许可证

[MIT](LICENSE)
