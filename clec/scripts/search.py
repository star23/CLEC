"""Offline search of CLEC transcripts. Never makes network requests."""
import argparse
import json
from pathlib import Path
import re
import sqlite3

if __package__:
    from .archive import DB
else:
    from archive import DB


def options(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('keyword',nargs='?',default='')
    p.add_argument('--episode',help='Exact slug, e.g. ep-00211 or short-00509c')
    p.add_argument('--series',help='ep, talk, short, special, class, origin, chat')
    p.add_argument('--since',default='')
    p.add_argument('--until',default='')
    p.add_argument('--limit',type=int,default=8)
    p.add_argument('--context',type=int,default=110)
    p.add_argument('--oldest',action='store_true')
    p.add_argument('--all-hits',action='store_true',help="more than one excerpt per episode")
    p.add_argument('--title',action='store_true',help="match titles instead of transcripts")
    p.add_argument('--stats',action='store_true')
    p.add_argument('--missing',action='store_true')
    p.add_argument('--notes',action='store_true',help="search curated notes instead of transcripts")
    p.add_argument('--db',type=Path,default=DB)
    a=p.parse_args(argv)
    if not (a.stats or a.missing or a.episode or a.keyword.strip()):
        p.error("请提供关键词或期号")
    if a.limit < 1 or a.context < 0:
        p.error("limit 必须为正数，context 不能为负数")
    for d in (a.since,a.until):
        if d and not re.fullmatch(r'\d{4}(-(?:0[1-9]|1[0-2])(-(?:0[1-9]|[12]\d|3[01]))?)?',d):
            p.error("日期格式 YYYY、YYYY-MM 或 YYYY-MM-DD")
    if a.notes and (not a.keyword.strip() or a.episode or a.since or a.until or a.series):
        p.error("笔记检索只接受关键词，不支持期号、日期或系列")
    return a


def results(db,a):
    tr=str.maketrans(json.loads(db.execute("SELECT value FROM meta WHERE key='translation'").fetchone()[0]))
    needle=a.keyword.translate(tr)
    src="title" if a.title else "transcript"
    col="heading" if a.title else "body"
    where=["1"]
    params=[]
    if a.episode:
        where.append('slug=?')
        params.append(a.episode)
    elif not a.missing:
        where.append("duplicate_of=''")
    for test,val in [('published>=?',a.since),('published<=?',a.until+'~' if a.until else ''),('series=?',a.series)]:
        if val:
            where.append(test)
            params.append(val)
    if a.until:
        where.append("published!=''")
    if a.missing:
        where.append("status!='ok'")
    if needle and a.title:
        db.create_function("normalize_title", 1, lambda value: value.translate(tr))
        where.append("instr(normalize_title(title),?)>0")
        params.append(needle)
    elif needle:
        if len(needle)>=3:
            where.append("id IN (SELECT rowid FROM ft WHERE "+col+" MATCH ?)")
            params.append('"'+needle.replace('"','""')+'"')
        else:
            where.append("id IN (SELECT rowid FROM ft WHERE instr("+col+",?)>0)")
            params.append(needle)
    order="ASC" if a.oldest else "DESC"
    sql=("SELECT slug,published,date_source,title,video,status,"+src+" FROM episodes WHERE "
         +" AND ".join(where)+" ORDER BY published='',published "+order+",slug LIMIT ?")
    for key,day,origin,title,vid,state,text in db.execute(sql,params+[a.limit]):
        label=(day or '日期未标')+('（标题日期）' if origin=='title' else '')
        header=f"{label}  {key}  {title}\nhttps://clectw.com/ep/{key}"
        if vid:
            header+='  https://youtu.be/'+vid
        if state!='ok':
            yield header+'  '+state
        elif not needle:
            yield header+'\n'+text
        else:
            for m in re.finditer(re.escape(needle),text.translate(tr)):
                start=max(0,m.start()-a.context)
                excerpt=text[start:m.end()+a.context].strip()
                yield header+f"\n{src} @{m.start()}  "+excerpt
                if not a.all_hits:
                    break


def main():
    a=options()
    if a.notes:
        hits=[(f.name,line) for f in sorted((Path(__file__).resolve().parents[1]/'references').glob('*.md'))
              for line in f.read_text(encoding='utf8').splitlines() if a.keyword.casefold() in line.casefold()]
        for name,line in hits[:a.limit]:
            print(name,line)
        return
    if not a.db.is_file():
        raise SystemExit("本机尚未建库，请看 references/courses.md。可用 --notes 查精选笔记。")
    db=sqlite3.connect(a.db.resolve().as_uri()+'?mode=ro',uri=True)
    if a.stats:
        print(db.execute("SELECT value FROM meta WHERE key='built'").fetchone()[0])
        print('系列 / 目录条目 / 有稿 / 正文字数 / 目录或标题最早日期 / 最晚日期')
        for row in db.execute("SELECT series,count(*),sum(status='ok'),sum(chars),min(nullif(published,'')),max(published) FROM episodes GROUP BY series"):
            print(*row)
        print('总计 / 有稿 / 有稿视频ID数 / 不同文本数 / 日期未标')
        print(*db.execute("SELECT count(*),sum(status='ok'),count(distinct case when status='ok' then nullif(video,'') end),count(distinct nullif(digest,'')),sum(published='') FROM episodes").fetchone())
        return
    print('自动转录，含学员发言。@ 表示字符偏移，非时间码。')
    count=0
    for item in results(db,a):
        print(item,end='\n\n')
        count+=1
        if count>=a.limit:
            break
    if not count:
        print("当前范围无匹配，请核对日期、异体字或用 --stats 查看覆盖。")


if __name__=='__main__':
    main()
