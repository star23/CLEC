"""Search curated notes, one public transcript, or a local EPUB."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import zipfile
from xml.etree import ElementTree as ET

REF = Path(__file__).resolve().parents[1] / "references"


class Transcript(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.active = "whitespace-pre-line" in dict(attrs).get("class", "").split()

    def handle_endtag(self, tag):
        if tag == "p":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def episode(key):
    url = "https://clectw.com/ep/" + key
    raw = subprocess.check_output(["curl", "-q", "-fsS", "--max-time", "25", url])
    parser = Transcript()
    parser.feed(raw.decode("utf8"))
    if not parser.parts:
        raise ValueError("页面缺少可识别的逐字稿，请打开 " + url)
    yield url + "（自动转录，需核对发言人）", "".join(parser.parts)


def sources(args):
    if args.episode:
        yield from episode(args.episode)
    elif args.epub:
        with zipfile.ZipFile(args.epub) as z:
            for name in z.namelist():
                if name.lower().endswith((".xhtml", ".html", ".htm")):
                    doc = ET.fromstring(z.read(name))
                    yield name, "".join(doc.itertext())
    else:
        for line in (REF / "courses.md").read_text(encoding="utf8").splitlines():
            if re.match(r"^\|\d{4}-", line) and line[1:11] >= args.since:
                yield line[1:11], line
        if not args.since:
            for file in sorted(REF.glob("*.md")):
                if file.name != "courses.md":
                    yield file.name, file.read_text(encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("keyword")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--episode")
    group.add_argument("--epub", type=Path)
    group.add_argument("--since", default="")
    p.add_argument("--limit", type=int, default=8)
    a = p.parse_args()
    if not a.keyword.strip() or a.limit < 1:
        p.error("请输入关键词且 limit 至少为 1")
    if a.episode and not re.fullmatch(r"(ep|talk|short)-[0-9]{5}", a.episode):
        p.error("期号示例 ep-00211")
    if a.since and not re.fullmatch(r"\d{4}(-(?:0[1-9]|1[0-2])(-(?:0[1-9]|[12]\d|3[01]))?)?", a.since):
        p.error("日期格式 YYYY、YYYY-MM 或 YYYY-MM-DD")
    count = 0
    try:
        for label, content in sources(a):
            content = " ".join(content.split())
            for hit in re.finditer(re.escape(a.keyword), content, re.I):
                print(label, content[max(0, hit.start()-92):hit.end()+100])
                count += 1
                if count >= a.limit:
                    return
    except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        p.error(str(exc))
    if not count:
        print("本次范围没有字面匹配，请尝试繁简异体或其他期号。")


if __name__ == "__main__":
    main()
