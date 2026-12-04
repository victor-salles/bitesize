<h1 align="center">BiteSIze</h1>
<p align="center">
  <strong>A local morning magazine.</strong> RSS in, Kindle EPUB out.
</p>

<p align="center">
  <a href="https://github.com/victor-salles/bitesize/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/victor-salles/bitesize/ci.yml?style=flat-square&label=CI" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.13-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/Kindle-EPUB-232f3e?style=flat-square" alt="Kindle EPUB">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT"></a>
</p>

<p align="center">
  <a href="#features">Features</a> &nbsp;·&nbsp;
  <a href="#getting-started">Getting started</a> &nbsp;·&nbsp;
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#optional-phases">Optional phases</a> &nbsp;·&nbsp;
  <a href="#configuration">Configuration</a>
</p>

BiteSIze runs on your machine. It fetches the feeds you pick, extracts full article text, filters and summarizes stories with AI, and writes a magazine-style EPUB into `output/`. You can also send the edition to Kindle by email or copy it to iCloud Books.

<p align="center">
  <img src="docs/screenshots/carousel-book.webp" width="360" alt="A fictional edition showing the cover, contents, edition topics, a section opener, and an article">
  <br><sub>A fictional edition rendered in a browser at Kindle Paperwhite proportions.</sub>
</p>

<details>
<summary>See the five page types side by side</summary>

![The Número do dia cover, single-column contents, edition topics, Tecnologia section opener, and a sample article](docs/screenshots/book-tour.png)

</details>

> [!NOTE]
> This is a **single-user local tool**. The dashboard binds to `127.0.0.1` and is not meant to be exposed. Secrets stay in `.env` and `data/` — never in git.

## Features

- **Magazine EPUB** — a grayscale **Número do dia** cover, single-column contents with continuous story numbers, a topics page, section openers, and reflowable articles.
- **Local dashboard** — settings, RSS sources, live headline Preview, and a **Run digest** button that starts the same job as the morning run.
- **AI backends** — Antigravity (`agy`), Gemini CLI, or Ollama. If the selected backend fails, BiteSIze still writes the EPUB with length-based scores.
- **Optional delivery** — SMTP to `@kindle.com`, copy into iCloud Books. Failures never abort the EPUB.
- **Optional extra sections** — Gmail threads and Calendar events, off until you turn them on.
- **Optional Jev triage** — ads, compiled relevance from your ranked themes, `resumo` / `artigo-completo`, and pt-BR temas. Summaries still come from the writing model.
- **Paywall mirrors** when the first fetch is thin (archive.org is the one that sometimes helps).
- **pt-BR by default** for the book; dashboard chrome defaults to English.

## Getting started

You need [Python 3.13+](https://www.python.org/downloads/) and a terminal. macOS is assumed for iCloud Books and the daily LaunchAgent.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python dashboard.py          # http://127.0.0.1:8765
```

Open the dashboard, add feeds, pick an AI backend, and paste the write-API token from `data/dashboard.token` (created on first run if `DASHBOARD_TOKEN` is unset). GET reads stay open on localhost; saves and **Run digest** need the token.

<p align="center">
  <img src="docs/screenshots/carousel-dashboard.webp" alt="The dashboard, cycling through the Settings, Sources, Jev and Kindle tabs">
</p>

<details>
<summary>See the dashboard tabs for settings, sources, Jev, and Kindle</summary>

| Settings | Sources |
| --- | --- |
| ![Settings tab: integrations and AI backend](docs/screenshots/dashboard-settings.png) | ![Sources tab: RSS feeds by category, each with an on/off switch](docs/screenshots/dashboard-sources.png) |
| **Jev** | **Kindle** |
| ![Jev tab with an empty run list and the topic ranking table](docs/screenshots/dashboard-jev.png) | ![Kindle tab with empty address and credential fields](docs/screenshots/dashboard-kindle.png) |

</details>

Build an EPUB with all enabled feeds:

```bash
python main.py --all --no-kindle --no-books  # EPUB only
```

Run `python main.py` to pick sources interactively, or `python main.py --all` to include any configured delivery steps. Output lands in `./output/`. With `ai_language=pt-BR` the file is named like `Resumo de Notícias - …`.

> [!IMPORTANT]
> `.env` and `sources.json` **seed** an empty database once. After that, live settings live in `data/bitesize.db`. Change them in the dashboard, not by re-editing `.env`.

### AI backend

The database default is **Antigravity** (`agy`) with `gemini-3.8-flash-high`, summaries in **pt-BR**. Switch backend and model in Settings. Retired `gemini-3.5-flash-*` ids are mapped to 3.8 Flash.

| Backend | What you install |
| --- | --- |
| Antigravity (default) | `agy` CLI, authenticated |
| [Ollama](https://ollama.com/) | Ollama and `ollama pull llama3:8b` |
| Gemini CLI | `npm install -g @google/gemini-cli` |

> [!TIP]
> You can try the pipeline with no AI at all. You will get a ranked EPUB without summaries. Ollama is the no-cloud option once a model is pulled.

## How it works

The daily job and the dashboard **Run digest** button both call `python main.py --all`.

```mermaid
flowchart LR
  sources[RSS feeds]
  text[Full article text]
  ai[Filter summarize score]
  epub[Magazine EPUB]
  kindle[Kindle SMTP]
  books[iCloud Books]
  sources --> text --> ai --> epub
  epub --> kindle
  epub --> books
```

1. **Fetch** enabled feeds in parallel, then the article bodies. If a body is thin, try archive mirrors.
2. **Optional Gmail / Calendar** inject extra sections when those flags are on.
3. **Filter, summarize, score** in batches. Jev can run first when it is enabled and keyed. Headline-only items are dropped.
4. **Assemble** the cover, linked contents, edition topics, section openers, and article pages.
5. **Write** the EPUB. Then send and copy if those phases are configured.

### Inside the EPUB

- **Cover.** The default `cover_style` is `numero` (style B, **Número do dia**). Its grayscale artwork highlights the lead story and other picks from the edition. You can change the style under **Settings → EPUB layout**.
- **Contents.** The first reading page links to the lead story and groups the rest by section in one column. Story numbers continue across sections.
- **Edition topics.** When the stories have topic tags, **Temas da edição** shows the distribution of mentions and links to matching stories by number.
- **Section openers.** Each section starts with its lead and a linked list of the remaining stories, with reading times and relevance scores.
- **Articles.** Pages show the source, reading time, and available summary and tags. Longer reads can show key points and a linked outline when that material is available. The book displays relevance on a 0–10 scale.

The EPUB uses reflowable HTML and internal links. Check device rendering with [Kindle Previewer](https://kdp.amazon.com/en_US/help/topic/G202131170).

## Optional phases

Each phase works when its settings are present and is skipped when they are not. Delivery is best-effort.

### Kindle

Enter your Send-to-Kindle address and SMTP settings on the **Kindle** tab. With Gmail SMTP, use a Google App Password. Add the sender to Amazon's approved list under **Personal Document Settings**. [Google App Passwords](https://support.google.com/accounts/answer/185833)

<img src="docs/screenshots/dashboard-kindle.png" width="70%" alt="Dashboard Kindle tab: Send-to-Kindle address and SMTP fields, with a test email button">

Skip with `--no-kindle` or by turning off Kindle delivery in Settings.

> [!WARNING]
> Each morning’s file has a new name. To clear old digests, delete them from the **Docs** view and sync the device. [Manage Your Content](https://www.amazon.com/mycd)

### iCloud Books

On by default. The EPUB is copied into the Mac Books folder so it can sync to iPhone/iPad. Skip with `--no-books`. If auto-detection fails, set `icloud_books_dir` in the dashboard.

### Gmail and Calendar

Off by default. Enable them under Integrations, with `credentials.json` / `token.json` on the machine. The daily `--all` run honors those flags and does not prompt.

### Jev

Off by default. Put a TypeSafe key or a Vercel AI Gateway `vck_…` key in `.env`, then turn on `jev_triage_enabled`. The Jev tab lists each classify run under `output/jev/`. Set `jev_min_keep` (for example `40` on the 0–100 scale) to drop weak stories.

<img src="docs/screenshots/dashboard-jev.png" width="70%" alt="Dashboard Jev tab: run list and the ranked topic table">

Drag topics in **Your topics** to rank them. Rank 1 counts most toward a story's relevance in the next digest.

## Daily run (macOS)

```bash
./scripts/install-daily-launchd.sh
```

Runs `.venv/bin/python main.py --all` at **06:50** local time. Logs: `output/logs/digest-stdout.log`. Uninstall:

```bash
launchctl unload ~/Library/LaunchAgents/com.bitesize.digest.plist
rm ~/Library/LaunchAgents/com.bitesize.digest.plist
```

## Configuration

| Place | Role |
| --- | --- |
| `data/bitesize.db` | Runtime settings and RSS sources |
| `.env` / `sources.json` | Seed only, first migrate |
| `data/dashboard.token` | Write-API Bearer token if env is unset |
| `credentials.json` | Google OAuth client (Gmail / Calendar) |

Dashboard: `python dashboard.py` → http://127.0.0.1:8765

| Tab | What it is for |
| --- | --- |
| Settings | AI, language, delivery, integrations |
| Sources | Categories and feeds |
| Preview | Live headlines (five at first, then show more) |
| Jev | Classify runs and label export |
| Kindle | Delivery status |

## Troubleshooting

**Digest wrote but has no summaries.** The AI backend exited. Check `agy models` / Ollama / Gemini CLI. Retired `gemini-3.5-flash-*` ids map to 3.8 Flash at call time.

**Preview says no headlines.** The fetch is ignoring HTTP proxies on purpose. A real 403 (some AP News URLs) still fails that one source; other feeds keep running.

**Kindle never arrives.** Confirm App Password, approved sender, and `kindle_delivery_enabled`. The EPUB is already in `output/` either way.

**Books copy failed.** Delivery is best-effort. Check `icloud_books_dir` or skip with `--no-books`.

Tests:

```bash
pip install -r requirements-dev.txt
pytest tests/ -v --cov
```

## More

| Doc | For |
| --- | --- |
| [ROADMAP.md](ROADMAP.md) | What is shipped vs what comes next |
| [ISSUES.md](ISSUES.md) | Known problems in the running app |
| [Local development](docs/LOCAL_DEV.md) | Dev commands |
| [Documentation screenshots](scripts/doc-screenshots/README.md) | Reproduce the demo images |
| [SECURITY.md](SECURITY.md) | Threat model and how to report issues |
