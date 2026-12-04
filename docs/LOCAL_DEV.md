# Local development

Generic commands for running BiteSIze on your machine. Do not put personal emails, API keys, or paths here — use `.env` and gitignored local notes instead.

## Python CLI

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py --all --no-kindle --no-books
```

The EPUB lands in `output/`. Add credentials locally if you enable an optional integration or delivery method.

## Settings dashboard

```bash
python dashboard.py
```

Open [the local dashboard](http://127.0.0.1:8765). It stores settings in `data/bitesize.db` and creates `data/dashboard.token` on the first run if `DASHBOARD_TOKEN` is unset. Enter the token in the dashboard to save settings or run the digest.

## Tests

```bash
pip install -r requirements-dev.txt   # readability-lxml + pytest-cov + pip-audit
pytest tests/ -v --cov
```
