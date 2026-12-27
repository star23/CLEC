"""Build an offline SQLite archive from the private, resumable CLEC cache."""
from collections import Counter
import csv
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

HOME = Path(os.environ.get("CLEC_HOME", Path.home()/".local/share/clec"))
DB = HOME/"clec.sqlite3"


def mapping():
    # One input code point per output code point preserves offsets in the source.
    import opencc
    source = Path(opencc.__file__).parent/"dictionary"/"TSCharacters.txt"
    pairs = {}
    for line in source.read_text(encoding="utf8").splitlines():
        if line and not line.startswith("#"):
            key, values = line.split("\t")
            value = values.split()[0]
            if len(key) == len(value) == 1:
                pairs[key] = value
    pairs.update({chr(i):chr(i+32) for i in range(65, 91)})
    return pairs


def parse_date(row):
    if row['date']:
        return date.fromisoformat(row['date']).isoformat(), "catalog"
    found = re.search(r'(20[12]\d)(?:\s*[年./-]\s*|\s+)(\d{1,2})\s*[月./-]\s*(\d{1,2})(?!\d)',row['title'])
    if found:
        try:
            return date(*map(int, found.groups())).isoformat(), "title"
        except ValueError:
            pass
    found = re.search(r'(?<!\d)(\d{1,2})/(\d{1,2})/(20[12]\d)(?!\d)', row['title'])
    if found:
        month, day, year = map(int, found.groups())
        try:
            return date(year,month,day).isoformat(), "title"
        except ValueError:
            pass
    return "", "unknown"


def seconds(row):
    for label in row.get('labels', []):
        if re.fullmatch(r"\d{1,3}:\d{2}(?::\d{2})?", label):
            return sum(int(v)*60**i for i,v in enumerate(label.split(':')[::-1]))
    return 0


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def build(home, pairs):
    rows = load(home/'catalog.json')
    table = str.maketrans(pairs)
    tmp=home/'building.sqlite3'
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript("""
        CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT);
        CREATE TABLE episodes(id INTEGER PRIMARY KEY,slug TEXT UNIQUE,series TEXT,
          published TEXT,date_source TEXT,title TEXT,video TEXT,transcript TEXT,
          status TEXT,digest TEXT,chars INTEGER,duplicate_of TEXT);
        CREATE INDEX by_date ON episodes(published);
        CREATE INDEX by_video ON episodes(video);
        CREATE VIRTUAL TABLE ft USING fts5(body,heading,tokenize='trigram case_sensitive 1');
    """)
    db.executemany("INSERT INTO meta VALUES (?,?)",[
        ('built',datetime.now(timezone.utc).isoformat(timespec='seconds')),
        ('translation',json.dumps(pairs,ensure_ascii=False))])
    records=[]
    for key, row in rows.items():
        if not re.fullmatch(r'[\w-]+',key) or key!=row['slug']:
            raise ValueError(key)
        path=home/'raw'/(key+'.json')
        data=load(path) if path.is_file() else {}
        if data and row['video'] and data['video'] and row['video'] != data['video']:
            print("目录封面与播放器 ID 不同，需核查",key)
        if data and data['slug'] != key:
            raise ValueError('wrong episode '+key)
        text=data.get('text','').strip()
        video=data.get('video') or row['video'] or ''
        state='ok' if text else ('no_text' if data else 'pending')
        pub,origin=parse_date(row)
        records.append((key,key.split('-')[0],pub,origin,row['title'],video,text,state,
                        hashlib.sha256(text.encode()).hexdigest() if text else '',len(text)))
    seen={}
    counts=Counter()
    for record in sorted(records,key=lambda r:(-r[-1],r[0])):
        key,series,pub,origin,title,video,text,state,digest,size=record
        duplicate=seen.get(video,'') if video else ''
        if video and text:
            seen.setdefault(video,key)
        cur=db.execute("INSERT INTO episodes VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?)",(*record,duplicate))
        if text:
            db.execute("INSERT INTO ft(rowid,body,heading) VALUES(?,?,?)",
                       (cur.lastrowid,text.translate(table),title.translate(table)))
        counts[state]+=1
    db.execute("INSERT INTO ft(ft) VALUES('integrity-check')")
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert db.execute('SELECT count(*) FROM ft').fetchone()[0]==counts['ok']
    db.commit()
    with (home/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['slug','series','date','date_source','status','chars','duplicate_of','course','video','title','seconds','review'])
        for key,series,pub,origin,state,size,dup,vid,title in db.execute(
                'SELECT slug,series,published,date_source,status,chars,duplicate_of,video,title FROM episodes ORDER BY published,slug'):
            duration=seconds(rows[key])
            flags=[]
            if state=='ok' and duration and size < 1.5*duration:
                flags.append('low_text_density')
            if not vid:
                flags.append('missing_id')
            if not pub:
                flags.append('unknown_date')
            writer.writerow([key,series,pub,origin,state,size,dup,'https://clectw.com/ep/'+key,
                             'https://youtu.be/'+vid if vid else '',"'"+title if title.startswith(('=','@','+','-')) else title,duration or '',','.join(flags)])
    db.close()
    tmp.replace(home/'clec.sqlite3')
    print(len(rows),dict(counts),home/'clec.sqlite3')


if __name__=="__main__":
    os.umask(0o077)
    build(HOME,mapping())
