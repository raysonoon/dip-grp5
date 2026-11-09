# Build context must be the repository root so the repo-level `data/` folder
# (seed CSVs + vendor photos) is available, and so the layout matches the
# paths `app/db/seed.py` derives from `Path(__file__).parents[4]`.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Preserve the monorepo layout under /srv:
#   /srv/apps/api/app/db/seed.py  ->  parents[4] == /srv
#   /srv/data/...
WORKDIR /srv

COPY apps/api/requirements.txt /srv/apps/api/requirements.txt
RUN pip install --no-cache-dir -r /srv/apps/api/requirements.txt

COPY apps/api /srv/apps/api
COPY data /srv/data

WORKDIR /srv/apps/api

EXPOSE 8000

# Migrations and the (idempotent) seed run on every boot, then the API starts.
CMD ["sh", "-c", "alembic upgrade head && python -m app.db.seed && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
