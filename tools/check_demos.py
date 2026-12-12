"""离线检查两个演示的页面、媒体和已生成的副本。"""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

STATIC = Path(__file__).resolve().parents[1] / "static"
BID, COURSE = "bid-check-demo", "cs329a-course-demo"
POSTER, VIDEO = "poster.png", "cs329a-course-demo-v1.mp4"
MEDIA = {
    POSTER: "f56726e8be9fabc5412c62d8cd664da664ded4a5a137cd34fcc1bc95d118913f",
    VIDEO: "2e785c4f2d09750f85f59e37899da16fe74d84a7cb690026361f4565ea6cf871",
}
FILES = {BID: {"index.html"}, COURSE: {"index.html", *MEDIA}}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = 0
        self.in_video = False
        self.posters = []
        self.sources = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            href = attrs.get("href") or ""
            url = urlsplit(href)
            if url.scheme != "https" or not url.hostname or any(c.isspace() for c in href):
                raise ValueError(f"第 {self.getpos()[0]} 行链接缺失或无效")
            self.links += 1
        elif tag == "video":
            self.in_video = True
            if "controls" not in attrs or "src" in attrs:
                raise ValueError("请保留播放器控件并用 source 指定视频")
            self.posters.append(attrs.get("poster"))
        elif self.in_video and tag == "source":
            self.sources.append(attrs.get("src"))

    def handle_endtag(self, tag):
        if tag == "video":
            self.in_video = False


def contents(folder, names, mirror=False):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"演示目录缺失或为符号链接 {folder}")
    if not mirror and {p.name for p in folder.iterdir()} != names:
        raise ValueError(f"{folder} 缺少文件或存在额外文件，应仅含 {sorted(names)}")
    result = {}
    for name in names:
        path = folder / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"缺少普通文件 {path}")
        result[name] = path.read_bytes()
    return result


def check(site, source, output=None, mirror=False):
    files = contents(source, FILES[site])
    page = Page()
    page.feed(files["index.html"].decode("utf-8"))
    page.close()
    if not page.links:
        raise ValueError("页面缺少外链")
    if site == COURSE:
        if page.posters != [POSTER] or page.sources != [VIDEO]:
            raise ValueError("课程封面或视频引用错误")
        for name, digest in MEDIA.items():
            if sha256(files[name]).hexdigest() != digest:
                raise ValueError(f"{name} 与已核验的媒体不一致")
    if output is not None:
        if output.resolve() == source.resolve():
            raise ValueError("请指定独立的输出目录")
        copied = contents(output, FILES[site], mirror)
        for name, data in files.items():
            if copied[name] != data:
                raise ValueError(f"{output / name} 与源文件不一致")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path, help="Hugo 输出根目录")
    mode.add_argument("--mirror", nargs=2, metavar=("NAME", "DIR"), help="单个项目 Pages 仓")
    args = parser.parse_args()
    sites = FILES
    if args.mirror:
        name, directory = args.mirror
        if name not in FILES:
            parser.error(f"可选项目 {', '.join(FILES)}")
        sites = [name]
    for site in sites:
        dest = args.output / site if args.output else None
        if args.mirror:
            dest = Path(directory)
        try:
            check(site, STATIC / site, dest, bool(args.mirror))
        except (ValueError, OSError) as exc:
            parser.exit(1, f"{site} 检查失败，{exc}\n")
        print(f"{site} 通过")


if __name__ == "__main__":
    main()
