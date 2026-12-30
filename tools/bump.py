#!/usr/bin/env python3
"""版本号自动化：一条命令同时改 build.gradle.kts 与生成 update.json 正文。

以前每发一版要手改两处 versionCode/versionName，再手抄 sha256/size 拼 JSON，
抄错一次就是「App 提示更新、下载下来装不上」。现在：

    python3 tools/bump.py 2.9.96                       # 只改版本号
    python3 tools/bump.py 2.9.96 --url https://... --size 7118922 --sha <sha256> --notes "..."

versionCode 默认 = 原值 + 1；versionName 必须比原来大，否则直接报错退出（防止回退版本号）。
给了 --url/--size/--sha 时，把 update.json 正文打印到 stdout（可直接粘到 GitHub），
同时写到 build/update.json 方便脚本取用。
"""
import argparse
import json
import pathlib
import re
import sys

GRADLE = pathlib.Path("app/build.gradle.kts")
OUT = pathlib.Path("build/update.json")


def parse_version(text: str):
    code = re.search(r"versionCode\s*=\s*(\d+)", text)
    name = re.search(r'versionName\s*=\s*"([^"]+)"', text)
    if not code or not name:
        sys.exit("找不到 versionCode / versionName，检查 app/build.gradle.kts")
    return int(code.group(1)), name.group(1)


def as_tuple(v: str):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--code", type=int, default=0)
    ap.add_argument("--url", default="")
    ap.add_argument("--size", type=int, default=0)
    ap.add_argument("--sha", default="")
    ap.add_argument("--notes", default="")
    a = ap.parse_args()

    text = GRADLE.read_text(encoding="utf-8")
    old_code, old_name = parse_version(text)
    if as_tuple(a.version) <= as_tuple(old_name):
        sys.exit(f"新版本号 {a.version} 必须大于当前 {old_name}")
    code = a.code or old_code + 1
    if code <= old_code:
        sys.exit(f"versionCode {code} 必须大于当前 {old_code}")

    text = re.sub(r"versionCode\s*=\s*\d+", f"versionCode = {code}", text, count=1)
    text = re.sub(r'versionName\s*=\s*"[^"]+"', f'versionName = "{a.version}"', text, count=1)
    GRADLE.write_text(text, encoding="utf-8")
    print(f"版本号 {old_name}({old_code}) → {a.version}({code})")

    if a.url:
        if len(a.sha) != 64:
            sys.exit("sha256 必须是 64 位十六进制")
        if a.size <= 0:
            sys.exit("size 必须大于 0")
        payload = {
            "versionCode": code,
            "versionName": a.version,
            "url": a.url,
            "size": a.size,
            "sha256": a.sha,
            "notes": a.notes,
        }
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
