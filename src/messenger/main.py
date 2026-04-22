from fastapi import FastAPI
from webhook import router as webhook_router

app = FastAPI(title="VNS Messenger AI Bot")
app.include_router(webhook_router)
