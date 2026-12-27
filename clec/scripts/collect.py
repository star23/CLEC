"""Collect only public course text. Keep a resumable, local source cache."""
import argparse
import concurrent.futures as futures
import html
import json
import os
from pathlib import Path
import re
import threading
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://clectw.com"
HOME = Path(os.environ.get("CLEC_HOME", Path.home()/".local/share/clec"))
local = threading.local()
gate = threading.Lock()
next_request = 0.
interval = .70


def get(path):
    if not hasattr(local, "client"):
        local.client = requests.Session()
        retry = Retry(total=3, respect_retry_after_header=False, backoff_factor=1, status_forcelist=[500,502,503,504])
        local.client.mount("https://", HTTPAdapter(max_retries=retry))
    global next_request, interval
    for attempt in range(8):
        while True:
            with gate:
                pause=next_request-time.monotonic()
                if pause <= 0:
                    next_request = time.monotonic()+interval
                    break
            time.sleep(pause)
        r = local.client.get(BASE+path, timeout=(8,30))
        if r.status_code != 429:
            break
        delay=r.headers.get("Retry-After","")
        with gate:
            wait=max(10, int(delay) if delay.isdigit() else 60)
            next_request=max(next_request,time.monotonic()+wait)
            interval=min(2.0,interval*1.06)
            print("rate limit",path,wait,round(interval,2),flush=True)
    r.raise_for_status()
    return r.content.decode("utf8")


def catalog(page):
    rows = {}
    for key, card in re.findall(r'href="https://clectw.com/ep/([\w-]+)"([^>]*>.*?)</a>', page, re.S):
        spans = [html.unescape(x.strip()) for x in re.findall(r'<span[^>]*>([^<]+)</span>',card)]
        date = re.search(r'\d{4}/\d{2}/\d{2}',card)
        title = re.search(r'alt="([^"]*)"',card)
        cover = re.search(r'(?:/covers/|/vi/)([\w-]{11})[./]',card)
        rows[key] = dict(slug=key, title=html.unescape(title[1]) if title else '',
                         date=date[0].replace('/','-') if date else '',
                         video=cover[1] if cover else '', labels=spans)
    if not rows:
        raise ValueError("目录解析失败")
    return rows


def extract(page):
    player = re.search(r'data-ep="([^"]+)"',page)
    if not player:
        raise ValueError("未找到播放器")
    data = json.loads(html.unescape(player[1]))
    section = page.partition('完整逐字稿')[2]
    body = re.search(r'<p [^>]*whitespace-pre-line[^>]*>(.*?)</p>',section,re.S)
    text = html.unescape(re.sub('<[^>]*>', '', body[1])).strip() if body else ''
    return dict(video=data.get('videoId'), text=text, slug=data['slug'])


def save(path, obj):
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(obj,ensure_ascii=False), encoding='utf8')
    temp.replace(path)


def fetch(key):
    try:
        item = extract(get('/ep/'+key))
        if item["slug"] != key:
            raise ValueError(item['slug'])
        path=HOME/'raw'/(key+'.json')
        if not item['text'] and path.exists() and json.loads(path.read_text(encoding='utf8'))['text']:
            raise ValueError("空正文，保留已有缓存")
        save(path,item)
        return bool(item['text'])
    except Exception as e:
        print('ERROR',key,str(e)[:120],flush=True)
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--workers',type=int,choices=(1,2),default=2)
    p.add_argument('--refresh', action='store_true')
    p.add_argument('--resume', action='store_true',help="reuse existing catalog")
    args=p.parse_args()
    os.umask(0o077)
    raw=HOME/'raw'
    raw.mkdir(parents=True,exist_ok=True)
    file=HOME/'catalog.json'
    with futures.ThreadPoolExecutor(args.workers) as pool:
        if args.resume and file.exists():
            rows=json.loads(file.read_text(encoding='utf8'))
        else:
            page=get('/videos')
            rows=catalog(page)
            expected=int(re.search(r'共\s*([\d,]+)\s*集',page)[1].replace(',',''))
            last=max(map(int,re.findall(r'videos\?page=(\d+)',page)),default=1)
            def listing(n):
                cache=HOME/('page%d.json'%n)
                if args.resume and cache.exists():
                    return json.loads(cache.read_text(encoding='utf8'))
                group=catalog(get('/videos?page='+str(n)))
                save(cache,group)
                return group
            for group in pool.map(listing,range(2,last+1)):
                rows.update(group)
            print('catalog',len(rows),'expected',expected,flush=True)
            if len(rows)!=expected:
                raise ValueError('目录不完整，请重新同步')
            save(file,rows)
        if any(not re.fullmatch(r'[\w-]+',k) for k in rows):
            raise ValueError('目录编号异常')
        def needs_update(key):
            path=raw/(key+'.json')
            if args.refresh or not path.exists():
                return True
            prior=json.loads(path.read_text(encoding='utf8'))
            return not prior['text'] or (rows[key]['video'] and prior['video']!=rows[key]['video'])
        keys=[k for k in rows if needs_update(k)]
        print('pending',len(keys),flush=True)
        ok=0
        for i,good in enumerate(pool.map(fetch,keys),1):
            ok+=good
            if i%100==0 or i==len(keys):
                print(i,'of',len(keys),'with text',ok,flush=True)
        if ok != len(keys):
            print("存在空稿或失败项。建库后运行 search.py --missing 检查。")


if __name__=='__main__':
    main()
