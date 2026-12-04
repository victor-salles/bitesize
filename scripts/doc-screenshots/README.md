# Documentation screenshots

Regenerate the images in `docs/screenshots/` with Python, Node.js, and Google Chrome. The dashboard starts with the bundled public feeds in a clean database. The demo EPUB uses fixed settings, a fixed date, and fictional stories. Both work without personal settings or credentials.

Run these commands from a fresh worktree of the revision you want to capture. Keep `data/`, `output/`, and `.env` empty before you start.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm install --no-save --package-lock=false --ignore-scripts playwright-core
shots=$(mktemp -d "${TMPDIR:-/tmp}/bitesize-shots.XXXXXXXX")

# 1. Demo book
.venv/bin/python scripts/doc-screenshots/demo_digest.py "$shots/demo.epub"
unzip -q "$shots/demo.epub" -d "$shots/book"

# 2. Dashboard on the clean database
DASHBOARD_TOKEN=demo .venv/bin/python dashboard.py &
dashboard_pid=$!

# 3. Capture after this dashboard logs that it is listening on 127.0.0.1:8765
DASHBOARD_URL=http://127.0.0.1:8765 DASHBOARD_TOKEN=demo node scripts/doc-screenshots/capture.js "$shots/book"

# 4. README carousels (animated WebP; GitHub strips JavaScript)
.venv/bin/python scripts/doc-screenshots/carousel.py
kill "$dashboard_pid"
```

The EPUB tour follows the edition cover, contents, edition topics, Tecnologia section opener, and lead article. `cover.xhtml` is the contents and `cover.jpg` is the cover artwork. Check `docs/screenshots/` for the new stills, `book-tour.png`, and the two WebP carousels.

- **Change what gets shot:** edit `screens.js`.
- **Change a carousel's pages or timing:** edit `carousel.py`.
- **Change the demo stories:** edit `demo_digest.py`.
- **Sizes:** the dashboard viewport is 1440×900. Chrome renders EPUB pages at Kindle Paperwhite proportions (618×824 CSS px). Stills use 2× scale and the side-by-side tour uses 1× scale.
