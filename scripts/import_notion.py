#!/usr/bin/env python3
"""Convert the Notion "Java Interview Laps — Chamkin" chapter pages into attempt records.

Usage: python3 scripts/import_notion.py sources/notion/*.md

Writes app/seed/notion-lap1.json, which the app imports into its database
(Data -> Import Notion history). Every field of every lap entry is kept:
answer (word for word), score, Wrong, Missing, Repo answer, Senior extra,
follow-ups and dated reviews. Anything the parser does not recognise is kept
under "extra" and reported, so nothing is dropped silently.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "seed" / "notion-lap1.json"
LEVELS = {"not there yet", "Junior", "Junior+", "Middle", "Middle+", "Senior"}
FIELDS = {"Question": "question", "My answer": "answer", "Level": "level", "Wrong": "wrong",
          "Missing": "missing", "Repo answer": "repo", "Senior extra": "senior",
          "Follow-ups": "followUps", "Reviews": "reviews"}
LABEL_RE = re.compile(r"^<b>([A-Za-z][A-Za-z /-]*):</b>\s?(.*)$")
DATE_RE = re.compile(r'<date start="(\d{4}-\d{2}-\d{2})"\s*/>')


def inline(s: str) -> str:
    """Notion HTML-ish inline markup -> Markdown."""
    s = DATE_RE.sub(r"\1", s)
    s = re.sub(r"<code>(.*?)</code>", lambda m: "`" + html.unescape(m.group(1)) + "`", s)
    s = re.sub(r"</b><b>", "", s)
    s = re.sub(r"<b>(.*?)</b>", r"**\1**", s)
    s = re.sub(r"<i>(.*?)</i>", r"*\1*", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = s.replace("\\<", "<").replace("\\>", ">")
    # entities outside code spans
    parts = re.split(r"(`[^`]*`)", s)
    return "".join(p if p.startswith("`") else html.unescape(p) for p in parts)


def normalize_blocks(text: str) -> str:
    """<quote>…</quote> -> '> ' lines, <ul><li>…</li></ul> -> '- ' items, drop <p />."""
    def quote(m):
        body = [l for l in m.group(1).split("\n") if l.strip() not in ("<p />", "")]
        out = []
        for l in body:
            for part in re.split(r"<br\s*/?>", l):
                out.append("> " + part)
        return "\n".join(out)
    text = re.sub(r"<quote>\n(.*?)\n</quote>", quote, text, flags=re.S)

    def ul(m):
        items = re.findall(r"<li>\n?(.*?)\n?</li>", m.group(1), flags=re.S)
        out = []
        for it in items:
            lines = [l for l in it.split("\n") if l.strip() not in ("<p />", "")]
            out.append("- " + "\n  ".join(lines))
        return "\n".join(out)
    return re.sub(r"<ul>\n(.*?)\n</ul>", ul, text, flags=re.S)


def split_items(lines):
    """Top-level '- ' list items (with their continuation lines) -> list of Markdown strings."""
    items, cur, in_fence = [], None, False
    for l in lines:
        if l.strip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and l.startswith("- "):
            if cur is not None:
                items.append(cur)
            cur = [l[2:]]
        elif cur is not None:
            cur.append(l[2:] if l.startswith("  ") else l)
        elif l.strip():
            cur = [l]
    if cur is not None:
        items.append(cur)
    return [inline("\n".join(i).strip()) for i in items if "\n".join(i).strip()]


def parse_entry(qid, title, lines, chapter, problems):
    question, attempts, cur, field, buf = [], [], None, None, []

    def flush():
        nonlocal field, buf
        if field is None:
            return
        target = cur if cur is not None else None
        key = FIELDS.get(field)
        rest, body = buf[0], buf[1:]
        if field == "Question":
            question.extend([rest] + body)
        elif target is None:
            problems.append(f"{qid}: field {field} outside a lap")
        elif key == "answer":
            ans = [l[2:] if l.startswith("> ") else ("" if l == ">" else None) for l in body]
            target["answer"] = inline("\n".join(a for a in ans if a is not None).strip())
            notes = [l for l in body if not l.startswith(">") and l.strip()]
            if rest.strip():
                notes.insert(0, rest)
            if notes:
                target["answerNote"] = inline("\n".join(notes).strip())
        elif key == "level":
            m = re.match(r"^(\d+)/10 \((.+?)\)\.?\s*(.*)$", rest.strip())
            if not m or m.group(2) not in LEVELS:
                problems.append(f"{qid}: unexpected Level line: {rest!r}")
                target["summary"] = inline(rest)
            else:
                target["score"] = int(m.group(1))
                target["level"] = m.group(2)
                target["summary"] = inline((m.group(3) + "\n" + "\n".join(body)).strip())
        elif key in ("wrong", "missing", "repo", "senior"):
            items = split_items(body)
            if rest.strip() and rest.strip().lower().rstrip(".") != "none":
                items.insert(0, inline(rest.strip()))
            target[key] = items
        elif key == "followUps":
            fu = {}
            for i, it in enumerate(split_items(body), 1):
                m = re.match(r"^\[( |x)\]\s*(.*)$", it, flags=re.S)
                fu[f"f{i}"] = {"text": (m.group(2) if m else it).strip(), "done": bool(m and m.group(1) == "x")}
            target["followUps"] = fu
        elif key == "reviews":
            rv = {}
            for i, it in enumerate(split_items(body), 1):
                m = re.match(r"^(\d{4}-\d{2}-\d{2})\s*(.*)$", it, flags=re.S)
                date, text = (m.group(1), m.group(2)) if m else ("", it)
                sc = re.search(r"\b(\d+)/10\b", text)
                key_ = f"r{date.replace('-', '')}n{i:02d}"
                rv[key_] = {"date": date, "text": text.strip(), "source": "notion"}
                if sc:
                    rv[key_]["score"] = int(sc.group(1))
            target["reviews"] = rv
        else:
            target.setdefault("extra", {})[field] = inline("\n".join([rest] + body).strip())
            problems.append(f"{qid}: unknown field {field!r} kept under extra")
        field, buf = None, []

    for line in lines:
        m = re.match(r"^### Lap (\d+)\s*—\s*(.*)$", line)
        if m:
            flush()
            d = DATE_RE.search(m.group(2))
            cur = {"qid": qid, "chapter": chapter, "lap": int(m.group(1)), "date": d.group(1) if d else "",
                   "title": title, "wrong": [], "missing": [], "repo": [], "senior": [],
                   "followUps": {}, "reviews": {}, "source": "notion"}
            attempts.append(cur)
            continue
        m = LABEL_RE.match(line)
        if m and m.group(1) in FIELDS:
            flush()
            field, buf = m.group(1), [m.group(2)]
            continue
        if field is not None:
            buf.append(line)
        elif line.strip():
            if cur is None:
                question.append(line)
            else:
                cur.setdefault("extra", {}).setdefault("text", "")
                cur["extra"]["text"] += line + "\n"
                problems.append(f"{qid}: loose line kept under extra: {line[:60]!r}")
    flush()
    q = inline("\n".join(question).strip())
    for a in attempts:
        a["question"] = q
        for k in ("answerNote", "summary"):
            if k in a and not a[k]:
                del a[k]
        if "score" not in a or not a.get("answer"):
            problems.append(f"{qid}: lap {a['lap']} has no score or no answer")
    return attempts


def parse_page(path: Path, problems):
    text = normalize_blocks(path.read_text(encoding="utf-8"))
    chapter = int(re.match(r"ch(\d+)", path.name).group(1))
    attempts, notes = [], []
    blocks = re.split(r"^(?=## )", text, flags=re.M)
    for block in blocks:
        lines = block.split("\n")
        m = re.match(r"^## (\d+)\.(\d+) (.*)$", lines[0])
        if not m:
            if lines[0].startswith("## "):
                notes.append(inline("\n".join(lines).replace("## ", "", 1).strip()))
            continue
        if int(m.group(1)) != chapter:
            problems.append(f"{lines[0]}: chapter mismatch")
        qid = f"{m.group(1)}.{m.group(2)}"
        body = lines[1:]
        # the entry ends at a '---' line; whatever follows it is a chapter note
        try:
            cut = max(i for i, l in enumerate(body) if l.strip() == "---")
            tail = "\n".join(body[cut + 1:]).strip()
            body = body[:cut]
            if tail:
                notes.append(inline(re.sub(r"^> ?", "", tail, flags=re.M)))
        except ValueError:
            pass
        attempts += parse_entry(qid, inline(m.group(3)), body, chapter, problems)
    return chapter, attempts, notes


def main():
    paths = [Path(p) for p in sys.argv[1:]] or sorted((ROOT / "sources" / "notion").glob("ch*.md"))
    problems, all_attempts, chapters = [], [], {}
    for p in paths:
        ch, atts, notes = parse_page(p, problems)
        all_attempts += atts
        chapters[str(ch)] = {"notes": notes, "count": len(atts)}
    ids = [(a["qid"], a["lap"]) for a in all_attempts]
    if len(ids) != len(set(ids)):
        problems.append("duplicate (question, lap) pairs")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "format": "interview-laps/1",
        "source": "Notion: Java Interview Laps — Chamkin (chapter pages exported 2026-12-03)",
        "attempts": all_attempts, "chapters": chapters,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(all_attempts)} attempts written to {OUT.relative_to(ROOT)}")
    for p in problems:
        print("problem:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
