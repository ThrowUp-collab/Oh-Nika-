#!/usr/bin/env python3
"""
verify_site.py — сверка записанных фактов о oh-nika.com с текущим состоянием.

Зачем: следующий агент не должен перепроверять всё вручную. Один запуск показывает,
что осталось как было (✓), что изменилось (Δ с числами) и что перестало существовать (✗).

    python3 verify_site.py            # сверка и отчёт
    python3 verify_site.py --json     # только машинный результат
    python3 verify_site.py --update   # перезаписать facts.json текущими значениями

Зависимостей нет (urllib + struct). Если сеть режет запросы — откатывается на curl.
"""

from __future__ import annotations

import json
import os
import re
import socket
import ssl
import struct
import subprocess
import sys
import datetime as dt

BASE = "https://www.oh-nika.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "facts.json")

# Поля, которые меняются каждую секунду — их нельзя сверять как «факты».
VOLATILE = {
    "сайт.api/clock.marks",
    "сайт.api/clock.seconds",
    "сайт.api/clock.msToTick",
    "сайт.live-status.now",
    "соцсети.discord.онлайн",   # живой счётчик «сколько сейчас в сети», меняется постоянно
}


# --------------------------------------------------------------------------- #
# сеть
# --------------------------------------------------------------------------- #

def fetch(url: str, timeout: int = 30) -> tuple[int, bytes, dict]:
    """HTTP GET с UA и откатом на curl. Возвращает (код, тело, заголовки)."""
    try:
        import urllib.request

        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return r.status, r.read(), dict(r.headers)
    except Exception:
        pass
    try:
        out = subprocess.run(
            ["curl", "-sSL", "-m", str(timeout), "-A", UA, "-w", "\n%{http_code}", url],
            capture_output=True,
        )
        raw = out.stdout
        if b"\n" in raw:
            body, code = raw.rsplit(b"\n", 1)
            return int(code.strip() or 0), body, {}
        return out.returncode, raw, {}
    except Exception:
        return 0, b"", {}


def head_status(url: str, timeout: int = 20) -> int:
    code, _, _ = fetch(url, timeout)
    return code


def cname(host: str) -> str | None:
    try:
        return socket.getaddrinfo(host, 443)[0][4][1] if False else socket.getfqdn(host)
    except Exception:
        return None


def cname_chain(host: str) -> str:
    """Имя, на которое указывает CNAME (через socket.gethostbyname_ex каноническое имя)."""
    try:
        name, aliases, _ = socket.gethostbyname_ex(host)
        return name if name != host else (aliases[0] if aliases else "")
    except Exception:
        return ""


def mp4_duration(data: bytes) -> float | None:
    i = data.find(b"mvhd")
    if i < 0:
        return None
    if len(data) < i + 40:
        return None
    version = data[i + 4]
    if version == 0:
        timescale, duration = struct.unpack(">II", data[i + 16 : i + 24])
    else:
        timescale = struct.unpack(">I", data[i + 24 : i + 28])[0]
        duration = struct.unpack(">Q", data[i + 28 : i + 36])[0]
    return round(duration / timescale, 2) if timescale else None


# --------------------------------------------------------------------------- #
# измерения
# --------------------------------------------------------------------------- #

def measure() -> dict:
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    m: dict = {"измерено_в": now, "сайт": {}, "соцсети": {}}

    code, body, headers = fetch(BASE + "/")
    m["сайт"]["index_html"] = {"http": code, "bytes": len(body)}

    for path in ["style.css?v=14", "main.js?v=16", "languages.js?v=16", "actor.js?v=10"]:
        c, b, _ = fetch(f"{BASE}/{path}")
        m["сайт"][path.split("?")[0]] = {"http": c, "bytes": len(b)}

    for path in ["media/poses.webp", "media/companion.bin"]:
        c, b, _ = fetch(f"{BASE}/{path}")
        m["сайт"][path] = {"http": c, "bytes": len(b)}

    c, film, _ = fetch(f"{BASE}/media/film.mp4", timeout=90)
    m["сайт"]["media/film.mp4"] = {"http": c, "bytes": len(film), "seconds": mp4_duration(film)}

    c, clock, _ = fetch(f"{BASE}/api/clock")
    try:
        m["сайт"]["api/clock"] = {"http": c, **json.loads(clock.decode("utf-8", "replace"))}
    except Exception:
        m["сайт"]["api/clock"] = {"http": c, "raw": clock[:200].decode("utf-8", "replace")}

    c, live, _ = fetch(f"{BASE}/live-status")
    try:
        d = json.loads(live.decode("utf-8", "replace"))
        if isinstance(d.get("start"), (int, float)) and d["start"] > 0:
            d["start_iso"] = dt.datetime.fromtimestamp(
                d["start"] / 1000, dt.timezone.utc
            ).isoformat(timespec="seconds")
        m["сайт"]["live-status"] = {"http": c, **d}
    except Exception:
        m["сайт"]["live-status"] = {"http": c, "raw": live[:200].decode("utf-8", "replace")}

    # языки из languages.js
    c, langs, _ = fetch(f"{BASE}/languages.js?v=16")
    m["сайт"]["languages"] = sorted(set(re.findall(rb'"([a-z]{2}(?:-[A-Z]{2})?)":\{"lang":', langs)))
    m["сайт"]["languages"] = [x.decode() for x in m["сайт"]["languages"]]

    m["сайт"]["cname_www"] = cname_chain("www.oh-nika.com")
    m["сайт"]["apex_redirect"] = head_status("https://oh-nika.com/")

    # Discord
    c, dj, _ = fetch("https://discord.com/api/v10/invites/bncM7y3pMR?with_counts=true")
    try:
        d = json.loads(dj.decode("utf-8", "replace"))
        m["соцсети"]["discord"] = {
            "название": d.get("guild", {}).get("name"),
            "участников": d.get("approximate_member_count"),
            "онлайн": d.get("approximate_presence_count"),
        }
    except Exception:
        m["соцсети"]["discord"] = {"http": c}

    # TikTok
    c, tt, _ = fetch("https://www.tiktok.com/@nikas.little.world")
    txt = tt.decode("utf-8", "replace")
    def num(key: str):
        mm = re.search(r'"%s":(\d+)' % key, txt)
        return int(mm.group(1)) if mm else None
    m["соцсети"]["tiktok"] = {
        "http": c,
        "подписчиков": num("followerCount"),
        "лайков": num("heartCount"),
        "видео": num("videoCount"),
    }

    # YouTube
    c, yt, _ = fetch("https://www.youtube.com/channel/UC1N9rgRIxv3cYJa72sNGm5g")
    ytxt = yt.decode("utf-8", "replace")
    mm = re.search(r"([\d.,]+[KMB]?)\s+subscribers", ytxt)
    m["соцсети"]["youtube"] = {"http": c, "подписчиков": mm.group(1) if mm else None}

    return m


# --------------------------------------------------------------------------- #
# сверка
# --------------------------------------------------------------------------- #

def flat(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flat(v, key + "."))
        elif isinstance(v, list):
            out[key] = ",".join(str(x) for x in v)
        else:
            out[key] = v
    return out


def compare(expected: dict, actual: dict) -> list[tuple[str, str, object, object]]:
    """Возвращает список (статус, ключ, было, стало)."""
    e, a = flat(expected), flat(actual)
    rows = []
    for key in sorted(set(e) | set(a)):
        if key.endswith("измерено_в") or key in VOLATILE:
            continue
        ev, av = e.get(key, "<нет>"), a.get(key, "<нет>")
        if ev == av:
            rows.append(("ok", key, ev, av))
        elif key not in e:
            rows.append(("new", key, "—", av))
        elif key not in a:
            rows.append(("gone", key, ev, "—"))
        else:
            rows.append(("diff", key, ev, av))
    return rows


def main() -> int:
    as_json = "--json" in sys.argv
    update = "--update" in sys.argv

    actual = measure()

    if update or not os.path.exists(FACTS):
        with open(FACTS, "w", encoding="utf-8") as f:
            json.dump(actual, f, ensure_ascii=False, indent=2)
        print(f"facts.json записан: {FACTS}")
        if not as_json:
            print(json.dumps(actual, ensure_ascii=False, indent=2)[:2000])
        return 0

    expected = json.load(open(FACTS, encoding="utf-8"))
    rows = compare(expected, actual)

    if as_json:
        print(json.dumps(
            {"измерено_в": actual["измерено_в"],
             "изменения": [{"статус": s, "ключ": k, "было": e, "стало": a}
                           for s, k, e, a in rows if s != "ok"]},
            ensure_ascii=False, indent=2))
        return 0

    mark = {"ok": "  ✓", "diff": "  Δ", "new": "  +", "gone": "  ✗"}
    print(f"Сверка с facts.json · измерено {actual['измерено_в']}\n")
    changed = 0
    for status, key, ev, av in rows:
        if status == "ok":
            continue
        changed += 1
        print(f"{mark[status]} {key}\n      было:  {ev}\n      стало: {av}")
    total = len(rows)
    same = total - changed
    print(f"\nитого: {same} без изменений, {changed} расхождений (всего {total} полей)")
    if changed:
        print("\nЕсли расхождения ожидаемы — обновите эталон:  python3 verify_site.py --update")
        print("и не забудьте поправить цифры в отчёт-oh-nika-читаемый.md (§10) и repo_razbor.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
