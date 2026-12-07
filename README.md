# another-interview-prep

Java interview prep on Sergey Chamkin's question bank
([java-interview-questions-chamkin](https://github.com/Hamdam23/java-interview-questions-chamkin): 594 questions in 19 chapters), done in laps.

Claude asks a question in chat, you answer, and Claude grades the answer and saves it. Every answer is kept: the first one, each re-ask, and each later lap.

## The page

**Interview Laps** runs on your own server, behind a password. [DEPLOY.md](DEPLOY.md) sets it up with Caddy.

| Tab | What it shows |
|---|---|
| Today | Where you are, what to ask next in chat, and a map of every question coloured by level |
| Questions | All 594 questions, filtered by not asked, answered, weak, open follow-ups or due for review |
| A question's page | Every answer across laps, with re-asks, follow-ups and the bank's reference answer |
| Review | Flashcard sessions over a lap, weak answers, open follow-ups or what's due today. You can type or dictate an answer, have Claude grade it, then rate it; the next review date follows from the rating. |
| Data | Import of the lap 1 history from Notion, backup and restore, and the chat instructions |

The answers live in one SQLite file on the server, `data/laps.db`. Claude Code on the server reads and writes them with `./laps`, and open pages update live. [CLAUDE.md](CLAUDE.md) has the steps for a session.

## Try it locally

```bash
./laps init && ./laps password && ./laps import migration/claude-page-2026-12-07.json
```

```bash
./laps serve
```

Then open http://127.0.0.1:8787 and sign in.

## Layout

| Path | What |
|---|---|
| `app/` | The page: `index.html`, `app.js`, `app.css`, and `runtime.js`, which connects it to the server |
| `app/bank/` | The question bank: `index.json`, plus `chNN.json` with each question's reference answer |
| `app/seed/notion-lap1.json` | Lap 1 history from Notion (66 answers) |
| `server/` | The server and `./laps` (Python standard library only), with tests in `server/tests/` |
| `laps` | The command line: `./laps help` |
| `deploy/` | Caddy site block, systemd service and daily backup timer |
| `migration/` | The answers as they were in the claude.ai page's database on 2026-12-07 |
| `scripts/build_bank.py` | Builds `app/bank/` from a clone of the question repo |
| `scripts/import_notion.py` | Turns the Notion export in `sources/notion/` into the seed file |
| `sources/` | English question and section titles, and the Notion export |
| `data/` | The database, settings and backups on the server; not in git |

To rebuild the bank:

```bash
python3 scripts/build_bank.py /path/to/java-interview-questions-chamkin
```

To run the server's tests:

```bash
python3 -m unittest discover -s server/tests
```
