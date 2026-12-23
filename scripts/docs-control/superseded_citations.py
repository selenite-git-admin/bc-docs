"""RL-88: chapter sentences that cite a superseded ADR without its successor. A flag, never a refusal.

A chapter is a markdown file under docs/ outside the history folders (docs/archive, docs/evidence) and the governance
records (docs/governance: ADRs, errata, rules). An ADR is superseded when another ADR names it in `supersedes`, or it
carries `superseded_by`; its successors are those uids. A citation is current unless the same sentence also names a
successor uid. A sentence ends at . ! or ? before a capital, bracket or backtick; a blank line, list item, table row or
heading also ends it. Fenced code blocks and frontmatter are not read.
"""
from __future__ import annotations

import re

NOT_CHAPTERS = ("docs/archive/", "docs/evidence/", "docs/governance/")
UID_RE = re.compile(r"\bDEC-[0-9a-f]{6}\b")
BLOCK_START_RE = re.compile(r"^\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s|\||>)")
SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[*`A-Z])")


def is_chapter(name: str) -> bool:
    return name.startswith("docs/") and not name.startswith(NOT_CHAPTERS)


def successors(adrs: list[dict]) -> dict[str, set[str]]:
    """Map each superseded uid to the uids of the ADRs that supersede it."""
    found: dict[str, set[str]] = {}

    def values(rec: dict, key: str) -> list[str]:
        v = rec.get(key) or []
        return UID_RE.findall(" ".join(v) if isinstance(v, list) else v)

    for rec in adrs:
        uid = rec.get("uid")
        if not uid or rec.get("_quarantine"):
            continue
        for target in values(rec, "supersedes") + values(rec, "supersedes_ref"):
            found.setdefault(target, set()).add(uid)
        for successor in values(rec, "superseded_by"):
            found.setdefault(uid, set()).add(successor)
    for uid, after in found.items():
        after.discard(uid)
    return {uid: after for uid, after in found.items() if after}


def blocks(text: str):
    """Yield each prose block as a list of (line number, line)."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
    block: list[tuple[int, str]] = []
    fence = ""
    for number, line in enumerate(lines[start:], start + 1):
        mark = line.lstrip()[:3]
        if fence or mark in ("```", "~~~"):
            fence = "" if fence and mark == fence else fence or mark
            line = ""
        if block and (not line.strip() or BLOCK_START_RE.match(line)):
            yield block
            block = []
        if line.strip():
            block.append((number, line.strip()))
            if line.lstrip().startswith(("#", "|")):
                yield block
                block = []
    if block:
        yield block


def sentences(block: list[tuple[int, str]]):
    """Yield (line number of the sentence's start, sentence) for one block."""
    text = " ".join(line for _, line in block)
    starts, offset = [], 0
    for number, line in block:
        starts.append((offset, number))
        offset += len(line) + 1
    at = 0
    for piece in SENTENCE_END_RE.split(text):
        at = text.index(piece, at)
        yield next(n for o, n in reversed(starts) if o <= at), piece
        at += len(piece)


def stale_citations(documents: dict[str, str], adrs: list[dict]) -> list[tuple[str, int, str, list[str]]]:
    """(chapter, line, superseded uid, successor uids) for each sentence that cites one without any successor."""
    after = successors(adrs)
    flags = []
    for name in sorted(filter(is_chapter, documents)):
        for block in blocks(documents[name]):
            for number, sentence in sentences(block):
                named = set(UID_RE.findall(sentence))
                flags.extend(
                    (name, number, uid, sorted(after[uid]))
                    for uid in sorted(named) if uid in after and not after[uid] & named
                )
    return flags


def describe(flag: tuple[str, int, str, list[str]]) -> str:
    name, number, uid, after = flag
    return f"{name}:{number} cites {uid} without its successor {', '.join(after)}"
