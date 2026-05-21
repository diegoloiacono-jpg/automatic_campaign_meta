from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.adset import AdSet
from app.meta_client import get_ad_account
from app.config import AD_ACCOUNT_ID
from app.templates_config import templates

router = APIRouter()


@router.get("/ads", response_class=HTMLResponse)
async def list_ads(request: Request, adset_id: str):
    account = get_ad_account()
    ads = account.get_ads(fields=[
        Ad.Field.name,
        Ad.Field.status,
        Ad.Field.effective_status,
        Ad.Field.adset_id,
    ], params={"adset_id": adset_id})
    adset = AdSet(adset_id)
    adset.remote_read(fields=[AdSet.Field.name, AdSet.Field.campaign_id])
    return templates.TemplateResponse(request, "ads.html", {
        "ads": ads,
        "adset_id": adset_id,
        "adset_name": adset[AdSet.Field.name],
        "campaign_id": adset[AdSet.Field.campaign_id],
    })


@router.get("/ads/new", response_class=HTMLResponse)
async def new_ad_form(request: Request, adset_id: str):
    return templates.TemplateResponse(request, "ad_form.html", {
        "adset_id": adset_id,
        "error": None,
    })


@router.post("/ads/new")
async def create_ad(
    adset_id: str = Form(...),
    name: str = Form(...),
    page_id: str = Form(...),
    message: str = Form(...),
    link: str = Form(...),
    image_url: str = Form(...),
    status: str = Form(...),
):
    creative = AdCreative(parent_id=AD_ACCOUNT_ID)
    creative.update({
        AdCreative.Field.name: f"{name} - Creative",
        AdCreative.Field.object_story_spec: {
            "page_id": page_id,
            "link_data": {
                "message": message,
                "link": link,
                "picture": image_url,
            },
        },
    })
    creative.remote_create()

    ad = Ad(parent_id=AD_ACCOUNT_ID)
    ad.update({
        Ad.Field.name: name,
        Ad.Field.adset_id: adset_id,
        Ad.Field.creative: {"creative_id": creative["id"]},
        Ad.Field.status: status,
    })
    ad.remote_create()
    return RedirectResponse(url=f"/ads?adset_id={adset_id}", status_code=303)
