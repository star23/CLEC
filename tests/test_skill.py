from pathlib import Path
import re
import unittest

import json
import sqlite3
import tempfile
from clec.scripts.archive import build
from clec.scripts.search import options, results
from clec.scripts.collect import extract
from clec.scripts.stress import scenario

ROOT = Path(__file__).resolve().parents[1] / "clec"


class Tests(unittest.TestCase):
    def test_retirement(self):
        s = scenario(1000, 20, 8, "433", 20, [40, 75])
        self.assertEqual(s["压力后总资产"], 615)
        self.assertEqual(s["未圈定防御余额"], 280)
        self.assertEqual(s["防御仓覆盖年数（收入中断）"], 15)
        self.assertEqual(s["防御仓覆盖年数（收入持续）"], 25)

    def test_shortfall(self):
        s = scenario(16, 10, 10, "703", 10, [100, 100])
        self.assertAlmostEqual(s["圈定缺口"], 5.2)
        self.assertEqual(s["年度净缺口"], 0)
        self.assertEqual(s["未圈定防御余额"], 0)

    def test_bad_inputs(self):
        for mix, d in [("999", 0), ("433", 101), ("442", -1), ("622", float("nan"))]:
            with self.assertRaises(ValueError):
                scenario(100, 5, 0, mix, 0, [d, 0])

    def test_transcript(self):
        text = '<div data-ep="{&quot;slug&quot;:&quot;ep-00211&quot;,&quot;videoId&quot;:&quot;I_jVgcpHyGk&quot;}">'
        text += '<p>摘要</p>完整逐字稿<p class="whitespace-pre-line">問<b>答</b>&amp;答案</p><p>其他</p>'
        self.assertEqual(extract(text)["text"], "問答&答案")
        self.assertEqual(extract(text.split('完整逐字稿')[0])["text"], "")

    def test_index(self):
        with tempfile.TemporaryDirectory() as name:
            home=Path(name)
            (home/'raw').mkdir()
            rows={}
            for i,text in enumerate(['比特幣、比特幣','比特幣','','現金','缺日期']):
                key='ep-%05d'%i
                row=dict(slug=key,title='標題 '+('03/06/2020' if not i else ''),
                         date='' if i in (0,4) else '2025-06-01',video=str(max(1,i)))
                rows[key]=row
                (home/'raw'/(key+'.json')).write_text(json.dumps(dict(row,text=text)))
            rows['short-00001a']=dict(row,slug='short-00001a',video='pending')
            (home/'catalog.json').write_text(json.dumps(rows))
            build(home,{'幣':'币','現':'现'})
            with sqlite3.connect(home/'clec.sqlite3') as db:
                def hits(*args):
                    return list(results(db,options(list(args))))
                self.assertEqual(len(hits('比特币')),1)
                self.assertEqual(len(hits('比特幣','--all-hits')),2)
                self.assertIn('2020-03-06',hits('比特币','--until','2020')[0])
                self.assertEqual(len(hits('比特币','--since','2021')),0)
                self.assertEqual(len(hits('现金')),1)
                self.assertEqual(len(hits('--missing')),2)
                self.assertEqual(len(hits('標題','--title','--missing')),2)
                self.assertEqual(len(hits('缺日期','--until','2026')),0)
                self.assertIn('ep-00001',hits('--episode','ep-00001')[0])
                self.assertFalse(hits('x" OR 1 --'))

    def test_links(self):
        for f in ROOT.rglob("*.md"):
            for href in re.findall(r'\]\(([^)]+)\)', f.read_text(encoding="utf8")):
                if not href.startswith("https://"):
                    self.assertTrue((f.parent / href).is_file(), href)
        book = (ROOT / "references/book.md").read_text(encoding="utf8")
        self.assertEqual(book.count('https://zeroboss2006.pages.dev/ebook'),1)
