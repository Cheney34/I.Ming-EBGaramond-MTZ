#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""01 · 下载源字体与授权文本到 src/

  src/I.Ming-8.10.ttf                       ichitenfont/I.Ming → 8.10 目录
  src/EBGaramond-VF.ttf                     google/fonts → ofl/ebgaramond（可变字体，wght 400–800）
  src/OFL.txt                               EB Garamond 的 SIL OFL 1.1 全文
  src/IPA_Font_License_Agreement_v1.0.md    I.Ming 的 IPA 授权协议全文

用 sha256 固定版本：上游分支移动 / 换版本时直接报错，而不是悄悄换掉输入。
"""
import hashlib
import os
import shutil
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (SRC_DIR, IM_URL, IM_SHA256, EB_URL, EB_SHA256,
                    OFL_URL, OFL_SHA256, IPA_URL)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest, sha=None):
    name = os.path.basename(dest)
    if os.path.exists(dest) and (sha is None or sha256(dest) == sha):
        print("cached  %s" % name)
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "iming-ebgaramond-mtz"})
    print("GET     %s" % url)
    with urllib.request.urlopen(req, timeout=180) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    if sha is not None:
        got = sha256(tmp)
        if got != sha:
            os.remove(tmp)
            sys.exit("sha256 mismatch for %s\n  want %s\n  got  %s" % (name, sha, got))
    os.replace(tmp, dest)
    print("ok      %s  %.1f MB" % (name, os.path.getsize(dest) / 1048576))


def main():
    os.makedirs(SRC_DIR, exist_ok=True)
    fetch(IM_URL, os.path.join(SRC_DIR, "I.Ming-8.10.ttf"), IM_SHA256)
    fetch(EB_URL, os.path.join(SRC_DIR, "EBGaramond-VF.ttf"), EB_SHA256)
    fetch(OFL_URL, os.path.join(SRC_DIR, "OFL.txt"), OFL_SHA256)
    fetch(IPA_URL, os.path.join(SRC_DIR, "IPA_Font_License_Agreement_v1.0.md"))
    print("sources ready in %s" % SRC_DIR)


if __name__ == "__main__":
    main()