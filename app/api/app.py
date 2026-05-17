import os

from fastapi import FastAPI

from src.log.logging_config import clean_log

from app.api.routes.chat import router as chat_router


clean_log()

app = FastAPI(title="ai game")

app.include_router(chat_router)
