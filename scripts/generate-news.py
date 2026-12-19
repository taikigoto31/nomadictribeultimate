"""年度別のニュース原稿からサイト用データを生成する（Python 3.10以上）。"""
import hashlib
import json
import re
from datetime import datetime
from html import escape
from itertools import groupby
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "content/news"
OUTPUT = ROOT / "js/data/news/news-data.js"
LOGO = "images/NomadicTribeLogo.png"
FIELDS = {"タイトル", "カテゴリー", "公開", "メイン画像", "ギャラリー", "旧ID"}


def image_path(year, name):
    folder = ROOT / "images/news" / year
    if not name or "/" in name or "\\" in name or not (folder / name).is_file():
        raise ValueError(f"画像が見つかりません: images/news/{year}/{name}")
    return f"images/news/{year}/{quote(name)}"


def inline(text):
    def link(match):
        label, url = match.groups()
        parts = urlsplit(url)
        if parts.scheme not in ("https", "http") or not parts.hostname or re.search(r"\s", url):
            raise ValueError(f"リンクのURLを確認してください: {url}")
        return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a>'

    text = escape(text)
    text = re.sub(r"【リンク】([^｜]+)｜([^【]+?)(?:【/リンク】|$)", link, text)
    text = re.sub(r"【強調】(.+?)【/強調】", r"<strong>\1</strong>", text)
    if re.search(r"【/?(?:リンク|強調)】", text):
        raise ValueError(f"記号の書式を確認してください: {text}")
    return text


def photo(line, year):
    values = line.removeprefix("【画像】").split("｜", 2)
    src = image_path(year, values[0].strip())
    alt = escape(values[1]) if len(values) > 1 else ""
    caption = f"<figcaption>{escape(values[2])}</figcaption>" if len(values) == 3 else ""
    return f'<figure class="news-photo"><img src="{src}" alt="{alt}">{caption}</figure>'


def line_type(line):
    if not line or line == "---":
        return line
    for prefix in ("■", "◆", "・", "【画像】"):
        if line.startswith(prefix):
            return prefix
    return "paragraph"


def render(body, year):
    blocks = []
    for kind, group in groupby(map(str.strip, body.splitlines()), line_type):
        lines = list(group)
        if not kind:
            continue
        if kind == "【画像】":
            photos = "".join(photo(line, year) for line in lines)
            css = "news-photo-grid" if len(lines) > 1 else "news-photo-single"
            blocks.append(f'<div class="{css}">{photos}</div>')
        elif kind == "・":
            items = "".join(f"<li>{inline(line[1:].strip())}</li>" for line in lines)
            blocks.append(f"<ul>{items}</ul>")
        elif kind in ("■", "◆"):
            tag = "h3" if kind == "■" else "h4"
            blocks.extend(f"<{tag}>{inline(line[1:].strip())}</{tag}>" for line in lines)
        elif kind == "---":
            blocks.append("<hr>")
        else:
            blocks.append("<p>" + "<br>".join(map(inline, lines)) + "</p>")
    return "\n".join(blocks)


def article(path):
    year = path.parent.name
    stamp, _, name = path.stem.partition("_")
    if not name or not re.fullmatch("[0-9]{8}", stamp) or stamp[:4] != year:
        raise ValueError("年度に合わせた YYYYMMDD_記事名.txt を指定してください")
    date = datetime.strptime(stamp, "%Y%m%d").strftime("%Y.%m.%d")
    header, sep, body = path.read_text(encoding="utf-8-sig").partition("【本文】")
    fields = {}
    key = None
    for line in map(str.strip, header.splitlines()):
        if not line:
            continue
        if line.startswith("【") and line.endswith("】"):
            key = line[1:-1]
            if key not in FIELDS or key in fields:
                raise ValueError(f"項目名が不正または重複しています: {line}")
            fields[key] = ""
        elif key and not fields[key]:
            fields[key] = line
        else:
            raise ValueError(f"項目を確認してください: {line}")
    if fields.get("公開") == "しない":
        return None
    if fields.get("公開") != "する":
        raise ValueError("公開は「する」か「しない」を指定してください")
    if not fields.get("タイトル") or not fields.get("カテゴリー") or not sep or not body.strip():
        raise ValueError("タイトル、カテゴリー、本文が必要です")
    # 既存リンクは旧IDを維持。新規記事は他記事の追加や削除で変わらない数値ID。
    legacy = fields.get("旧ID")
    item_id = int(legacy) if legacy else int(hashlib.sha256(path.name.encode()).hexdigest()[:12], 16)
    if not 0 < item_id < 2**53:
        raise ValueError("IDが不正です")
    main = fields.get("メイン画像")
    return dict(id=item_id, date=date, title=fields["タイトル"], category=fields["カテゴリー"],
                image=image_path(year, main) if main else LOGO, link="",
                galleryTournament=fields.get("ギャラリー", ""), content=render(body, year))


def generate():
    items = {}
    for path in sorted(SOURCE.glob("*/*.txt")):
        try:
            item = article(path)
            if item:
                if item["id"] in items:
                    raise ValueError("記事IDが重複しています")
                items[item["id"]] = item
        except (ValueError, OSError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
    return sorted(items.values(), key=lambda item: item["date"], reverse=True)


if __name__ == "__main__":
    data = generate()
    OUTPUT.write_text("// 自動生成。編集は content/news/ のテキストファイルで行ってください。\n"
                      + "window.newsData = " + json.dumps(data, ensure_ascii=False, indent=2)
                      + ";\n", encoding="utf-8", newline="\n")
    print(f"公開記事 {len(data)} 件")
