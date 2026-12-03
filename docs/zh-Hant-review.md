# 繁体版专有名词核对 · 2026-12-03 r3

繁体版直接继承已发布的 r3 简体字幕。正文使用官方 OpenCC 1.4.2 的 `s2tw` 转换；专有名词另按本地游戏 `data.rpf` 中对齐的英语、简中、繁中文本核对。这里的“官方”指专名来源，整套字幕仍是本项目的翻译及用户精校成品。

转换完成后复核了 300 条全名、简称及空格写法规则，逐项回查 400 个官方来源引用。相较仅做字形转换，实际在 **4,296 条字幕、4,636 处**应用了官方专名写法，涉及 241 组实际使用的写法对应。

| 原名 | 简体基线 | 繁体采用 |
|---|---|---|
| Vice City | 罪恶城 | 罪惡市 |
| Leonida | 雷奥奈达 | 雷歐奈達 |
| Drunk Kings | 国王饮酒游戏 | 不答就乾杯 |
| Final Act | 终结之篇 | 終幕 |
| Fuck, Marry, Murder | 操、婚、杀 | 殺手怎麼選 |
| The Safe Trap | 安全陷阱 | 末日地堡 |
| AfroBank FM | 非洲乐行FM | 非洲樂幫 FM |
| Cocoteo FM | 高傲FM | 可可提奧 FM |
| Honey FM | 大宝贝FM | 甜心 FM |
| The Chamber 106.6 | 步室106.6 | 秘室 106.6 |
| Richard Bastion | 理查德·巴斯汀 | 理查．巴斯蒂安 |
| Bae-Luxe | 贝拉克斯 | 貝樂克絲 |
| Roxy | 柔茜 | 羅克西 |
| Real Dimez / Dimez | 美金多姿 | 正港迪梅茲 / 迪梅茲 |

简称按人物和电台语境处理。例如 Camila Fuentes 使用「卡蜜拉．芬特斯」，相关简称随之统一；歌手 Camila Cabello 沿用现有译名的繁体字形。Mike 的「麦克」没有套用 Michael 的「麥可」。节目名称出现在日常语义中也保留原义，例如主持人说 “Hit the bricks” 赶走恶作剧来电者时，继续译作「給我滾蛋」。Cocoteo 的“够高傲”游戏双关同样保留。

Pello’s Pet Shop、Shello Crab Restaurant、Al’s Zones Only，以及 Krapea 对应「宜室」，在当前可用官方表中没有查到能确证的繁中商号对照。本版保留用户补听确认的拼写及既有译名，只做必要的字形转换；这些项目未标为官方繁中定名。

完整规则及来源见 [专名对照 JSON](../data/zh-Hant-terms.json)，实际应用汇总见 [专名核对 TSV](../reports/zh-Hant-name-check.tsv)。繁体 SRT 下载包附带逐音轨、逐时间点的 `專有名詞調整明細.jsonl`，可追查每处调整。

本版检查覆盖 5,056 条音轨、33,397 条双语字幕及 5,091 份 SRT（含 35 份整集回听字幕）。逐项确认：

- 所有音轨行、元数据和时长一致。
- 所有字幕编号、顺序、原语、说话人和起止时间一致。
- 全部 9,098,220 条音频指纹逐行相同，SQLite 完整性检查通过。
- 5,091 份 SRT 与数据库正文一致，字幕编号和时间码保持原样。

Final Act 第 1 集的成片对轴，以及 Drunk Kings #404、#405、The Safe Trap #022 的六处接话切点随 r3 基线完整保留。

转换后的数据库另通过 3 项原音实时识别回放：Final Act 第 1 集 00:50.500、The Safe Trap #022 的 07:45.500，以及 Drunk Kings #403 的艺人名字幕。三项均成功识别正确音轨，字幕内容和时间与繁体 SRT 一致。详见[回放结果](../reports/zh-Hant-playback.json)与[全库验证结果](../reports/zh-Hant-build.json)。

发布文件分别命名为 `GameSub/Radio_library_CHS.sqlite`、`GameSub/Radio_library_CHT.sqlite`。更名后两版数据库的 SHA-256 与此前相同，所有 SRT 字幕文件也逐文件保持一致。现有 Veyra 安装时仍将所选数据库的副本命名为 `library.sqlite`。

## 复现转换

繁体专名对照保存在 [`data/zh-Hant-terms.json`](../data/zh-Hant-terms.json)，每项带官方文本表及标签哈希出处。转换脚本为 [`tools/build_zh_hant.py`](../tools/build_zh_hant.py)，依赖官方 Python 包 `opencc==1.4.2`：

```sh
uv run --with opencc==1.4.2 python tools/build_zh_hant.py \
  --source-zip GTAVI-Radio-ZH-2026-12-03-r3.zip \
  --srt-zip GTAVI-Radio-ZH-2026-12-03-r3-zh-Hans-SRT.zip \
  --output build-zh-Hant
```

脚本核对输入 r3 包的 SHA-256，逐条验证原文、字幕时间、音轨元数据及全部指纹，并生成新的数据库和 SRT 包。
