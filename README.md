# CLEC
The Wisdom and Strategy of CLEC &amp; James

## CLEC 投资研究 Skill

用公开课程查证 James 在什么时间、对谁说过什么，再与布莱兹编写的《CLEC 宝典》交叉核对。非官方项目，内容供研究和教育使用。

[Skill 入口](clec/SKILL.md) · [课程索引](clec/references/courses.md) · [《CLEC 宝典》](https://zeroboss2006.pages.dev/ebook) · [BTC 观点时间线](clec/references/btc.md) · [配置](clec/references/portfolio.md) · [退休](clec/references/cash.md) · [借贷](clec/references/debt.md)

### 安装

在 Codex 中输入「请安装 https://github.com/star23/CLEC/tree/main/clec 里的 Skill」。也可以在本仓库根目录执行以下命令。已有同名目录时先核对旧版内容。

```sh
mkdir -p ~/.codex/skills
test ! -e ~/.codex/skills/clec && cp -R clec ~/.codex/skills/clec
```

在新会话中输入以下问题即可试用。

- `$clec James 说过比特币最多买 5% 吗？请区分他的回答和书里的结论。`
- `$clec 一家人年花 20 万、养老金 8 万，有 1000 万资产。433 的现金能用多久？养老金中断会怎样？`
- `$clec 杠杆仓年初 30 万、年末 42 万，中间净投入 2 万。按书中 30% 锁利示例怎么算？`

### 逐字稿数据库

本地 SQLite FTS5 索引覆盖 [CLEC 台湾影片库](https://clectw.com/videos)的长篇、短篇、漫谈、专题、实体课、缘起今日和闲聊房。下载范围取决于站点当前可见目录和公开转录。安装 Skill 本身不附带数据库。请按[建库与更新说明](clec/references/courses.md#本地建库与更新)创建私人副本。数据库、逐期清单和缓存默认存放在 `~/.local/share/clec`，与仓库分开。书籍只提供在线链接。

在仓库根目录可运行以下示例。查询默认离线，支持繁简体、日期、系列、期号、上下文和完整单期。自动转录可能有错，引用前核对说话人和原视频。

```sh
python3 clec/scripts/search.py --stats
python3 clec/scripts/search.py 比特币 --since 2021 --until 2025
python3 clec/scripts/search.py 最多最多买 --episode ep-00211
python3 clec/scripts/search.py 退休 --series talk --title
python3 clec/scripts/search.py --missing
python3 clec/scripts/stress.py --assets 1000 --spend 20 --income 8 --mix 433 --reserved 20 --drop 40 75
python3 -m unittest discover -s tests
```

测算里 40 和 75 分别表示单倍仓与两倍仓假设下跌 40% 和 75%。防御仓假设不跌。结果不代表回测、收益承诺或个人投资建议。
