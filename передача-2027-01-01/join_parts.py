#!/usr/bin/env python3
"""
join_parts.py — собрать архив из частей и проверить целостность.

    python3 join_parts.py                 # собрать nika-handoff-full.zip рядом с частями
    python3 join_parts.py --unpack        # собрать и сразу распаковать
    python3 join_parts.py --check         # только проверить части, не собирать

Проверяет sha256 каждой части и итогового файла по SHA256SUMS из этой же папки.
Зависимостей нет.
"""

from __future__ import annotations

import hashlib
import glob
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "nika-handoff-full.zip"
SUMS = os.path.join(HERE, "SHA256SUMS")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sums() -> dict[str, str]:
    out = {}
    if not os.path.exists(SUMS):
        return out
    for line in open(SUMS, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        parts = line.split(None, 1)
        if len(parts) == 2:
            out[parts[1].lstrip("* ")] = parts[0]
    return out


def main() -> int:
    sums = load_sums()
    parts = sorted(glob.glob(os.path.join(HERE, TARGET + ".[0-9][0-9][0-9]")))
    if not parts:
        print(f"части не найдены: ожидались {TARGET}.001, .002, …")
        return 1

    print(f"частей: {len(parts)}")
    ok = True
    for p in parts:
        name = os.path.basename(p)
        size = os.path.getsize(p)
        digest = sha256(p)
        expected = sums.get(name)
        state = "ok" if expected == digest else ("НЕ СОВПАЛО" if expected else "нет в SHA256SUMS")
        if expected and expected != digest:
            ok = False
        print(f"  {name:32} {size / 1048576:6.1f} МБ  {state}")
    if not ok:
        print("\nчасть повреждена или не та — перекачайте её и повторите")
        return 2
    if "--check" in sys.argv:
        print("\nвсе части на месте")
        return 0

    out = os.path.join(HERE, TARGET)
    with open(out, "wb") as dst:
        for p in parts:
            with open(p, "rb") as src:
                for chunk in iter(lambda: src.read(1 << 20), b""):
                    dst.write(chunk)
    digest = sha256(out)
    expected = sums.get(TARGET)
    size = os.path.getsize(out)
    print(f"\nсобран: {out}  ({size / 1048576:.1f} МБ)")
    print(f"sha256: {digest}")
    if expected:
        print("сверка с SHA256SUMS:", "ok" if expected == digest else "НЕ СОВПАЛО")
        if expected != digest:
            return 3

    if "--unpack" in sys.argv:
        where = os.path.join(HERE, "распаковано")
        os.makedirs(where, exist_ok=True)
        with zipfile.ZipFile(out) as z:
            z.extractall(where)
        print(f"распаковано в {where}")
        print("внутри: полный/00-ЧИТАЙ-ПЕРВЫМ.md — начните с него")
    else:
        print(f"\nраспаковать: python3 join_parts.py --unpack   (или любым архиватором)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
