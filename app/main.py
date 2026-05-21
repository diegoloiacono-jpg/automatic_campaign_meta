from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes import campaigns, adsets, ads

app = FastAPI(title="Meta Campaign Manager")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(campaigns.router)
app.include_router(adsets.router)
app.include_router(ads.router)
