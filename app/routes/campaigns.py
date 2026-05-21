from typing import Annotated
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from facebook_business.adobjects.campaign import Campaign
from facebook_business.exceptions import FacebookRequestError
from app.meta_client import get_ad_account
from app.config import AD_ACCOUNT_ID
from app.templates_config import templates

router = APIRouter()

OBJECTIVES = [
    "OUTCOME_TRAFFIC",
    "OUTCOME_LEADS",
    "OUTCOME_SALES",
    "OUTCOME_ENGAGEMENT",
    "OUTCOME_APP_PROMOTION",
    "OUTCOME_AWARENESS",
]

SPECIAL_AD_CATEGORIES = [
    "NONE",
    "EMPLOYMENT",
    "HOUSING",
    "CREDIT",
    "ISSUES_ELECTIONS_POLITICS",
]


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    account = get_ad_account()
    campaigns = account.get_campaigns(fields=[
        Campaign.Field.name,
        Campaign.Field.objective,
        Campaign.Field.status,
        Campaign.Field.effective_status,
    ])
    return templates.TemplateResponse(request, "index.html", {
        "campaigns": campaigns,
    })


@router.get("/campaigns/new", response_class=HTMLResponse)
async def new_campaign_form(request: Request):
    return templates.TemplateResponse(request, "campaign_form.html", {
        "objectives": OBJECTIVES,
        "special_ad_categories": SPECIAL_AD_CATEGORIES,
        "error": None,
    })


@router.post("/campaigns/new", response_class=HTMLResponse)
async def create_campaign(
    request: Request,
    name: str = Form(...),
    objective: str = Form(...),
    buying_type: str = Form(...),
    status: str = Form(...),
    special_ad_categories: Annotated[list[str], Form()] = [],
    is_adset_budget_sharing_enabled: str = Form("false"),
):
    try:
        account = get_ad_account()
        account.create_campaign(
            fields=[],
            params={
                Campaign.Field.name: name,
                Campaign.Field.objective: objective,
                Campaign.Field.buying_type: buying_type,
                Campaign.Field.status: status,
                Campaign.Field.special_ad_categories: special_ad_categories or ["NONE"],
                "is_adset_budget_sharing_enabled": is_adset_budget_sharing_enabled == "true",
            }
        )
        return RedirectResponse(url="/", status_code=303)
    except FacebookRequestError as e:
        return templates.TemplateResponse(request, "campaign_form.html", {
            "objectives": OBJECTIVES,
            "special_ad_categories": SPECIAL_AD_CATEGORIES,
            "error": e.api_error_message(),
        }, status_code=400)
