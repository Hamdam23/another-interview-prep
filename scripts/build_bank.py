#!/usr/bin/env python3
"""Build the question bank for the app from the chamkin repo.

Usage: python3 scripts/build_bank.py /path/to/java-interview-questions-chamkin

Writes app/bank/index.json (chapters + question list) and app/bank/chNN.json
(one file per chapter: each question's Russian body, English title, prev/next ids).
Question id = "<chapter>.<number in the repo>", e.g. "1.12" — the same ids the
Notion laps used.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "bank"
SOURCES = ROOT / "sources"
REPO_URL = "https://github.com/Hamdam23/java-interview-questions-chamkin/blob/main/"

CHAPTERS = [  # order, file, English title
    (1, "oop-and-core.md", "OOP & Java Core"),
    (2, "collections.md", "Collections"),
    (3, "jvm-and-memory.md", "JVM & Memory"),
    (4, "io-and-networking.md", "I/O & Networking"),
    (5, "multithreading.md", "Multithreading & Concurrency"),
    (6, "databases-and-sql.md", "SQL, Transactions & JPA"),
    (7, "spring-framework.md", "Spring & Spring Boot"),
    (8, "testing.md", "Testing"),
    (9, "application-security.md", "Application Security"),
    (10, "kafka.md", "Apache Kafka"),
    (11, "microservices.md", "Microservices & API"),
    (12, "system-design-and-patterns.md", "Design & Patterns"),
    (13, "dev-tools-and-processes.md", "Dev Tools & Processes"),
    (14, "livecoding-algorithms.md", "Algorithms & Live coding"),
    (15, "code-review.md", "Code Review: basics"),
    (16, "review/concurrency-and-data.md", "Review: Concurrency & Data"),
    (17, "review/web-and-integration.md", "Review: Web, Integration & Security"),
    (18, "reasoning-questions.md", "Reasoning Questions"),
    (19, "behavioral-questions.md", "Experience & Teamwork"),
]

Q_RE = re.compile(r"^### (\d+)\.\s+(.*\S)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def gh_anchor(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def load_tsv(path: Path, cols: int):
    rows = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = line.split("\t")
                if len(parts) != cols:
                    sys.exit(f"{path.name}: expected {cols} tab-separated columns: {line!r}")
                rows.append([p.strip() for p in parts])
    return rows


def readme_meta(repo: Path):
    """Russian chapter titles and question counts from the README table."""
    meta = {}
    for line in (repo / "README.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*\[(.+?)\]\((.+?)\)\s*\|\s*(\d+)\s*\|", line)
        if m:
            meta[m.group(3)] = (m.group(2), int(m.group(4)))
    return meta


def clean_body(lines):
    text = "\n".join(lines)
    text = re.sub(r'^<a id="[^"]*"></a>\s*$', "", text, flags=re.M)
    # <details><summary>X</summary> ... </details>  ->  :::details X ... :::
    text = re.sub(r"^<details>\s*\n\s*<summary>(.*?)</summary>\s*$", r":::details \1", text, flags=re.M)
    text = re.sub(r"^</details>\s*$", ":::", text, flags=re.M)
    text = text.strip()
    text = re.sub(r"(\n\s*---\s*)+$", "", text).strip()  # trailing separator
    return text


def parse_chapter(path: Path):
    sections, questions = [], []
    cur = None
    in_fence = skip = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip("\n")
        if not in_fence:
            if "<!-- toc:start -->" in line or "<!-- learning-nav:start -->" in line:
                skip = True
            if skip:
                if "<!-- toc:end -->" in line or "<!-- learning-nav:end -->" in line:
                    skip = False
                continue
            if line.startswith("## "):
                if cur:
                    questions.append(cur); cur = None
                if line[3:].strip() != "Оглавление":
                    sections.append(line[3:].strip())
                continue
            m = Q_RE.match(line)
            if m:
                if cur:
                    questions.append(cur)
                cur = {"num": int(m.group(1)), "titleRu": m.group(2), "section": len(sections) - 1, "lines": []}
                continue
            if line.startswith("[← ") and "README.md" in line:
                continue
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if cur is not None:
            cur["lines"].append(line)
    if cur:
        questions.append(cur)
    if in_fence:
        sys.exit(f"{path}: unbalanced code fence")
    return sections, questions


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    repo = Path(sys.argv[1])
    meta = readme_meta(repo)
    titles_en = {r[0]: r[1] for r in load_tsv(SOURCES / "titles-en.tsv", 2)}
    sections_en = {(int(r[0]), r[1]): r[2] for r in load_tsv(SOURCES / "sections-en.tsv", 3)}

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("ch*.json"):
        old.unlink()

    index = {"source": "https://github.com/Hamdam23/java-interview-questions-chamkin", "chapters": []}
    total, gorder, missing_titles = 0, 0, 0
    for n, file, title_en in CHAPTERS:
        title_ru, expected = meta[file]
        sections, qs = parse_chapter(repo / file)
        if len(qs) != expected:
            sys.exit(f"{file}: parsed {len(qs)} questions, README says {expected}")
        sec_out = [{"ru": s, "en": sections_en.get((n, s), "")} for s in sections]
        ids = [f"{n}.{q['num']}" for q in qs]
        if len(set(ids)) != len(ids):
            sys.exit(f"{file}: duplicate question numbers")
        items, bodies = [], {}
        for i, q in enumerate(qs):
            gorder += 1
            qid = ids[i]
            t_en = titles_en.get(qid, "")
            missing_titles += not t_en
            body = clean_body(q["lines"])
            doc = {
                "id": qid, "chapter": n, "num": q["num"], "pos": i + 1, "order": gorder,
                "section": sec_out[q["section"]] if q["section"] >= 0 else None,
                "titleEn": t_en, "titleRu": q["titleRu"],
                "prevId": ids[i - 1] if i else None,
                "nextId": ids[i + 1] if i + 1 < len(ids) else None,
                "source": REPO_URL + file + "#" + gh_anchor(f"{q['num']}. {q['titleRu']}"),
                "bodyRu": body,
            }
            bodies[qid] = doc
            items.append({"id": qid, "en": t_en, "ru": q["titleRu"], "s": q["section"]})
        index["chapters"].append({
            "n": n, "file": file, "titleEn": title_en, "titleRu": title_ru,
            "count": len(qs), "sections": sec_out, "questions": items,
        })
        chapter_doc = {"chapter": n, "file": file, "questions": bodies}
        (OUT / f"ch{n:02d}.json").write_text(json.dumps(chapter_doc, ensure_ascii=False, indent=1), encoding="utf-8")
        total += len(qs)
    if total != 594:
        print(f"warning: {total} questions (expected 594)")
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{total} questions in {len(CHAPTERS)} chapters; {missing_titles} without an English title")


if __name__ == "__main__":
    main()
