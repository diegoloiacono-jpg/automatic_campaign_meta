from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.campaign import Campaign
from app.meta_client import get_ad_account
from app.config import AD_ACCOUNT_ID
from app.templates_config import templates

router = APIRouter()

OPTIMIZATION_GOALS = [
    "LINK_CLICKS",
    "REACH",
    "IMPRESSIONS",
    "LANDING_PAGE_VIEWS",
    "LEAD_GENERATION",
    "OFFSITE_CONVERSIONS",
]


@router.get("/adsets", response_class=HTMLResponse)
async def list_adsets(request: Request, campaign_id: str):
    account = get_ad_account()
    adsets = account.get_ad_sets(fields=[
        AdSet.Field.name,
        AdSet.Field.status,
        AdSet.Field.daily_budget,
        AdSet.Field.optimization_goal,
        AdSet.Field.campaign_id,
    ], params={"campaign_id": campaign_id})
    campaign = Campaign(campaign_id)
    campaign.remote_read(fields=[Campaign.Field.name])
    return templates.TemplateResponse(request, "adsets.html", {
        "adsets": adsets,
        "campaign_id": campaign_id,
        "campaign_name": campaign[Campaign.Field.name],
    })


@router.get("/adsets/new", response_class=HTMLResponse)
async def new_adset_form(request: Request, campaign_id: str):
    return templates.TemplateResponse(request, "adset_form.html", {
        "campaign_id": campaign_id,
        "optimization_goals": OPTIMIZATION_GOALS,
        "error": None,
    })


@router.post("/adsets/new")
async def create_adset(
    campaign_id: str = Form(...),
    name: str = Form(...),
    daily_budget: float = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(""),
    optimization_goal: str = Form(...),
    age_min: int = Form(18),
    age_max: int = Form(65),
    country: str = Form(...),
    status: str = Form(...),
):
    adset = AdSet(parent_id=AD_ACCOUNT_ID)
    params = {
        AdSet.Field.name: name,
        AdSet.Field.campaign_id: campaign_id,
        AdSet.Field.daily_budget: int(daily_budget * 100),  # convert to cents
        AdSet.Field.start_time: start_time,
        AdSet.Field.billing_event: AdSet.BillingEvent.impressions,
        AdSet.Field.optimization_goal: optimization_goal,
        AdSet.Field.targeting: {
            "age_min": age_min,
            "age_max": age_max,
            "geo_locations": {"countries": [country]},
        },
        AdSet.Field.status: status,
    }
    if end_time:
        params[AdSet.Field.end_time] = end_time
    adset.update(params)
    adset.remote_create()
    return RedirectResponse(url=f"/adsets?campaign_id={campaign_id}", status_code=303)
