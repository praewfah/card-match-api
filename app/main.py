
from fastapi import FastAPI

from .db import engine
from .models import Base
from .routes.game import router as game_router
from .services.game_service import ensure_schema_created


app = FastAPI(title="Card-Match Game API")


@app.on_event("startup")
async def on_startup():
    await ensure_schema_created(engine)


# Routers
app.include_router(game_router)

