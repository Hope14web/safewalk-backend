from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.config import get_secret_key
from app.routers import auth, contacts


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    get_secret_key()
    yield


app = FastAPI(title="Safewalk API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(contacts.router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Safewalk backend is running!"}
