from fastapi import FastAPI
from app.database import engine, Base
from app import models
from app.routers import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Safewalk API")

app.include_router(auth.router)

@app.get("/")
def read_root():
  return {"message": "Safewalk backend is running!"}
