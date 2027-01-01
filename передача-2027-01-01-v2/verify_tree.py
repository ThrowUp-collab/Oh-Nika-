#!/usr/bin/env python3
"""Сверка дерева репозитория с manifest.json из этого handoff-комплекта.

Использование:
    python3 verify_tree.py [корень-репозитория]     # по умолчанию — текущая папка

Что делает: каждый файл из «файлы» манифеста должен существовать и совпадать
по sha256. Лишние файлы (не из манифеста) показываются справочно — сам загруженный
zip в передача-2027-01-01-v2/, .git и служебные папки — это норма, они не ошибка.
Код возврата: 0 — всё сходится; 1 — есть отсутствующие или несовпадающие файлы.
"""
import hashlib
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
man = json.loads(
    (pathlib.Path(__file__).with_name("manifest.json")).read_text(encoding="utf-8")
)
files = {f["путь"]: f for f in man["файлы"]}

missing, mismatch, extra = [], [], []
for rel, f in files.items():
    p = root / rel
    if not p.is_file():
        missing.append(rel)
        continue
    if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
        mismatch.append(rel)

for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts:
        continue
    rel = p.relative_to(root).as_posix()
    if rel not in files and not rel.startswith("передача-2027-01-01-v2/"):
        extra.append(rel)

ok = len(files) - len(missing) - len(mismatch)
print(f"манифест: голова {man['голова']['коммит'][:12]} ({len(files)} файлов); корень: {root}")
print(f"совпадает: {ok}; отсутствует: {len(missing)}; хеш не сошёлся: {len(mismatch)}")
for rel in missing[:20]:
    print("  MISSING ", rel)
for rel in mismatch[:20]:
    print("  MISMATCH", rel)
if extra:
    print(f"лишних файлов (не в манифесте, справочно): {len(extra)}")
    for rel in extra[:20]:
        print("  EXTRA   ", rel)
sys.exit(1 if (missing or mismatch) else 0)
