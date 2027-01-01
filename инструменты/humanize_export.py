#!/usr/bin/env python3
"""
humanize_export.py — превращает экспорт разговора Arena Agent (*.json) в три
связанных читаемых слоя + машинный JSON.

Зачем: в исходном JSON реплики, вызовы инструментов и «размышления» лежат в одной
плоской ленте вместе с длинными техническими записями. Читать это человеку
неудобно, а ИИ, наоборот, полезна именно программная часть.

Что получается на выходе (все файлы связаны сквозными якорями вида M1.S4):

  00-индекс.md        — карта слоёв, статистика, правила чтения
  01-беседа.md        — ЧИСТАЯ версия для человека: вопросы + ответы, без команд
  02-инструменты.md   — программная часть в читаемом виде (что запускалось, что вернуло)
  02-инструменты.json — то же машинно: полные аргументы и выводы, ключ = id шага
  03-размышления.md   — reasoning дословно, отдельно от ответов

Использование:
    python3 humanize_export.py <экспорт.json> [-o выходная_папка] [--title "Название"]

Скрипт идемпотентен: повторный запуск перезаписывает выходные файлы.
Ничего не отправляет в сеть и не требует зависимостей.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from typing import Any

# --------------------------------------------------------------------------- #
# Вспомогательное
# --------------------------------------------------------------------------- #

STUB_TOOLS = {"read_file", "write_file", "edit_file", "present_file"}

# Слова-маркеры сомнения в рассуждениях: по ним видно, где агент сам не был уверен.
HEDGES = ["maybe", "probably", "seems", "appears", "assume", "not sure", "unclear",
          "odd", "hmm", "wait", "actually", "suspicious", "only returns", "restricted"]


def hedges_in(text: str) -> list[str]:
    low = (text or "").lower()
    return sorted({h for h in HEDGES if h in low})


def output_kind(name: str, out: Any) -> str:
    """full — содержимое сохранено; stub — только метаданные; none — выхода нет."""
    if out is None:
        return "none"
    if name in STUB_TOOLS:
        return "stub"
    return "full"


TOOL_RU = {
    "tool-bash": "bash",
    "tool-read_file": "read_file",
    "tool-write_file": "write_file",
    "tool-edit_file": "edit_file",
    "tool-present_file": "present_file",
    "tool-web_search": "web_search",
    "tool-fetch_page": "fetch_page",
    "tool-bash_output": "bash",
}


def esc(s: str) -> str:
    """Экранирование для вложенных ``` блоков не нужно: используем ~~~."""
    return s.replace("\r\n", "\n")


def human_size(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def ts(ms: Any) -> str:
    if not isinstance(ms, (int, float)) or ms <= 0:
        return "—"
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def clip(text: str, limit: int) -> str:
    if limit and len(text) > limit:
        return text[:limit] + f"\n… [обрезано, всего {len(text)} символов]"
    return text


# --------------------------------------------------------------------------- #
# Разбор экспорта
# --------------------------------------------------------------------------- #

def split_steps(parts: list[dict]) -> list[list[dict]]:
    """Делит parts на шаги по маркеру step-start. Части до первого маркера — шаг 1."""
    steps: list[list[dict]] = []
    cur: list[dict] = []
    for p in parts:
        if p.get("type") == "step-start":
            if cur:
                steps.append(cur)
            cur = []
        else:
            cur.append(p)
    if cur:
        steps.append(cur)
    return steps or [[]]


def parse(path: str) -> dict:
    raw = open(path, "rb").read()
    data = json.loads(raw)
    agent = data.get("agent", {})
    messages_out = []

    for mi, msg in enumerate(agent.get("messages", [])):
        role = msg.get("role")
        md = msg.get("metadata", {}) or {}
        timing = md.get("timing", {}) or {}
        steps = []
        for si, parts in enumerate(split_steps(msg.get("parts", [])), start=1):
            step = {
                "id": f"M{mi}.S{si}",
                "index": si,
                "reasoning": None,
                "text": None,
                "tools": [],
                "other": [],
            }
            for p in parts:
                t = p.get("type", "")
                if t == "reasoning":
                    txt = p.get("text") or ""
                    step["reasoning"] = (step["reasoning"] or "") + txt
                elif t == "text":
                    step["text"] = (step["text"] or "") + (p.get("text") or "")
                elif t.startswith("tool-"):
                    out = p.get("output")
                    step["tools"].append(
                        {
                            "toolCallId": p.get("toolCallId"),
                            "type": t,
                            "name": TOOL_RU.get(t, t),
                            "state": p.get("state"),
                            "input": p.get("input"),
                            "output": out,
                        }
                    )
                else:
                    step["other"].append(t)
            steps.append(step)

        messages_out.append(
            {
                "index": mi,
                "id": msg.get("id"),
                "role": role,
                "startedAt": timing.get("startedAt"),
                "completedAt": timing.get("completedAt"),
                "steps": steps,
            }
        )

    return {
        "source": {
            "file": os.path.basename(path),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "exportedAt": data.get("exportedAt"),
            "conversationUrl": data.get("conversationUrl"),
            "recordType": data.get("recordType"),
            "warnings": data.get("warnings", []),
            "agentTitle": agent.get("title"),
            "productMode": agent.get("productMode"),
            "agentId": agent.get("id"),
        },
        "messages": messages_out,
    }


def stats(doc: dict) -> dict:
    s = {
        "messages": len(doc["messages"]),
        "userMessages": sum(1 for m in doc["messages"] if m["role"] == "user"),
        "assistantMessages": sum(1 for m in doc["messages"] if m["role"] == "assistant"),
        "steps": 0,
        "reasoningSteps": 0,
        "textSteps": 0,
        "toolCalls": 0,
        "toolsMissingOutput": 0,
        "reasoningChars": 0,
        "textChars": 0,
        "toolInputChars": 0,
        "toolOutputChars": 0,
        "hedgeSteps": [],
        "byTool": {},
        "outputKinds": {"full": 0, "stub": 0, "none": 0},
        "byToolKind": {},
        "durationMs": 0,
    }
    for m in doc["messages"]:
        if m["startedAt"] and m["completedAt"]:
            s["durationMs"] += m["completedAt"] - m["startedAt"]
        for st in m["steps"]:
            s["steps"] += 1
            if st["reasoning"]:
                hs = hedges_in(st["reasoning"])
                if hs and len(st["reasoning"]) > 200:
                    s["hedgeSteps"].append((st["id"], hs))
                s["reasoningSteps"] += 1
                s["reasoningChars"] += len(st["reasoning"])
            if st["text"]:
                s["textSteps"] += 1
                s["textChars"] += len(st["text"])
            for t in st["tools"]:
                s["toolCalls"] += 1
                s["byTool"][t["name"]] = s["byTool"].get(t["name"], 0) + 1
                s["toolInputChars"] += len(json.dumps(t["input"], ensure_ascii=False))
                kind = output_kind(t["name"], t["output"])
                s["outputKinds"][kind] += 1
                s["byToolKind"].setdefault(t["name"], {"full": 0, "stub": 0, "none": 0})[kind] += 1
                if t["output"] is None:
                    s["toolsMissingOutput"] += 1
                else:
                    s["toolOutputChars"] += len(json.dumps(t["output"], ensure_ascii=False))
    return s


def tidy(md: str) -> str:
    """Схлопывает пустые строки и склеивает разорванные таблицы."""
    out: list[str] = []
    i = 0
    lines = md.split("\n")
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            block = [line]
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if nxt.startswith("|"):
                    block.append(nxt)
                    j += 1
                elif nxt.strip() == "" and j + 1 < len(lines) and lines[j + 1].startswith("|"):
                    j += 1
                else:
                    break
            out.extend(block)
            i = j
            continue
        out.append(line)
        i += 1
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def anchor(step_id: str) -> str:
    return '<a id="%s"></a>' % step_id.replace(".", "-").lower()


def link_steps(a: str, b: str) -> str:
    """Короткая человеческая подпись к шагу."""
    return f"`{a}`"


# --------------------------------------------------------------------------- #
# Слой 1: чистая беседа
# --------------------------------------------------------------------------- #

def render_dialog(doc: dict, s: dict, title: str) -> str:
    o = [f"# {title} — читаемая беседа\n"]
    o.append(
        "> Это **чистая версия для человека**: только ваши вопросы и ответы ассистента,\n"
        "> без команд, путей и технических простыней.\n"
        "> Программная часть — в [`02-инструменты.md`](02-инструменты.md), "
        "ход мыслей — в [`03-размышления.md`](03-размышления.md).\n"
        "> Карта всех слоёв — в [`00-индекс.md`](00-индекс.md).\n"
    )
    o.append(
        f"**В разговоре:** реплик пользователя — {s['userMessages']}, ответов ассистента — "
        f"{s['assistantMessages']}, вызовов инструментов — {s['toolCalls']}, шагов — {s['steps']}.\n"
    )
    o.append("\n---\n")

    turn = 0
    for m in doc["messages"]:
        if m["role"] == "user":
            turn += 1
            o.append(f"\n## {turn}. Вопрос\n")
            for st in m["steps"]:
                if st["text"]:
                    o.append(st["text"].strip() + "\n")
        else:
            o.append(f"\n## {turn}. Ответ\n")
            if m["startedAt"]:
                o.append(f"*{ts(m['startedAt'])} → {ts(m['completedAt'])}*\n")
            for st in m["steps"]:
                act = []
                if st["tools"]:
                    counts: dict[str, int] = {}
                    for t in st["tools"]:
                        counts[t["name"]] = counts.get(t["name"], 0) + 1
                    act.append(
                        ", ".join(f"{n} ×{c}" if c > 1 else n for n, c in counts.items())
                    )
                if st["text"]:
                    o.append(st["text"].strip() + "\n")
                if act:
                    if s["reasoningSteps"] > 0:
                        reflink = (
                            f"[размышления](03-размышления.md#{st['id'].replace('.', '-').lower()})"
                        )
                    else:
                        reflink = "размышления не сохранились в экспорте"
                    o.append(
                        f"<sub>↳ шаг "
                        f"[`{st['id']}`](02-инструменты.md#{st['id'].replace('.', '-').lower()})"
                        f" · {act[0]} · {reflink}</sub>\n"
                    )
            o.append("\n---\n")
    return "\n".join(o)


# --------------------------------------------------------------------------- #
# Слой 2: инструменты
# --------------------------------------------------------------------------- #

def render_tools_md(doc: dict, s: dict, title: str, out_limit: int) -> str:
    o = [f"# {title} — программная часть\n"]
    o.append(
        "> Всё, что агент **запускал**: команды, пути, аргументы, вывод, коды возврата.\n"
        "> Это слой для машинной обработки и для проверки фактов; человеку его читать не обязательно.\n"
        "> Полные данные без обрезки — в [`02-инструменты.json`](02-инструменты.json).\n"
        "> Связь с беседой: тот же якорь `M№.S№` — [`01-беседа.md`](01-беседа.md).\n"
    )
    o.append(
        f"\n**Всего вызовов: {s['toolCalls']}** · "
        + " · ".join(f"{k} ×{v}" for k, v in sorted(s["byTool"].items(), key=lambda x: -x[1]))
        + "\n"
    )
    o.append("\n## Что в выгрузке сохранилось, а что нет\n\n")
    o.append("| Инструмент | Полный вывод | Только метаданные | Выхода нет |\n|---|---|---|---|\n")
    for name, kinds in sorted(s["byToolKind"].items(), key=lambda x: -sum(x[1].values())):
        o.append(f"| `{name}` | {kinds['full']} | {kinds['stub']} | {kinds['none']} |\n")
    if s["outputKinds"]["stub"]:
        o.append(
            "\n> «Только метаданные» — у этих вызовов сохранён факт выполнения "
            "(статус, размер, хеш), но **не содержимое**. Для `read_file` это значит, что "
            "прочитанный текст в экспорте отсутствует и восстановить его нельзя.\n"
        )
    if s["toolsMissingOutput"]:
        o.append(
            f"\n> ⚠️ У {s['toolsMissingOutput']} вызовов выход не сохранён в экспорте "
            "(`output: null`). Это не «пустой результат», а потеря данных при выгрузке — "
            "такие места нельзя считать проверенными.\n"
        )
    o.append("\n---\n")

    turn = 0
    for m in doc["messages"]:
        if m["role"] == "user":
            turn += 1
            continue
        o.append(f"\n## Ответ {turn}: шаги\n")
        for st in m["steps"]:
            tools = st["tools"]
            if not tools:
                continue
            o.append(anchor(st["id"]))
            o.append(f"### {st['id']}\n")
            for i, t in enumerate(tools, start=1):
                o.append(f"**{st['id']}.t{i} — `{t['name']}`**\n")
                o.append("~~~json\n" + json.dumps(t["input"], ensure_ascii=False, indent=2) + "\n~~~\n")
                out = t["output"]
                if out is None:
                    o.append("_выход не сохранён в экспорте_\n")
                elif isinstance(out, dict):
                    if "stdout" in out:
                        code = out.get("exit_code")
                        dur = out.get("duration_ms")
                        meta = f"exit {code}" + (f", {dur} мс" if dur is not None else "")
                        o.append(f"`{meta}`\n")
                        body = (out.get("stdout") or "").strip()
                        err = (out.get("stderr") or "").strip()
                        if body:
                            o.append("~~~\n" + clip(esc(body), out_limit) + "\n~~~\n")
                        if err:
                            o.append("_stderr:_\n~~~\n" + clip(esc(err), out_limit) + "\n~~~\n")
                        if not body and not err:
                            o.append("_пустой вывод_\n")
                    else:
                        o.append("~~~json\n" + clip(json.dumps(out, ensure_ascii=False, indent=2), out_limit) + "\n~~~\n")
                else:
                    o.append("~~~\n" + clip(str(out), out_limit) + "\n~~~\n")
    return "\n".join(o)


# --------------------------------------------------------------------------- #
# Слой 3: размышления
# --------------------------------------------------------------------------- #

def render_reasoning(doc: dict, s: dict, title: str) -> str:
    o = [f"# {title} — размышления (reasoning)\n"]
    o.append(
        "> Дословный внутренний монолог ассистента, вырезанный из общего потока.\n"
        "> **Читать по желанию.** Здесь видно, *почему* агент поступил так, а не иначе,\n"
        "> и что он заметил, но не сказал вслух.\n"
        "> Ответы — в [`01-беседа.md`](01-беседа.md), действия — в [`02-инструменты.md`](02-инструменты.md).\n"
    )
    o.append(f"\n**Блоков размышлений: {s['reasoningSteps']}** · {human_size(s['reasoningChars'])} символов\n")
    if s["reasoningSteps"] == 0:
        o.append(
            "\n> ⚠️ Ни одного блока размышлений не сохранилось. Это ограничение самой выгрузки"
            " (в её предупреждениях — см. «Источник» в `00-индекс.md` — это написано прямо),"
            " а не потеря при разборке: слой пуст потому, что пуст в источнике.\n"
        )
    o.append("\n---\n")
    turn = 0
    for m in doc["messages"]:
        if m["role"] == "user":
            turn += 1
            continue
        o.append(f"\n## Ответ {turn}\n")
        for st in m["steps"]:
            if not st["reasoning"]:
                continue
            o.append(anchor(st["id"]))
            o.append(f"### {st['id']}\n")
            o.append(st["reasoning"].strip() + "\n")
    return "\n".join(o)


# --------------------------------------------------------------------------- #
# Индекс
# --------------------------------------------------------------------------- #

def render_index(
    doc: dict,
    s: dict,
    title: str,
    files: list[tuple[str, str, int]],
    script: str = "humanize_export.py",
) -> str:
    src = doc["source"]
    o = [f"# {title} — карта разбора\n"]
    o.append(
        "Один и тот же разговор, разложенный на три слоя. Слои **разделены, но связаны**:\n"
        "у каждого шага один и тот же идентификатор `M{номер сообщения}.S{номер шага}`,\n"
        "который работает как якорь и как ссылка между всеми файлами.\n"
    )
    rows = [
        ("Смысл", "01-беседа.md", "человеку", "вопросы и ответы подряд, без команд и путей"),
        ("Проверка", "02-инструменты.md", "человеку и ИИ", "что запускалось и что вернулось, с кодами возврата"),
        ("Данные", "02-инструменты.json", "машине", "полные аргументы и выводы, ключ — id шага"),
        ("Логика", "03-размышления.md", "по желанию", "внутренние рассуждения дословно"),
        ("Карта", "00-индекс.md", "всем", "этот файл: статистика, связи, где агент сомневался"),
    ]
    o.append("\n| Слой | Файл | Для кого | Что внутри |\n|---|---|---|---|\n")
    for purpose, name, whom, what in rows:
        o.append(f"| {purpose} | [`{name}`]({name}) | {whom} | {what} |\n")
    o.append("\n## Как читать\n")
    o.append(
        "1. **Нужен смысл** → `01-беседа.md`. Вопросы и ответы подряд, ничего лишнего.\n"
        "2. **Нужно проверить факт** (что именно вернул поиск или команда) → `02-инструменты.md`, "
        "переход по якорю из подписи `↳ шаг M1.S4`.\n"
        "3. **Нужно понять логику решения** → `03-размышления.md` по тому же якорю.\n"
        "4. **Нужно обработать программно** → `02-инструменты.json`: полные аргументы и выводы, "
        "ключ — id шага.\n"
    )
    o.append("\n## Статистика разговора\n")
    o.append(
        f"| Показатель | Значение |\n|---|---|\n"
        f"| Реплик пользователя | {s['userMessages']} |\n"
        f"| Ответов ассистента | {s['assistantMessages']} |\n"
        f"| Шагов всего | {s['steps']} |\n"
        f"| Вызовов инструментов | {s['toolCalls']} |\n"
        f"| Из них без сохранённого вывода | {s['toolsMissingOutput']} |\n"
        f"| Из них только с метаданными | {s['outputKinds']['stub']} |\n"
        f"| Блоков размышлений | {s['reasoningSteps']} |\n"
        f"| Символов размышлений | {human_size(s['reasoningChars'])} |\n"
        f"| Символов чистых ответов | {human_size(s['textChars'])} |\n"
        f"| Символов в аргументах команд | {human_size(s['toolInputChars'])} |\n"
        f"| Символов в выводе команд | {human_size(s['toolOutputChars'])} |\n"
        f"| Длительность работы | {s['durationMs'] / 1000:.0f} с |\n"
    )
    if s["reasoningSteps"] == 0:
        o.append(
            "\n> ⚠️ Reasoning в этом экспорте пуст: экспортер прямо пишет об этом в предупреждениях ниже. "
            "Слой `03-размышления.md` — только шапка; отсутствие текста там — не потеря данных.\n"
        )
    if s["byTool"]:
        o.append("\n## Чем работал\n")
        o.append("| Инструмент | Вызовов |\n|---|---|\n")
        for k, v in sorted(s["byTool"].items(), key=lambda x: -x[1]):
            o.append(f"| `{k}` | {v} |\n")
    if s["hedgeSteps"]:
        o.append("\n## Где агент сомневался\n")
        o.append(
            "Шаги, в рассуждениях которых встречаются маркеры неуверенности. "
            "Именно здесь чаще всего и оказываются ошибки — стоит проверять в первую очередь.\n\n"
        )
        o.append("| Шаг | Маркеры | Размышления |\n|---|---|---|\n")
        for sid, hs in s["hedgeSteps"]:
            a = sid.replace(".", "-").lower()
            o.append(f"| [`{sid}`](03-размышления.md#{a}) | {', '.join(hs)} | [инструменты](02-инструменты.md#{a}) |\n")

    o.append("\n## Источник\n")
    o.append(
        f"- файл: `{src['file']}` ({human_size(src['bytes'])} байт)\n"
        f"- sha256: `{src['sha256']}`\n"
        f"- выгружен: {src['exportedAt']}\n"
        f"- разговор: {src['conversationUrl']}\n"
        f"- режим: {src['productMode']}, тип записи: {src['recordType']}\n"
    )
    if src.get("warnings"):
        o.append("\n**Предупреждения самой выгрузки:**\n")
        for w in src["warnings"]:
            o.append(f"- {w}\n")
    o.append("\n## Как пересобрать\n")
    o.append(
        f"```bash\npython3 {script} <экспорт.json> -o . --title \"Название разговора\"\n```\n"
        "Скрипт не требует зависимостей и ничего не отправляет в сеть; "
        "на выходе те же четыре файла + JSON.\n"
    )
    return "\n".join(o)


# --------------------------------------------------------------------------- #

def script_hint(out_dir: str) -> str:
    """Путь к этому скрипту относительно выходной папки — чтобы команда «как
    пересобрать» работала из папки разговора. Если относительный путь уводит
    слишком далеко (генерация во временную папку), печатается просто имя файла."""
    rel = os.path.relpath(os.path.abspath(__file__), os.path.abspath(out_dir))
    parts = rel.split(os.sep)
    if parts.count("..") > 2 or not os.path.isfile(os.path.join(out_dir, rel)):
        return os.path.basename(__file__)
    return rel.replace(os.sep, "/")


def main() -> int:
    ap = argparse.ArgumentParser(description="Разложить экспорт Arena Agent на читаемые слои")
    ap.add_argument("path")
    ap.add_argument("-o", "--out", default=".")
    ap.add_argument("--title", default=None)
    ap.add_argument("--out-limit", type=int, default=4000, help="обрезка вывода команд в md, 0 = без обрезки")
    args = ap.parse_args()

    doc = parse(args.path)
    s = stats(doc)
    title = args.title or (doc["source"]["agentTitle"] or "Разговор Arena Agent").strip()
    title = re.sub(r"\s+", " ", title)[:90]

    os.makedirs(args.out, exist_ok=True)

    files = [
        ("00-индекс.md", "Карта", 0),
        ("01-беседа.md", "Человеку", 0),
        ("02-инструменты.md", "Программно", 0),
        ("03-размышления.md", "По желанию", 0),
        ("02-инструменты.json", "Машине", 0),
    ]

    content = {
        "00-индекс.md": render_index(doc, s, title, files, script_hint(args.out)),
        "01-беседа.md": render_dialog(doc, s, title),
        "02-инструменты.md": render_tools_md(doc, s, title, args.out_limit),
        "03-размышления.md": render_reasoning(doc, s, title),
        "02-инструменты.json": json.dumps(doc, ensure_ascii=False, indent=2),
    }

    for name, body in content.items():
        if name.endswith(".md"):
            body = tidy(body)
        path = os.path.join(args.out, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body if body.endswith("\n") else body + "\n")

    print(f"готово: {args.out}")
    for name in content:
        size = os.path.getsize(os.path.join(args.out, name))
        print(f"  {name:24} {human_size(size):>10} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
