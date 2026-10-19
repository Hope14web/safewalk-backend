from fastapi import FastAPI
from app.database import engine, Base
from app.database import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Safewalk API")

@app.get("/")
def read_root():
  return {"message": "Safewalk backend is running!"}
