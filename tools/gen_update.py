#!/usr/bin/env python3
"""打包后生成 update.json（应用内更新的远程清单）。

用法：
    python3 tools/gen_update.py <apk路径> [--url 直链] [--notes 文案 | --notes-file 文件] [--out 输出]

约定：
  * 默认仍按 GitHub Releases 附件拼 url；但当前仓库发不了 Release（无上传权限），
    实际线上用的是 CDN 短链 —— 这时必须显式传 --url，别让清单里躺一个 404 地址。
  * mirrorUrl 跟 url 保持同一个文件：GitHub 走 gh-proxy 镜像，CDN 直链直接复用。
  * 不带 --notes 时优先读 tools/release_notes.md。
  * 时间统一按北京时间 +0800 输出。
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "maochuanjin/GuFengCarPlayer"
DEFAULT_NOTES = os.path.join(ROOT, "tools/release_notes.md")

CST = timezone(timedelta(hours=8))


def version():
    text = open(os.path.join(ROOT, "app/build.gradle.kts"), encoding="utf-8").read()
    code = int(re.search(r"versionCode\s*=\s*(\d+)", text).group(1))
    name = re.search(r'versionName\s*=\s*"([^"]+)"', text).group(1)
    return code, name


def read_notes(path):
    """读说明文件：去掉开头那行「# 2.9.67」这类版本标题，清单正文只留内容。"""
    lines = [ln.rstrip() for ln in open(path, encoding="utf-8").read().splitlines()]
    while lines and (not lines[0].strip() or re.fullmatch(r"#?\s*v?\d+(?:\.\d+)+\s*", lines[0].strip())):
        lines.pop(0)
    return "\n".join(lines).strip()


def release_url(name):
    return "https://github.com/%s/releases/download/v%s/GuFengCarPlayer-%s.apk" % (REPO, name, name)


def main():
    ap = argparse.ArgumentParser(description="生成应用内更新清单 update.json")
    ap.add_argument("apk", help="APK 路径")
    ap.add_argument("--url", default="", help="APK 直链（默认按 GitHub Release 附件拼）")
    ap.add_argument("--notes", default="", help="升级说明（优先于 --notes-file）")
    ap.add_argument("--notes-file", default=DEFAULT_NOTES, help="升级说明文件")
    ap.add_argument("--out", default=os.path.join(ROOT, "update.json"), help="输出路径")
    args = ap.parse_args()

    if not os.path.isfile(args.apk):
        print("APK 不存在：%s" % args.apk)
        return 1

    code, name = version()
    size = os.path.getsize(args.apk)
    sha = hashlib.sha256(open(args.apk, "rb").read()).hexdigest()

    url = args.url.strip() or release_url(name)
    is_github = "github.com" in url and "/releases/download/" in url
    mirror = ("https://gh-proxy.com/" + url) if is_github else url

    notes = args.notes.strip()
    if not notes and os.path.isfile(args.notes_file):
        notes = read_notes(args.notes_file)

    manifest = {
        "code": code,
        "versionCode": code,
        "versionName": name,
        "url": url,
        "mirrorUrl": mirror,
        "size": size,
        "sha256": sha,
        "generated": datetime.now(CST).strftime("%Y-%m-%dT%H:%M:%S+0800"),
        "notes": notes,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("update.json → %s" % args.out)
    print("  v%s / code %d / %d 字节 / sha256 %s…" % (name, code, size, sha[:12]))
    print("  url      %s" % url)
    print("  mirror   %s" % mirror)
    if is_github:
        print("  注意：GitHub Release 通道当前发不了附件，若实际用 CDN 短链请带 --url 重新生成。")
    if notes:
        print("  notes    %d 字" % len(notes))
    else:
        print("  notes    空：建议在 tools/release_notes.md 写一段")
    return 0


if __name__ == "__main__":
    sys.exit(main())
