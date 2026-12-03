# GTAVI-Radio-ZH

《GTA VI》游戏内电台和播客的简体中文双语字幕库，配合 [Veyra-RadioSub](https://github.com/liusihang/Veyra-RadioSub) 或独立版 GameSub 使用。

在游戏里开车听电台时，软件会在本地实时匹配声音并弹出字幕，不改游戏文件，也不动主机。这里只提供音频指纹和字幕数据，不含原始游戏音频和播放器本身。

## 下载

数据库体积比较大，打包放在 [Releases](https://github.com/liusihang/GTAVI-Radio-ZH/releases) 里；仓库本身只放说明和 [`version.json`](version.json)。

- 当前版本：[2026-12-03-r3](https://github.com/liusihang/GTAVI-Radio-ZH/releases/tag/2026-12-03-r3)（[获取最新版](https://github.com/liusihang/GTAVI-Radio-ZH/releases/latest)）
- 还没装播放器的话，先去 [Veyra-RadioSub](https://github.com/liusihang/Veyra-RadioSub) 下载 Windows 便携版

## 收录内容

目前一共覆盖 **5,056 条音轨、33,397 条双语字幕**，涵盖：

- 5 档游戏内播客全 20 集（*Drunk Kings*、*Final Act*、*Fuck, Marry, Murder*、*The Safe Trap*、*Vice City True Stories*）
- 各大电台 DJ 串词、脱口秀节目、台标过场、新闻播报和电台广告

每条字幕都保留原话并附带简体中文译文，用的时候可以按习惯切「中文优先」「双语」或只看原文。

## 安装与更新

1. 到 [Releases](https://github.com/liusihang/GTAVI-Radio-ZH/releases/latest) 下载最新的压缩包（当前为 `GTAVI-Radio-ZH-2026-12-03-r3.zip`）并解压。
2. **先完全退出 Veyra**（防止数据库被占用），顺手备份一下原来的 `library.sqlite`，然后把压缩包里的 `GameSub/library.sqlite` 覆盖过去：
   - Veyra：替换软件目录下的 `GameSub/library.sqlite`
   - 独立版 GameSub：替换 `GameSub.cmd` 同级目录里的 `library.sqlite`
3. 重新打开软件，把字幕模式改成「中文优先」或「双语」就行。

## 校验文件（可选）

如果担心下载损坏，可以在 PowerShell 里算一下 SHA-256，对照对应 Release 里的 `SHA256SUMS.txt`：

```powershell
Get-FileHash GTAVI-Radio-ZH-2026-12-03-r3.zip -Algorithm SHA256
```

解压出来的 `library.sqlite` 哈希值也写在 [`version.json`](version.json) 里。

## 说明

- 每次更新都会单发一个 Release，旧版本不会删，想回退随时可以去 [Releases](https://github.com/liusihang/GTAVI-Radio-ZH/releases) 找。
- 玩的过程中如果发现错译、漏翻或者字幕慢半拍，欢迎直接提 Issue。
