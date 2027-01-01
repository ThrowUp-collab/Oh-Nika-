#!/usr/bin/env python3
"""
build_handoff.py — собирает два архива передачи по репозиторию Oh-Nika-.

  полный  — репозиторий целиком (включая лента/ и workspace-*.zip) + git bundle + документы передачи
  лёгкий  — те же документы и весь текст, но без медиа и zip (для чтения и для агента без нужды в бинарях)

Запуск: python3 build_handoff.py
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
import datetime as dt

REPO = "/home/user/repo"
OUT = "/home/user"
STAMP = "2027-01-01"
NAME = f"nika-handoff-{STAMP}"
BUILD = os.path.join(OUT, "_build", NAME)

BINARY_EXT = {".mp4", ".webp", ".png", ".jpg", ".jpeg", ".ico", ".bin", ".zip", ".gif"}

INTRO = """# Передача: материалы по проекту «Oh, Nika!» — {stamp}

Один архив со всем, что нужно, чтобы продолжить работу без раскопок.

## Если ты агент с доступом к редактированию репозитория

1. Прочитай `репозиторий/00-НАЧНИ-ОТСЮДА.md` — там порядок чтения, состояние дел и ловушки.
2. Затем `репозиторий/РЕШЕНИЯ.md` и `репозиторий/ЗАДАЧИ.md`.
3. Не перепроверяй цифры вручную: `cd репозиторий/проверка && python3 verify_site.py`.
4. Готовый, но ещё не залитый коммит лежит в `передача/` — см. `передача/PR-описание.md`.

## Что внутри

| Папка | Что |
|---|---|
| `репозиторий/` | рабочее дерево репозитория `ThrowUp-collab/Oh-Nika-` на момент передачи (ветка `agent/verification-pass`) |
| `передача/repo.bundle` | полная git-история + ветка `agent/verification-pass` (только в полном архиве) |
| `передача/0001-*.patch` | тот же коммит в виде патча для `git am` |
| `передача/PR-описание.md` | текст PR и два способа залить ветку |
| `передача/build_handoff.py` | скрипт, которым собран этот архив |
| `manifest.json` | список файлов с размерами и хешами |
| `SHA256SUMS` | контрольные суммы |

## Как восстановить репозиторий с историей

Только для полного архива (в лёгком используйте патч):

```bash
git clone передача/repo.bundle Oh-Nika-
cd Oh-Nika-
git checkout agent/verification-pass     # ветка с неперелитым коммитом
git remote add origin https://github.com/ThrowUp-collab/Oh-Nika-.git
git push origin agent/verification-pass
```

Либо без истории: скопировать `репозиторий/` и применить `git am передача/0001-*.patch`.

## Что важно помнить

- Репозиторий публичный специально (чтобы читали агенты без прав записи); когда документация будет собрана, владелец сделает его приватным.
- Копии материалов проекта лежат осознанно, для личного архива; авторство не присваивается, по просьбе автора удаляются.
- Снимок сайта (17.12.2026) и актуальное состояние (01.01.2027) в документах разделены — не смешивать.

Собрано: {built}
"""


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sh(cmd: list[str], cwd: str | None = None) -> str:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout


def copy_tree(src: str, dst: str, skip_binary: bool) -> int:
    n = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "_build"}]
        for f in files:
            p = os.path.join(root, f)
            if skip_binary and os.path.splitext(f)[1].lower() in BINARY_EXT:
                continue
            rel = os.path.relpath(p, src)
            target = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(p, target)
            n += 1
    return n


def make_zip(src_dir: str, zip_path: str) -> None:
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(src_dir):
            dirs.sort()
            for f in sorted(files):
                p = os.path.join(root, f)
                z.write(p, os.path.relpath(p, os.path.dirname(src_dir)))


def build(variant: str) -> dict:
    print(f"\n=== {variant} ===")
    root = os.path.join(BUILD, variant)
    if os.path.exists(root):
        shutil.rmtree(root)
    os.makedirs(root)

    repo_dst = os.path.join(root, "репозиторий")
    n_repo = copy_tree(REPO, repo_dst, skip_binary=(variant == "лёгкий"))

    pered = os.path.join(root, "передача")
    os.makedirs(pered)

    # bundle только в полном варианте (в лёгком он весит больше всего остального)
    if variant == "полный":
        bundle = os.path.join(pered, "repo.bundle")
        sh(["git", "bundle", "create", bundle, "--all"], cwd=REPO)
    patch_src = "/home/user/patch"
    patches = sorted(os.listdir(patch_src)) if os.path.isdir(patch_src) else []
    for p in patches:
        shutil.copy2(os.path.join(patch_src, p), os.path.join(pered, p))
    shutil.copy2("/home/user/PR-описание.md", os.path.join(pered, "PR-описание.md"))
    shutil.copy2(__file__, os.path.join(pered, "build_handoff.py"))

    built = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    with open(os.path.join(root, "00-ЧИТАЙ-ПЕРВЫМ.md"), "w", encoding="utf-8") as f:
        f.write(INTRO.format(stamp=STAMP, built=built))

    # манифест и суммы
    entries = []
    for r, d, fs in os.walk(root):
        d.sort()
        for f in sorted(fs):
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root)
            if rel in ("manifest.json", "SHA256SUMS"):
                continue
            entries.append({"файл": rel, "байт": os.path.getsize(p), "sha256": sha256(p)})

    manifest = {
        "вариант": variant,
        "собрано": built,
        "источник": REPO,
        "ветка": sh(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=REPO).strip(),
        "коммит": sh(["git", "rev-parse", "HEAD"], cwd=REPO).strip(),
        "файлов": len(entries),
        "байт": sum(e["байт"] for e in entries),
        "файлы": entries,
    }
    with open(os.path.join(root, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="utf-8") as f:
        for e in entries:
            f.write(f"{e['sha256']}  {e['файл']}\n")

    zip_path = os.path.join(OUT, f"{NAME}_{variant}.zip")
    make_zip(root, zip_path)
    size = os.path.getsize(zip_path)
    print(f"файлов: {n_repo} из репозитория · записей в манифесте: {len(entries)}")
    print(f"архив: {zip_path}  ({size / 1e6:.1f} МБ)")
    return {"вариант": variant, "zip": zip_path, "bytes": size, "files": len(entries)}


def main() -> int:
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    results = [build("полный"), build("лёгкий")]

    print("\n=== ИТОГО ===")
    for r in results:
        print(f"{r['вариант']:8} {r['bytes'] / 1e6:8.1f} МБ  {r['files']:4} файлов  {os.path.basename(r['zip'])}")
    with open(os.path.join(OUT, f"{NAME}_архивы.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    shutil.rmtree(BUILD, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
