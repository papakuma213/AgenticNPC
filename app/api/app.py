import os

from fastapi import FastAPI

from app.api.routes.chat import router as chat_router


app = FastAPI(title="ai game")

app.include_router(chat_router)
