# 本地逐字稿检索与精选课程

精选公开课，逐字稿由课程站自动转录，可能误分说话人、数字和代码。下表为定位摘要，未逐句核听原声。长篇与漫谈独立编号。

|日期|课程与转录|原视频|简体主题和繁体检索词|
|---|---|---|---|
|2021-01-09|[ep-00184](https://clectw.com/ep/ep-00184)|[视频](https://youtu.be/DbaT6J4nfvQ)|货币、比特币、跨境结算　記帳本|
|2021-05-29|[ep-00211](https://clectw.com/ep/ep-00211)|[视频](https://youtu.be/I_jVgcpHyGk)|BTC 比特币 5% 上限与持有工具　最多最多買、GBTC|
|2025-06-07|[ep-00517](https://clectw.com/ep/ep-00517)|[视频](https://youtu.be/dz9lDSVqODM)|BTC 比特币与稳定币　我沒有說建議|
|2025-06-21|[ep-00519](https://clectw.com/ep/ep-00519)|[视频](https://youtu.be/ePTdqRi-yPo)|退休现金、短债与 50 倍年支出　年開銷 50 倍|
|2025-06-28|[ep-00520](https://clectw.com/ep/ep-00520)|[视频](https://youtu.be/aRvS_doKbp0)|BTC 比特币已有重仓的学员　不到一半、冷錢包|
|2025-07-19|[ep-00523](https://clectw.com/ep/ep-00523)|[视频](https://youtu.be/yC73sutdGNQ)|BTC 比特币、黄金与波动承受力　紀念品|
|2026-08-07|[talk-00003](https://clectw.com/ep/talk-00003)|[视频](https://youtu.be/XVNRRj6fAU8)|在职者一年备用金、433、622、811　緊急備用金|
|2026-11-14|[ep-00584](https://clectw.com/ep/ep-00584)|[视频](https://youtu.be/nyb_Sd_KAZo)|15 年现金流、年度再平衡　現金流不會斷|
|2026-11-27|[talk-00048](https://clectw.com/ep/talk-00048)|[视频](https://youtu.be/s31TPZxr1m8)|借款还款、退休生活与现金流　現金跟現金流|
|2026-12-17|[talk-00058](https://clectw.com/ep/talk-00058)|[视频](https://youtu.be/Zi1QOsenwCM)|杠杆叠加与恐慌卖出　槓桿加滿|

## 离线检索

在 Skill 目录执行。默认查 SQLite 正文，返回每期首次命中，日期从新到旧，缺日期的排最后。同一视频 ID 默认展示最长稿，指定期号可查看其他版本。关键词按字面匹配，繁简逐字归一，英文忽略大小写，保留原始引文。单字转换存在歧义，英文缩写、空格、同音字和不同译名需另搜。

```sh
python3 scripts/search.py --stats
python3 scripts/search.py --missing --limit 100
python3 scripts/search.py 比特币 --since 2021 --until 2021-12 --oldest
python3 scripts/search.py 现金流 --series talk --limit 5
python3 scripts/search.py 再平衡 --title
python3 scripts/search.py 最多最多买 --episode ep-00211 --context 320 --all-hits
python3 scripts/search.py --episode ep-00211
python3 scripts/search.py BTC --notes
```

日期筛选接受年、年月、年月日，含首尾，不含日期未知记录。未给关键词而指定期号时输出整期，长篇宜先查局部。长篇 ep、短篇 short、漫谈 talk、专题 special、缘起今日 origin、实体课 class、闲聊 chat 各自编号。部分短篇带 a/b/c 等后缀。@ 为原文从零开始的字符偏移。课程站文字含提问者，可能有删节、转录错误和重复剪辑。

## 本地建库与更新

默认目录为 `~/.local/share/clec`，可用环境变量 `CLEC_HOME` 指向单独目录。仅检索需要 Python 3.9+ 及支持 FTS5 trigram 的 SQLite。只有抓取和建库需要安装依赖。在 Skill 根目录运行以下命令。

```sh
D="${CLEC_HOME:-$HOME/.local/share/clec}"
python3 -m venv "$D/venv"
"$D/venv/bin/python" -m pip install -r scripts/requirements.txt
"$D/venv/bin/python" scripts/collect.py
"$D/venv/bin/python" scripts/archive.py
python3 scripts/search.py --stats
```

更新时只需最后三条。采集从[影片库](https://clectw.com/videos)分页枚举，不按期号猜网址。默认刷新目录并跳过有正文的缓存。中断续传加 `--resume` 复用上次目录，整库重抓加 `--refresh`。不要并发启动多个更新。网站限流时等待后重试，核对目录总数。建库时从缓存重建临时库，完整性检查通过后替换旧库。自动转录只取“完整逐字稿”区域，排除网页 AI 摘要。逐字稿缺失时保留目录及状态，不用摘要补写。

`coverage.csv` 提供逐期链接、日期来源、收录状态、字数与重复视频 ID 标记。pending 表示未成功取页，no_text 表示未提取到正文，ok 只表示有正文。low_text_density 标记按目录时长平均每秒少于 1.5 字符的稿件，仅作抽检线索。停顿、语言、转录删节均会影响结果。收录范围以本站当时可见目录为准。换频道、撤回、未列出或尚未转录的视频可能不在内。不要把私人缓存、SQLite、清单或整期全文发布到仓库。
