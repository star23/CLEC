from pathlib import Path
import re
import unittest

from clec.scripts.search import Transcript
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
        t = Transcript()
        t.feed('<p>摘要</p><p class="whitespace-pre-line">問<b>答</b></p><p>其他</p>')
        self.assertEqual("".join(t.parts), "問答")

    def test_links(self):
        for f in ROOT.rglob("*.md"):
            for href in re.findall(r'\]\(([^)]+)\)', f.read_text(encoding="utf8")):
                if not href.startswith("https://"):
                    self.assertTrue((f.parent / href).is_file(), href)
        book = (ROOT / "references/book.md").read_text(encoding="utf8")
        self.assertEqual(list(map(int, re.findall(r'#c(\d+)', book))), list(range(1,55)))
