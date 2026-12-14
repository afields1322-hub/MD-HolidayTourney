# Mater Dei Christmas Tournament (MDCT) Stats & TER Tracker

Mobile-first web app for tracking high school boys basketball tournament stats, automated stat-sheet OCR via Gemini Vision, and live **Tournament Efficiency Rating (TER / aTER)** leaderboards.

## Stack
- **Backend:** FastAPI + SQLAlchemy 2.0 + PostgreSQL (single container)
- **Frontend:** React + Vite + Tailwind CSS (built & served statically by FastAPI on port `8080`)
- **OCR:** Google Gen AI SDK (`google-genai`, default model `gemini-4-hydrogen`, configurable via `GEMINI_MODEL`)
- **Hosting:** DigitalOcean App Platform (`$5/mo` shared container + `$7/mo` Dev Postgres DB)

## Deploy to DigitalOcean App Platform (5 Minutes)
1. Push this repo to GitHub.
2. In DigitalOcean Control Panel -> **Create -> App Platform**, connect your GitHub repo.
3. App Platform auto-detects `.do/app.yaml` and `Dockerfile`.
4. Set the two encrypted secrets in App Platform settings:
   - `GEMINI_API_KEY`: Your Google AI Studio API key
   - `ADMIN_PIN`: PIN for Joe's stat-upload / admin screen
5. Click **Create Resources** -> live HTTPS URL in ~3 minutes.

## Local Development
```bash
cp .env.example .env
docker compose up --build
# Open http://localhost:8080 (seeded with 2025 demo data when SEED_DEMO_DATA=true)
```

## Formula Verification Note (`HOME!H8`)
All TER/aTER math lives in `backend/app/scoring.py`:
- `factor` (`0.60`), `VOP` (`0.87`), `DRB%`, `32 min/game` dilution, and `aTER` (`TER + Wins` -> `TER + (13 - Place) / 3` with the halftime championship rule) are verified against the 2025 sheet.
- When you open `HOME!H8` in Google Sheets, double-check the single scaling constant in `compute_raw_ter()` (`scale=15.0` by default).

## Phase 2: Hudl Integration
`backend/app/adapters/hudl.py` implements the same `GameIngestAdapter` protocol as `photo_ocr.py`. Dropping in a Hudl CSV/API parser feeds directly into the existing validation screen and scoring engine.
