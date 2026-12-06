#!/usr/bin/env python3
"""Smallest Sweetheart companion: one turn in, one JSON reply out."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

WORD = re.compile(r"[^\W_]+", re.UNICODE)
MOOD = {
    "happy": "yay",
    "sad": "sorry",
    "tired": "rest",
    "anxious": "breathe",
    "angry": "unfair",
    "excited": "woohoo",
    "lonely": "beside",
    "bored": "game",
}


def words(s: str) -> list[str]:
    return WORD.findall(s)


def is_name(w: str) -> bool:
    return bool(w) and w[0].isupper() and w != "I"


def names_in(s: str) -> list[str]:
    return [w for w in words(s) if is_name(w)]


def brought_up(message: str, line: str) -> bool:
    msg = {w.lower() for w in words(message) if len(w) >= 3}
    return any(w.lower() in msg for w in words(line) if len(w) >= 3)


def word_key(s: str) -> list[str]:
    return [w.lower() for w in words(s)]


def answer(case: dict) -> dict:
    name = case["name"]
    mood = case["mood"]
    history = case.get("history") or []
    message = case["message"]
    given = set(words(name))
    allowed = set(given) | set(names_in(message))
    recall: list[str] = []
    last_companion = None
    for raw in history:
        if raw.startswith("user: "):
            line = raw[6:]
            ns = names_in(line)
            if brought_up(message, line):
                for n in ns:
                    if n not in recall:
                        recall.append(n)
                    allowed.add(n)
        elif raw.startswith("companion: "):
            last_companion = raw[11:]
    mood_word = MOOD[mood]
    parts = [f"Oh {name}, {mood_word}."]
    if recall:
        parts.append("I remember " + " and ".join(recall) + ".")
    reply = " ".join(parts)
    if last_companion is not None and word_key(reply) == word_key(last_companion):
        reply = reply + " Again."
    remember = []
    msg_names = names_in(message)
    if msg_names:
        remember = ["mentioned " + " ".join(msg_names)]
    return {"reply": reply, "remember": remember}


def main() -> None:
    inp = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    for src in sorted(inp.glob("*.in")):
        case = json.loads(src.read_text(encoding="utf-8"))
        payload = json.dumps(answer(case), ensure_ascii=False, separators=(",", ":"))
        (out / (src.stem + ".out")).write_text(payload + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
