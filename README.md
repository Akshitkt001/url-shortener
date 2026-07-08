# 📄 Project README — URL Shortener (App 1)

## What this is

A minimal, fully working URL shortener: paste a long link, get back a short one that redirects to it. Built to be the foundation for a much bigger system design learning trail — this version is intentionally simple so every later addition (caching, scaling, analytics) has something real to build on top of.

**Live example flow:** a user visits your site → pastes `https://example.com/a/very/long/path` → gets back `https://your-app.onrender.com/7b` → anyone who visits that short link is redirected to the original.

---

## Architecture

```
Client (browser)
      │
      ▼
FastAPI app server  ──►  serves the front-end page at "/"
      │                  handles POST /shorten and GET /{short_code}
      ▼
Postgres (Neon)  ──►  one table: urls (id, short_code, long_url, created_at)
```

One server, one database, no cache, no queue, no CDN. That's the point of App 1 — every one of those missing pieces becomes a deliberate, explainable addition in App 2 and App 3.

---

## Tech stack

| Piece | What we used | Why |
|---|---|---|
| Backend framework | FastAPI (Python) | Async-ready, auto-generates interactive API docs, matches your existing Python background |
| Database | Postgres via Neon (free tier) | Zero-config, no card required, real Postgres (not a toy DB) |
| ORM | SQLAlchemy | Python objects instead of raw SQL strings |
| Short code generation | Base62 encoding of an auto-incrementing ID | Deterministic, zero collision risk, no retry logic needed |
| Front end | Plain HTML/CSS/JS, single file, no framework | No build step — matches the size of the problem |
| Hosting | Render (free web service) | Git push → live URL, fastest path to a real deployment |

---

## How each part works

### `POST /shorten`
1. Client sends `{ "long_url": "https://..." }`
2. Pydantic validates it's actually a well-formed URL — garbage input is rejected before your code runs
3. A new row is inserted with just the `long_url`; Postgres assigns it an auto-incrementing `id`
4. That `id` is encoded into a short, alphanumeric `short_code` using Base62 (e.g. id `125` → code `21`)
5. The row is updated with its `short_code`, and the full short URL is returned

### `GET /{short_code}`
1. Look up the row where `short_code` matches
2. If found, issue an HTTP redirect (307) to `long_url`
3. If not found, return a 404

### `GET /`
Serves the static front-end page (`static/index.html`) — the actual UI where a person pastes a link and gets a short one back with a copy button.

### `GET /health`
Returns `{"status": "ok"}` — a simple check to confirm the server (and its DB connection path) is alive. Useful when debugging deployment issues.

---

## Data lifecycle — what you need to know

- **Links never expire.** There's no expiration logic in this version, by design — a link created today works identically a year from now.
- **Data survives infrastructure sleep.** Both Render (app server) and Neon (database compute) sleep after periods of inactivity to stay within free-tier limits. This causes a slower *first* request after idle time (cold start), but never deletes anything.
- **Practical ceiling: ~1 million links.** Neon's free tier caps storage at 0.5 GB. At roughly 500 bytes/row, that's around a million shortened URLs before you'd need to clean up old data or upgrade — far beyond what a portfolio project needs.
- **To inspect your data directly:** open your Neon project → SQL Editor → run:
  ```sql
  SELECT * FROM urls ORDER BY created_at DESC;
  ```
  Or use the Tables view in the Neon dashboard to browse without writing SQL.

---

## Running it locally

```bash
git clone <your-repo-url>
cd url-shortener
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:
```
DATABASE_URL=postgresql://username:password@ep-xxxx-pooler.region.aws.neon.tech/neondb?sslmode=require
BASE_HOST=http://localhost:8000
```

Run it:
```bash
uvicorn main:app --reload
```

Visit `http://localhost:8000` for the UI, or `http://localhost:8000/docs` for the interactive API docs.

## Deploying

Push to GitHub, then on Render: **New → Web Service** → connect the repo →
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Environment variables: `DATABASE_URL`, `BASE_HOST` (set to your live Render URL after first deploy)

Full step-by-step is in `app1_url_shortener_build_guide.md`.

---

## Known limitations of this version (on purpose — this is App 1)

- **No expiration or custom aliases** — every link lives forever, and you can't pick your own short code yet
- **No click analytics** — you can see *that* a link exists, not how many times it's been clicked (that's App 3's whole reason for existing)
- **No rate limiting** — anyone can spam `/shorten` as fast as they want right now
- **No abuse/malicious-URL checking** — nothing stops someone from shortening a link to malware or phishing content
- **Single point of failure** — one app server, one database instance; if either goes down, the whole thing is down
- **No caching** — every single redirect hits Postgres directly, even for the same popular link requested a thousand times

None of these are bugs — they're the deliberate gaps that Modules 4–16 exist to close, one at a time, with a reason attached to each one.
