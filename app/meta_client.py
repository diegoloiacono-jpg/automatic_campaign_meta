from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from app.config import APP_ID, APP_SECRET, ACCESS_TOKEN, AD_ACCOUNT_ID

FacebookAdsApi.init(APP_ID, APP_SECRET, ACCESS_TOKEN)

def get_ad_account() -> AdAccount:
    return AdAccount(AD_ACCOUNT_ID)
