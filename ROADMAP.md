# Roadmap

What the digest does today, and what is worth building next. Bugs and flakes live in [ISSUES.md](ISSUES.md).

## Shipped

The local pipeline turns RSS feeds into a magazine EPUB, with optional delivery to Kindle and iCloud Books.

- **Settings live in SQLite** (`data/bitesize.db`), edited from the local dashboard. `.env` / `sources.json` only seed an empty database.
- **Three AI backends:** Antigravity (`agy`, default), Gemini CLI, Ollama. If none answer, the EPUB still writes with length-based scores and no summaries.
- **Kindle layout:** the default grayscale **Número do dia** cover, a single-column contents page with continuous story numbers, an edition topics page, section openers, and reflowable article pages. Long reads can show key points and an outline when available.
- **Optional Jev triage:** TypeSafe classifies ads, `resumo` vs `artigo-completo`, and pt-BR topics. The dashboard's topic ranking contributes to relevance (0–100). Each request includes the title, source, a snippet of up to about 480 characters, and the body length. Enable `jev_triage_enabled` and configure a supported key in `.env`. The writing model generates summaries and covers.
- **pt-BR labels and prompts** (`ai_locale.py`). Language is a setting, not a rewrite of the pipeline.
- **Paywall mirrors** when the direct fetch is thin or fails.
- **Gmail and Calendar sections** are wired in `main.py` and off by default. Enable them in the dashboard; the daily `--all` run will pick them up.
- **macOS LaunchAgent** at 06:50 (`scripts/install-daily-launchd.sh`).
- **pt-BR tags** on each story: `resumo` vs `artigo-completo`, plus temas from a fixed list. Heuristics run when the AI is down.
- **Scoring:** fallback stays below 70; cover and section leads prefer AI scores over length stand-ins; clustered AI batches get one listwise re-rank.
- **Open-source hygiene:** MIT license, `SECURITY.md`, pytest + coverage + pip-audit + gitleaks CI, Dependabot, GitHub issue templates.

The dashboard **Preview** tab now loads live headlines per source. The header **Run digest** button starts the same `--all` job as the morning run and lists each pipeline step with a live log. **Jev** tab lists each classify run and the JSON file under `output/jev/`. English chrome by default (`ui_language` / localStorage); Rel, Ad, and per-theme scores use percent + bar (no Keep column or rel/keep/ad filter sliders). You can correct Ad, Rel, Tipo, Temas, and the extra scores per story; **Export labels** writes a gold file for later question/threshold work. Still missing: last-digest preview, AI summary preview, magazine cover preview, Jev field picker.

## Next

1. **A smaller morning book.** Explore a top-stories edition. With Jev enabled, `jev_min_keep` already sets a minimum relevance on a 0–100 scale.

2. **Full-text extraction from rendered pages.** Test whether rendering a page before extraction recovers more article text.

3. **Dashboard previews (still open).** Last digest, a sample AI summary, and the cover JPEG before send. Headline-per-source preview is already in the Preview tab.

4. **Hourly pool, two builds a day.** Fetch through the day and assemble short morning and evening editions.

5. **Kindle rendering.** Check pagination and navigation in Kindle Previewer and on a device.

## Later

- Fail-closed dashboard reads on a shared Mac (writes already need a token).

## Won't

- Interactive EPUB quizzes or in-book JavaScript on stock Kindle.
