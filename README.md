# CLEC
The Wisdom and Strategy of CLEC &amp; James

## CLEC 投资研究 Skill

用公开课程查证 James 在什么时间、对谁说过什么，再与布莱兹编写的《CLEC 宝典》交叉核对。非官方项目，内容供研究和教育使用。

[Skill 入口](clec/SKILL.md) · [课程索引](clec/references/courses.md) · [全书导航](clec/references/book.md) · [BTC 观点时间线](clec/references/btc.md) · [配置](clec/references/portfolio.md) · [退休](clec/references/cash.md) · [借贷](clec/references/debt.md)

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

### 数据与测试

索引覆盖简体网络版 V1.14.2 的 54 个页面和 10 期精选公开课程。站点可能修订。仓库不含书籍或视频全文。脚本使用 Python 3.9+ 标准库，在线单期检索另需 curl。支持用户自己的 EPUB，关键词和文件内容在本机匹配。自动转录可能有误，引用时请核对原视频。

```sh
python3 clec/scripts/search.py BTC --since 2025-01
python3 clec/scripts/search.py 最多最多買 --episode ep-00211
python3 clec/scripts/stress.py --assets 1000 --spend 20 --income 8 --mix 433 --reserved 20 --drop 40 75
python3 -m unittest discover -s tests
```

测算里 40 和 75 分别表示单倍仓与两倍仓假设下跌 40% 和 75%。防御仓假设不跌。结果不代表回测、收益承诺或个人投资建议。
