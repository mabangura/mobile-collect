# Deploy to Render

1) Push this repo to GitHub with `render.yaml` at the repo root.
2) In Render: **Blueprints → New Blueprint Instance** → select the repo.
3) When prompted for **dcp-portal** env vars set:
   - `CENTRAL_BASE_URL`
   - `CENTRAL_AUTH_SCHEME` (Bearer or Basic)
   - `CENTRAL_TOKEN`
4) Create the instance. Render provisions:
   - Web: dcp-portal
   - Private: dcp-cleaner, dcp-importer, dcp-integrations
5) Visit the portal URL:
   - Cleaner docs: `/api/cleaner/docs`
   - Import UI: `/import`
   - Merge UI: `/datasets/merge`
