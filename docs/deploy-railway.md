# Deploying to Railway (temporary demo)

Two services from this one repo, plus a Postgres plugin:

- **api** — FastAPI (`apps/api/Dockerfile`)
- **web** — Vite SPA built and served by `serve` (`apps/web/Dockerfile`)
- **Postgres** — Railway plugin (supports `postgis`, `vector`, `pg_trgm`)

Both Dockerfiles **require the build context to be the repository root**
(they copy `apps/*` and the repo-level `data/` folder). In Railway, leave each
service's **Root Directory** at the repo root and only override the
**Dockerfile Path**.

## 1. Create the project

1. Railway → **New Project** → **Deploy from GitHub repo** → pick this repo.
2. Add **Postgres** to the project (`New` → `Database` → `Add PostgreSQL`).

## 2. `api` service

Settings:

- **Dockerfile Path**: `apps/api/Dockerfile`
- **Root Directory**: leave blank (repo root)
- **Volume** (recommended): mount at `/srv/apps/api/uploads` so seeded vendor
  images survive restarts/redeploys (Free tier: 0.5 GB is plenty).

Variables:

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | Railway's Postgres URL **rewritten** to `postgresql+psycopg://…` (see below) |
| `SUPABASE_JWKS_URL` | `https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json` |
| `SUPABASE_JWT_ISSUER` | `https://<project-ref>.supabase.co/auth/v1` |
| `SUPABASE_JWT_AUDIENCE` | `authenticated` |
| `GEMINI_API_KEY` | your Gemini key |
| `CORS_ORIGINS` | the `web` service URL (or `*`) |

> **`DATABASE_URL` driver:** the app installs `psycopg` (v3), not `psycopg2`, so
> SQLAlchemy needs the `+psycopg` driver suffix. Copy Railway's Postgres
> `DATABASE_URL` and change the scheme from `postgresql://` to
> `postgresql+psycopg://`. Example:
> `postgresql+psycopg://postgres:pw@containers-us-west-x.railway.app:6543/railway`.

The container's start command runs:

```
alembic upgrade head && python -m app.db.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Migrations create the required extensions; the seed is idempotent, so it is
safe to run on every boot. First boot may take a minute while it seeds data and
warms embeddings.

If `CREATE EXTENSION` fails on the Postgres user, open the Railway Postgres
query console and run `CREATE EXTENSION IF NOT EXISTS postgis;` /
`vector;` / `pg_trgm;` once.

## 3. `web` service

Settings:

- **Dockerfile Path**: `apps/web/Dockerfile`
- **Root Directory**: leave blank (repo root)
- No volume needed.

Variables (these are **build-time**; Vite inlines them):

| Variable | Value |
| --- | --- |
| `VITE_API_BASE_URL` | `https://<api-service>.up.railway.app` |
| `VITE_SUPABASE_URL` | `https://<project-ref>.supabase.co` |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | your Supabase publishable/anon key |

Railway passes service variables as Docker build args, so `npm run build`
picks them up. If the first build inlines empty values, redeploy after saving
the variables.

## 4. Supabase

In Supabase → **Authentication** → **URL Configuration**, add the `web`
service URL (e.g. `https://<web-service>.up.railway.app`) to **Redirect URLs**
and set the **Site URL** accordingly, otherwise login redirects go to the wrong
place.

Use the **same** Supabase project for both `SUPABASE_*` (api) and `VITE_SUPABASE_*`
(web) — the JWT issuer/JWKS must match the project that issued the tokens.

## 5. Notes

- Auth uses the `Authorization` header, so CORS is configured with
  `allow_credentials=False`; `CORS_ORIGINS=*` is safe for a demo.
- Railway's trial is $5 / 30 days; a Postgres + two services will use it within
  days, so this is meant for a short demo, not long-term hosting.
- Uploaded media other than the seeded vendor photos is ephemeral unless the
  API service has the `/src/apps/api/uploads` volume attached.
