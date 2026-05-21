# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FastAPI web application for creating and managing Meta (Facebook) ad campaigns via the `facebook-business` SDK. The UI follows Meta's three-tier hierarchy: **Campaigns → Ad Sets → Ads**.

## Setup & Running

```bash
# Create and activate virtual environment (Windows)
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and fill in credentials
cp .env.example .env

# Run development server (hot reload)
uvicorn app.main:app --reload
# → http://localhost:8000
```

No build step, no test suite — this is a development-stage project.

## Required Environment Variables

Defined in `.env` (see `.env.example`):

| Variable | Description |
|---|---|
| `META_APP_ID` | Facebook App ID |
| `META_APP_SECRET` | Facebook App Secret |
| `META_ACCESS_TOKEN` | Long-lived user access token |
| `META_AD_ACCOUNT_ID` | Ad account ID in `act_XXXXXXXXX` format |

## Architecture

```
app/
  main.py          # FastAPI app init; mounts routes and static files
  config.py        # Loads .env via python-dotenv; exposes settings
  meta_client.py   # Initializes facebook-business SDK; returns AdAccount object
  routes/
    campaigns.py   # GET / (dashboard), GET/POST /campaigns/new
    adsets.py      # GET /adsets, GET/POST /adsets/new
    ads.py         # GET /ads, GET/POST /ads/new
  templates/       # Jinja2 HTML templates (base.html + one per route)
static/
  style.css        # Single stylesheet; Facebook blue (#1877f2) theme
```

**Request flow:** routes call `meta_client.get_ad_account()` → use the `facebook-business` SDK objects (`Campaign`, `AdSet`, `Ad`, `AdCreative`) → render Jinja2 templates with results or errors.

**Navigation is query-string-driven:** adsets are scoped to `?campaign_id=X`, ads to `?adset_id=X`. Forms pass these IDs through hidden fields.

## Key Meta SDK Details

- Campaign objectives: `TRAFFIC`, `LEADS`, `SALES`, `ENGAGEMENT`, etc.
- Buying types: `AUCTION` (default) or `RESERVED`
- Special ad categories: `NONE`, `EMPLOYMENT`, `HOUSING`, `CREDIT` (required for regulated content)
- Ad set optimization goals and billing event default to impressions
- Targeting: age range (18–65), country code list
- Ad creative requires: body copy, image URL, landing page URL, and link caption
