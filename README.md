# DataCollect Pro (Render-Ready)

This is a Render-ready scaffold for **DataCollect Pro**:
- Next.js portal (ODK-compatible UI)
- Cleaner (FastAPI + pandas)
- Importer (FastAPI; CSV import & dataset merge)
- Integrations (FastAPI; webhooks, Google Sheets stub, RapidPro stub)

## Local (Docker) quick start
```
cd ops
cp .env.example .env
./bootstrap.sh
```
Open http://localhost:8080

## Render deploy
See `docs/deploy_render.md` and `render.yaml`.
