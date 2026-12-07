# Deploying Interview Laps on your server

The page and its database run on your own server:

- A small Python server (standard library only) serves the page and its API on `127.0.0.1:8787`.
- Caddy puts it on your domain over HTTPS.
- A password protects it. The answers live in one SQLite file, `data/laps.db`.
- Claude Code on the same server reads and writes the answers with `./laps`, and open pages update live.

These steps are written so that Claude Code on the server can follow them. Steps marked **(user)** need the person: a password, a domain or a `sudo` prompt.

## What the server needs

- Linux with Python 3.9 or later (for its time zone data). Nothing to `pip install`.
- [Caddy 2](https://caddyserver.com/docs/install), running as the system service (`systemctl status caddy`).
- A domain or subdomain whose DNS A/AAAA record points at the server, such as `laps.example.com`. Ports 80 and 443 must be open. The page needs a host of its own, not a sub-path.
- Claude Code, installed and signed in for the account that will run the service. It's needed only for **Grade with Claude** on the page.

## 1. Get the code

Clone the repository into the home folder of the account that runs Claude Code:

```bash
git clone https://github.com/Hamdam23/another-interview-prep.git ~/another-interview-prep
```

The repository is private, so the server needs a GitHub sign-in to clone it. Use `gh auth login` and then `gh auth setup-git`. Or add an SSH key to GitHub and clone `git@github.com:Hamdam23/another-interview-prep.git` instead.

```bash
cd ~/another-interview-prep && git checkout helper/pensive-mendel-s8m78v
```

Once that branch is merged, use the default branch instead.

## 2. Create the database

Ask the user for their time zone and the page's address. Answers are dated in the user's time zone, not the server's.

```bash
./laps init --tz Asia/Tashkent --url https://laps.example.com
```

This creates `data/` (mode 700), `data/laps.db` and `data/laps.env`. `data/laps.env` holds the settings for `./laps` and the service; `data/` is not tracked by git.

## 3. Set the password (user)

The user runs this in their own terminal. It asks for the password twice:

```bash
./laps password
```

From Claude Code, with the user's OK, make a random password instead. It is printed once, so the user should save it in their password manager:

```bash
./laps password --generate
```

Changing the password later signs out every browser.

## 4. Bring the answers over

`migration/claude-page-2026-12-07.json` is a copy of the claude.ai page's database, taken on 2026-12-07. It holds 68 records: the 66 lap 1 answers, the progress pointer and the Notion import note.

```bash
./laps import migration/claude-page-2026-12-07.json && ./laps status
```

`status` should show lap 1, with chapter 2 (Collections) in review and chapter 1 paused at 1.39.

If the user answered or reviewed anything on the old claude.ai page after that date:

1. On the old page, open **Data**, then **Download backup**.
2. Once the new page is up (step 7), open **Data**, then **Restore**, pick that file and tick **Overwrite**.

After the move, use only the new page. The old one keeps its own separate database.

## 5. Check it locally

```bash
./laps doctor
```

```bash
timeout 5 ./laps serve & sleep 1; curl -s http://127.0.0.1:8787/healthz
```

The `curl` should print `ok`.

## 6. Run it as a service (user: sudo)

Fill in the account name and folder, then install the unit:

```bash
sed "s#YOUR_USER#$(id -un)#g; s#/home/$(id -un)/another-interview-prep#$PWD#g" deploy/interview-laps.service | sudo tee /etc/systemd/system/interview-laps.service
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now interview-laps
```

```bash
systemctl status interview-laps --no-pager && journalctl -u interview-laps -n 20 --no-pager
```

The log's first line names the database and says whether grading is on.

## 7. Put it behind Caddy (user: sudo)

Add the site block from `deploy/Caddyfile` to `/etc/caddy/Caddyfile`, with `laps.example.com` replaced by the real domain. Keep the separate `handle /api/events` block: live updates need it unbuffered and uncompressed. Then:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
```

```bash
sudo systemctl reload caddy
```

```bash
curl -sI https://laps.example.com/healthz
```

The `curl` should answer `HTTP/2 200`; the certificate can take a minute the first time. Then open the domain in a browser and sign in.

## 8. Daily backups (user: sudo)

```bash
for f in interview-laps-backup.service interview-laps-backup.timer; do sed "s#YOUR_USER#$(id -un)#g; s#/home/$(id -un)/another-interview-prep#$PWD#g" deploy/$f | sudo tee /etc/systemd/system/$f >/dev/null; done
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now interview-laps-backup.timer
```

Backups go to `data/backups/laps-YYYYMMDD-HHMMSS.json.gz`, and the newest 30 are kept. Restore one with `./laps import FILE --overwrite`, or on the page with **Data**, then **Restore**. They are on the same disk, so copy them somewhere else from time to time.

## 9. Grading on the page

**Grade with Claude** in a review session runs `claude -p` as the service's account, with no tools and no project files. It uses that account's Claude Code sign-in and counts toward its usage. Test it once:

```bash
./laps doctor --grade
```

- If `claude` isn't found (the service has a short `PATH`), set `LAPS_CLAUDE_BIN=/full/path/to/claude` in `data/laps.env`. `command -v claude` gives the path.
- If grading reports that Claude Code is not signed in, run `claude` once as that account and sign in.
- To pick a model, set `LAPS_GRADER_MODEL` (for example `sonnet`).
- To switch grading off, set `LAPS_GRADER=off`.

Restart the service after changing `data/laps.env`:

```bash
sudo systemctl restart interview-laps
```

## Updating

```bash
git pull && sudo systemctl restart interview-laps
```

Changes to files in `app/` show up on reload, without a restart.

## How it is protected

- The server listens on `127.0.0.1` only; Caddy is the only way in.
- Every page, file and API call needs the sign-in. Only `/login` and `/healthz` are open.
- The session cookie is signed, `HttpOnly`, `Secure` and `SameSite=Lax`, and lasts 30 days (`LAPS_SESSION_DAYS`).
- After 5 wrong passwords from one address, that address waits 15 minutes.
- The API refuses writes that don't carry the page's own header, so other sites can't post to it.
- Responses send a strict Content-Security-Policy and `X-Frame-Options: DENY`.
- `data/` is readable by its owner only.

## When something is off

| What you see | Check |
|---|---|
| 502 from Caddy | `systemctl status interview-laps`, `journalctl -u interview-laps -n 50` |
| The sign-in page says no password is set | `./laps password` |
| The page doesn't update until you reload | the `handle /api/events` block in the Caddyfile |
| No **Grade with Claude** button | `./laps doctor`, then the grading section above |
| Dates are a day off | `LAPS_TZ` in `data/laps.env` |
