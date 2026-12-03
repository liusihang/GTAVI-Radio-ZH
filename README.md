# GTAVI-Radio-ZH

GTA VI GameSub / Veyra 的简体中文双语电台字幕数据库。识别库含音频指纹和字幕，不含原始游戏音频或播放器。

- [最新版本与下载](https://github.com/liusihang/GTAVI-Radio-ZH/releases/latest)
- 当前版：[2026-12-03-r3](https://github.com/liusihang/GTAVI-Radio-ZH/releases/tag/2026-12-03-r3)，覆盖 **5,056 条音轨、33,397 条双语字幕**。
- [`version.json`](version.json) 记录版本、覆盖数量和 SHA-256。SQLite 放在 Releases 的 ZIP 附件中，Git 历史只存放版本记录和说明。

## 安装

1. 从 Release 下载 `GTAVI-Radio-ZH-2026-12-03-r3.zip` 并解压。
2. 完全退出 Veyra，将现有 `GameSub/library.sqlite` 备份，再用压缩包中同名文件替换。独立 GameSub 则替换 `GameSub.cmd` 同级的 `library.sqlite`。
3. 重启播放器，将字幕模式设为「中文优先」或「双语」。

可在 PowerShell 中用 `Get-FileHash GTAVI-Radio-ZH-2026-12-03-r3.zip -Algorithm SHA256` 校验下载，再与对应 Release 的 `SHA256SUMS.txt` 比对。解压后的 SQLite 校验值见 `version.json`。

后续更新每次使用独立版本，不覆盖既有下载。旧版可在 Releases 中找回。
