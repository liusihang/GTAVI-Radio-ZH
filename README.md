# GTAVI-Radio-ZH

《GTA VI》游戏内电台和播客的简体、繁体中文双语字幕库，配合 [Veyra-RadioSub](https://github.com/liusihang/Veyra-RadioSub) 或独立版 GameSub 使用。

在游戏里开车听电台时，软件会在本地实时匹配声音并弹出字幕，不改游戏文件，也不动主机。这里只提供音频指纹和字幕数据，不含原始游戏音频和播放器本身。

## 下载

数据库体积比较大，打包放在 [Releases](https://github.com/liusihang/GTAVI-Radio-ZH/releases) 里；仓库本身只放说明和 [`version.json`](version.json)。

- 当前版本：[2026-12-03-r3](https://github.com/liusihang/GTAVI-Radio-ZH/releases/tag/2026-12-03-r3)（[获取最新版](https://github.com/liusihang/GTAVI-Radio-ZH/releases/latest)）
- 还没装播放器的话，先去 [Veyra-RadioSub](https://github.com/liusihang/Veyra-RadioSub) 下载 Windows 便携版

| 版本 | 数据库文件名 | 下载 | 用途 |
|---|---|---|---|
| 简体中文 `CHS` | `Radio_library_CHS.sqlite` | [数据库 ZIP](https://github.com/liusihang/GTAVI-Radio-ZH/releases/download/2026-12-03-r3/GTAVI-Radio-ZH-2026-12-03-r3.zip) | 安装到 Veyra / GameSub |
| 繁體中文 `CHT` | `Radio_library_CHT.sqlite` | [資料庫 ZIP](https://github.com/liusihang/GTAVI-Radio-ZH/releases/download/2026-12-03-r3/GTAVI-Radio-ZH-2026-12-03-r3-zh-Hant.zip) | 安裝到 Veyra / GameSub |
| 简体中文 SRT | — | [字幕文件 ZIP](https://github.com/liusihang/GTAVI-Radio-ZH/releases/download/2026-12-03-r3/GTAVI-Radio-ZH-2026-12-03-r3-zh-Hans-SRT.zip) | 逐轨 SRT、35 集整集字幕及索引；转换脚本的简体输入 |
| 繁體中文 SRT | — | [字幕檔案 ZIP](https://github.com/liusihang/GTAVI-Radio-ZH/releases/download/2026-12-03-r3/GTAVI-Radio-ZH-2026-12-03-r3-zh-Hant-SRT.zip) | 逐轨 SRT、35 集整集字幕、索引及专名核对明细 |

## 收录内容

目前一共覆盖 **5,056 条音轨、33,397 条双语字幕**，涵盖：

- 5 档游戏内播客全 20 集（*Drunk Kings*、*Final Act*、*Fuck, Marry, Murder*、*The Safe Trap*、*Vice City True Stories*）
- 各大电台 DJ 串词、脱口秀节目、台标过场、新闻播报和电台广告

每条字幕都保留原话，并附带所选版本的中文译文。使用时可以按习惯切「中文优先」「双语」或只看原文。

繁体版以同一 r3 简体成品为基线，用 OpenCC `s2tw` 转换正文，再按游戏官方繁体本地化核对专名。比如 Vice City 使用「罪惡市」，The Safe Trap 使用「末日地堡」。[专名核对报告](docs/zh-Hant-review.md)列明依据、实际调整数量和尚无官方对照的项目。

## 安装与更新

1. 按需要下载上表中的简体或繁体**数据库 ZIP**，然后解压。
2. **先完全退出 Veyra**，备份软件目录下原有的 `GameSub/library.sqlite`。从压缩包的 `GameSub` 文件夹取出所选数据库：简体为 `Radio_library_CHS.sqlite`，繁体为 `Radio_library_CHT.sqlite`。
3. 将所选文件复制到软件的 `GameSub` 目录，并将副本命名为 `library.sqlite`。
4. 重新打开软件，把字幕模式改成「中文优先」或「双语」就行。

现有 Veyra 固定读取 `GameSub/library.sqlite`，所以安装时需要给副本改名。发布包中的 CHS、CHT 文件名用于区分两种语言。独立 GameSub 可通过 `--db` 直接指定 `Radio_library_CHS.sqlite` 或 `Radio_library_CHT.sqlite`，也可将副本命名为 `GameSub.cmd` 同级的 `library.sqlite`。

- 玩的过程中如果发现错译、漏翻或者字幕慢半拍，欢迎直接提 Issue。
