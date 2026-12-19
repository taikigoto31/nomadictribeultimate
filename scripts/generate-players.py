"""players/ の公開名簿を生成。実行方法は players/README.md を参照。"""
import json
import re
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "players"
OUTPUT = ROOT / "js/data/player/rosters.js"


class ProfileLoader(yaml.BaseLoader):
    # 数字・日付・ON 等も入力どおりの文字列として扱う
    def construct_mapping(self, node, deep=False):
        values = super().construct_mapping(node, deep)
        if len(values) != len(node.value):
            raise ValueError(f"{node.start_mark}: 項目名または年度が重複しています")
        return values


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        return yaml.load(stream, Loader=ProfileLoader)


def photos(folder, year):
    for directory in sorted(folder.iterdir(), reverse=True):
        if not directory.is_dir() or not re.fullmatch(r"\d{4}", directory.name) or directory.name > year:
            continue
        files = sorted(f for f in directory.iterdir() if f.is_file()
                       and f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
        if not files:
            continue
        main = [f for f in files if f.stem.lower() == "main"]
        if len(main) != 1:
            raise ValueError(f"{directory}: main 画像を1枚指定してください")
        files.remove(main[0])
        return [quote(f.relative_to(ROOT).as_posix()) for f in main + files]
    return []


def profile(folder, data, year, entry):
    if set(entry) - {"ポジション", "背番号", "役職"} or not all(isinstance(v, str) for v in entry.values()):
        raise ValueError(f"{year} 所属の項目名と値を確認してください")
    position = entry["ポジション"]
    number = entry.get("背番号", "")
    if position not in ("HANDLER", "DEEP", "STAFF"):
        raise ValueError(f"{year} ポジションが不正です")
    if (position != "STAFF" or number) and not re.fullmatch("[0-9]+", number):
        raise ValueError(f"{year} 背番号は半角数字で指定してください")
    images = photos(folder, year)
    bio = "　/　".join(f"{key}：{data[key]}" for key in ("身長", "体重", "生年月日", "出身大学") if data.get(key))
    return {
        "id": folder.name, "legacyId": data.get("旧ID", ""),
        "name": data["氏名"], "nameEn": data["英語名"],
        "number": number, "position": position, "role": entry.get("役職", ""),
        "bio": bio, "representativeCareer": data.get("代表経歴", []),
        "playerImage": images[0] if images else "players/no-image.svg",
        "qnaImages": images,
        "qna": [{"q": q, "a": a} for q, a in data.get("質問", {}).items()]
    }


def generate():
    settings = read(SOURCE / "_settings.yml")
    if not settings:
        raise ValueError("_settings.yml に年度を登録してください")
    rosters = {}
    for year, config in settings.items():
        if not re.fullmatch("[0-9]{4}", year) or config["公開"] not in ("true", "false"):
            raise ValueError(f"_settings.yml: {year} の年度または公開設定が不正です")
        rosters[year] = []
    legacy_ids = set()
    for folder in sorted(SOURCE.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        try:
            if not re.fullmatch("[a-z][a-z0-9-]*", folder.name):
                raise ValueError("フォルダ名は英小文字で始まる英小文字・数字・ハイフンにしてください")
            data = read(folder / "profile.yml")
            if not data["氏名"].strip() or not data["英語名"].strip() or not data["所属"]:
                raise ValueError("氏名、英語名、所属が必要です")
            if not isinstance(data.get("代表経歴", []), list):
                raise ValueError("代表経歴はリストで指定してください")
            for question, answer in data.get("質問", {}).items():
                if not question or not isinstance(answer, str):
                    raise ValueError(f"質問「{question}」の回答はテキストで入力してください")
            legacy = data.get("旧ID")
            if legacy is not None:
                if not legacy.isdigit() or legacy in legacy_ids:
                    raise ValueError("旧IDが不正または重複しています")
                legacy_ids.add(legacy)
            for year, entry in data["所属"].items():
                if year not in rosters:
                    raise ValueError(f"{year} を _settings.yml に追加してください")
                player = profile(folder, data, year, entry)
                number = player["number"]
                if number and any(p["number"] and int(p["number"]) == int(number) for p in rosters[year]):
                    raise ValueError(f"{year} 背番号 {number} が重複しています")
                rosters[year].append(player)
        except Exception as error:
            raise ValueError(f"{folder}/profile.yml: {error}") from error
    for year, players in rosters.items():
        if settings[year]["公開"] == "false":
            rosters[year] = None
        else:
            players.sort(key=lambda p: int(p["legacyId"] or 0))
            print(year, len(players))
    return rosters


if __name__ == "__main__":
    content = json.dumps(generate(), ensure_ascii=False, indent=2)
    OUTPUT.write_text("// 自動生成。編集は players/ 内で行ってください。\n"
                      + "const rosterSeasons = " + content + ";\n", encoding="utf-8", newline="\n")
