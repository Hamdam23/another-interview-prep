# Interview Laps: running the Java interview prep from chat

The user works through Sergey Chamkin's Java interview questions
([java-interview-questions-chamkin](https://github.com/Hamdam23/java-interview-questions-chamkin), 594 questions in 19 chapters) in laps.
Claude asks one question at a time in chat. The user answers, often by voice typing. Claude grades the answer and stores it.
Every answer is kept: the first one, each re-ask, and each later lap.

Answers live in the Interview Laps database on this server, `data/laps.db`. Read and write it with `./laps` from this folder.
The **Interview Laps** page shows progress and runs review sessions. Its address is `LAPS_URL` in `data/laps.env`, and it updates live when `./laps` writes.
Setting the server up is in [DEPLOY.md](DEPLOY.md).

## The laps command

| Command | What it prints |
|---|---|
| `./laps status` | The lap, the chapter, and each chapter's status and next question. |
| `./laps chapter N` | Chapter N in file order: each attempt's score, number of mistakes, open follow-ups and last re-ask date. |
| `./laps bank QID` | The bank entry: `titleEn`, `titleRu`, `section`, `bodyRu` (the reference answer, in Russian), `prevId`, `nextId`. |
| `./laps get PATH` | One document with its `version`. |
| `./laps list COLLECTION` | A collection's documents. `--where chapter=2` filters, `--fields qid,score,wrong` trims. |
| `./laps write` | Applies write ops from stdin, all or nothing (below). |
| `./laps today` | Today's date in the user's time zone, `YYYY-MM-DD`. |
| `./laps now` | An ISO timestamp for `updatedAt`. |
| `./laps doctor` | Checks the setup. |

## The question bank

- `app/bank/index.json` lists the chapters in order. Each chapter lists its questions **in file order**: `id`, `en` (English title), `ru` (Russian title) and `s` (section index).
- `app/bank/chNN.json` has one entry per question in `questions[id]`. `./laps bank QID` prints one entry:
  - `bodyRu`: the bank's reference answer, in Russian.
  - `nextId` and `prevId`: the neighbours in file order.
  - `source`: the GitHub link.
  - `titleEn` and `section`.
- A question id is `<chapter>.<number in the repo file>`, for example `1.39`. File order is not numeric order: chapter 1 starts 1.2, 1.6, 1.31. Always go by `nextId`, `./laps chapter N` or `index.json`.

## Database

| Path | What |
|---|---|
| `meta/state` | Where the user is (details below). |
| `laps/{lap}/attempts/{qid}` | One answer per question per lap, with its later re-asks in `reviews`. |
| `srs/{qid}` | The page's review schedule. Only the page writes it. |
| `meta/imports` | When the Notion history was imported. Only the page writes it. |

`meta/state` holds:

- `lap` and `chapter`: the current lap and chapter.
- `laps.{lap}.startedAt`.
- `laps.{lap}.chapters.{n}` = `{status, next, note, reviewStartedAt?}`.
  - `status` is `in progress`, `paused`, `review` or `done`.
  - `next` is the next question id.
- `rubric` and `updatedAt`.

### Attempt document

| Field | Value |
|---|---|
| `qid`, `chapter`, `lap` | For example `"2.13"`, `2`, `1` |
| `date` | The day it was asked, `YYYY-MM-DD` (`./laps today`) |
| `title` | The English title |
| `question` | The question as asked |
| `answer` | The user's answer, word for word |
| `answerNote` | Optional. How to read voice-typing slips, or what was clarified before the answer |
| `score`, `level` | 0–10 and its rubric name |
| `summary` | One sentence |
| `wrong` | List of factual mistakes |
| `missing` | List of what a strong answer has that this one lacked |
| `repo` | List of the bank answer's key points, in English |
| `senior` | List of what a senior would add |
| `followUps` | `{"f1": {"text": "…", "done": false}, "f2": …}` |
| `reviews` | `{"r20261203n01": {…}}` (see below) |
| `compare` | From lap 2 on: what changed since the earlier laps |
| `source` | `"chat"`. The imported lap 1 history has `"notion"`. |

Strings are Markdown, with code in backticks. Keep these field names: the page reads them.

## A session

1. Run `./laps status`. Take `lap`, `chapter`, and that chapter's `status` and `next`.
   - If `next` is set, ask that question.
   - If `status` is `review`, run the end-of-chapter review (below).
   - If the user names a question or a chapter, go with that.
2. Ask the question in English, the way an interviewer would put it. The English title is a hint, not the question. Ask one question at a time, give no hints, and wait for the answer.
3. Grade the answer (below) against `./laps bank QID`, and give the feedback in chat.
4. Save it with one `./laps write`:
   - `set` the attempt on `laps/{lap}/attempts/{qid}`. The document is new, so no `ifVersion`.
   - In the same write, `update` `meta/state` with `ifVersion` from a fresh `./laps get meta/state`. Set the chapter's `next` to the question's `nextId`, and set `updatedAt`.
   - If that lap already has an attempt for the question, don't replace it. Add the answer to its `reviews` instead.
   - If the user answers a follow-up right away, store it as a review entry and mark that follow-up done.
   ```bash
   ./laps write <<'EOF'
   [{"op": "set", "path": "laps/1/attempts/3.4", "data": {"qid": "3.4", "chapter": 3, "lap": 1, "date": "2026-12-07", "title": "…", "question": "…", "answer": "…", "score": 7, "level": "Middle", "summary": "…", "wrong": [], "missing": ["…"], "repo": ["…"], "senior": ["…"], "followUps": {"f1": {"text": "…", "done": false}}, "reviews": {}, "source": "chat"}},
    {"op": "update", "path": "meta/state", "ifVersion": 7, "data": {
      "laps": {"1": {"chapters": {"3": {"status": "in progress", "next": "3.5"}}}},
      "updatedAt": "2026-12-07T18:20:00Z"}}]
   EOF
   ```
   After the chapter's last question, set `status: "review"`, `next: null`, and `reviewStartedAt` to today.
5. Go on to the next question, unless the user wants to discuss this one first.

## Grading

Score each answer 0–10 against the bank answer (`bodyRu`) and what a Java interviewer expects. `level` is the name for the score:

| Score | Level |
|---|---|
| 0–2 | not there yet |
| 3–4 | Junior |
| 5–6 | Junior+ |
| 7 | Middle |
| 8 | Middle+ |
| 9–10 | Senior |

- Give the feedback in chat in this order:
  1. Score and level.
  2. A one-sentence summary.
  3. What was wrong.
  4. What was missing.
  5. The bank answer's key points, in English.
  6. One or two senior extras.
  7. One or two follow-up questions.
- Write in plain English, with code in backticks.
- Judge the Java, not the English. Answers are often voice-typed, so read through misheard words. Note them in `answerNote`, for example ``("row" = `Throwable`, a voice-typing slip.)``.
- Keep the same bar as the earlier attempts. If unsure, read a few of them with `./laps list laps/1/attempts --where chapter=N`.

## Re-asks and follow-ups

- A re-ask, or an answer to a follow-up, goes into the attempt's `reviews` under a new key `r<YYYYMMDD>n<NN>`. Use today's date and the next free number for that date: `r20261203n01`, `r20261203n02`, …
  - The entry is `{date, source: "chat", text, answer, score?, level?, wrong?, missing?}`.
  - `text` is a short verdict, and `answer` is the user's words, word for word.
  - Add `score` and `level` when the answer was graded.
- Mark an answered follow-up done with `followUps.fN: {done: true, doneAt: "YYYY-MM-DD"}`.
- On the page, a graded re-ask becomes the question's latest score. That score decides whether the question counts as weak (4 or lower).
- One `update` can do both. Nested maps merge, so the other reviews and follow-ups stay:
  ```bash
  ./laps write <<'EOF'
  {"op": "update", "path": "laps/1/attempts/2.4", "ifVersion": 2, "data": {
    "reviews": {"r20261203n01": {"date": "2026-12-03", "source": "chat", "score": 7, "level": "Middle",
      "text": "End-of-chapter re-ask: 7/10 (Middle). …", "answer": "…"}},
    "followUps": {"f1": {"done": true, "doneAt": "2026-12-03"}}}}
  EOF
  ```
- The page writes its own review entries, with `source: "app"` and a `rating` (`again`, `hard`, `good` or `easy`).

## End-of-chapter review

`./laps chapter N` lists the chapter's attempts in file order. For each one it shows `wrong` (the number of mistakes), `openFollowUps`, `lastReview` and `reviewedSinceStart`.

1. Re-ask the questions whose answers had factual mistakes (`wrong` above 0).
2. Ask the open follow-ups. Read their text with `./laps get laps/{lap}/attempts/{qid}`.

Skip anything already covered since `reviewStartedAt`, meaning `reviewedSinceStart` is true. Store each answer as above.

When the review is done:

1. Write a short chapter summary into the chapter's `note`: strong topics, weak topics, and how the scores moved.
2. Set `status: "done"`.
3. Ask the user what comes next: a paused chapter (it keeps its `next`) or the next chapter in order.
4. Set `meta/state.chapter`, and that chapter's `status: "in progress"` and `next`.

## Next lap

- To start a lap:
  - Add 1 to `meta/state.lap`.
  - Set `laps.{lap}.startedAt`.
  - Set `chapter` (the user picks, usually 1), and that chapter's `status` and `next`.
- Attempts go to `laps/{lap}/attempts/{qid}`.
- Ask the question first. Then read the earlier laps' attempts of it (`./laps get laps/{k}/attempts/{qid}`) and write `compare`: what improved, what is still missing, and the earlier scores against this one.
- Never show an earlier answer before the user has answered.

## Writing to the database

- `./laps write` reads JSON from stdin: a list of ops, one op, or `{"ops": [...]}`. All ops apply together or none do. Pass it in a quoted heredoc (`<<'EOF'`) so the shell leaves `$` and backticks in answers alone.
- Three ops:
  - `set` replaces a whole document.
  - `update` merges into an existing document: nested maps merge, and arrays are replaced whole.
  - `delete` removes a document. Don't delete answers.
- `{"__delete__": true}` as a field's value removes that field.
- Every op on an existing document needs `ifVersion`: the `version` from your latest `./laps get` or `./laps list`, or from your last write's result. `./laps write` refuses the op otherwise.
- If a write fails with `conflict`, the document changed since you read it, for example from the page. Read it again and resend.
- Dates are `YYYY-MM-DD` in the user's day (`./laps today`). `updatedAt` is an ISO timestamp (`./laps now`).
- Never remove or overwrite an earlier answer. To fix a mistake in an attempt, `update` that field only.
- `srs/*` and `meta/imports` belong to the page.

## Changing the page

- The page's files are in `app/`: `index.html`, `app.js`, `app.css`, `runtime.js`, `bank/` and `seed/`. The server reads them on every request, so a change shows on reload.
- `app/runtime.js` gives `app.js` the services it had as a claude.ai artifact (`window.claude.use`): the database, grading, dictation and downloads, all from this server.
- The server is in `server/`: `lapsdb.py` (storage), `web.py` (HTTP, sign-in, API, live updates), `grader.py` (grading through `claude -p`), `cli.py` (`./laps`). Run its tests with `python3 -m unittest discover -s server/tests`. After a change, restart it with `sudo systemctl restart interview-laps`.
- When the question repo changes, rebuild the bank:
  ```bash
  python3 scripts/build_bank.py /path/to/java-interview-questions-chamkin
  ```
  English titles for new questions go in `sources/titles-en.tsv`.
- `app/seed/notion-lap1.json` comes from the Notion export in `sources/notion/`, built by `scripts/import_notion.py sources/notion/*.md`. The page can import it from Data → Import Notion history.
- For a Claude Code session started outside this folder, the page's Data tab has a short copy of these instructions to paste in.

## The old claude.ai page

The answers used to live in a claude.ai artifact's database (https://claude.ai/artifact/SReDCN2ChL25UA3LxxcobG). They moved here on 2026-12-07 (`migration/`). Don't write to that database any more.
