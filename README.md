# another-interview-prep

Java interview prep on Sergey Chamkin's question bank
([java-interview-questions-chamkin](https://github.com/Hamdam23/java-interview-questions-chamkin): 594 questions in 19 chapters), done in laps.

Claude asks a question in chat, you answer, and Claude grades the answer and saves it. Every answer is kept: the first one, each re-ask, and each later lap.

## The page

**Interview Laps** (private to you): https://claude.ai/artifact/SReDCN2ChL25UA3LxxcobG

| Tab | What it shows |
|---|---|
| Today | Where you are, what to ask next in chat, and a map of every question coloured by level |
| Questions | All 594 questions, filtered by not asked, answered, weak, open follow-ups or due for review |
| A question's page | Every answer across laps, with re-asks, follow-ups and the bank's reference answer |
| Review | Flashcard sessions over a lap, weak answers, open follow-ups or what's due today. You can type or dictate an answer, have Claude grade it, then rate it; the next review date follows from the rating. |
| Data | Import of the lap 1 history from Notion, backup and restore, and the chat instructions |

The answers live in the page's own database. Claude writes to it from chat; [CLAUDE.md](CLAUDE.md) has the steps.

## Layout

| Path | What |
|---|---|
| `app/` | The page: `index.html`, `app.js`, `app.css` |
| `app/bank/` | The question bank: `index.json`, plus `chNN.json` with each question's reference answer |
| `app/seed/notion-lap1.json` | Lap 1 history from Notion (66 answers) |
| `scripts/build_bank.py` | Builds `app/bank/` from a clone of the question repo |
| `scripts/import_notion.py` | Turns the Notion export in `sources/notion/` into the seed file |
| `sources/` | English question and section titles, and the Notion export |

To rebuild the bank:

```bash
python3 scripts/build_bank.py /path/to/java-interview-questions-chamkin
```
