import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from database import engine, get_db, Base
from models import URL
from fastapi.responses import FileResponse
from encoding import encode_base62

Base.metadata.create_all(bind=engine)
app=FastAPI(title="URL Shortener")
BASE_HOST=os.getenv("BASE_HOST", "http://localhost:8000")

class ShortenRequest(BaseModel):
    long_url: HttpUrl
class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    long_url: str

@app.get("/health")
def health():
    return {"status":"ok"}
@app.post("/shorten", response_model=ShortenResponse)
def create_short_url(payload:ShortenRequest, db: Session=Depends(get_db)):
    new_url=URL(long_url=str(payload.long_url))
    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    new_url.short_code=encode_base62(new_url.id)
    db.commit()

    return ShortenResponse(
        short_code=new_url.short_code,
        short_url=f"{BASE_HOST}/{new_url.short_code}",
        long_url=new_url.long_url
    )
@app.get("/{short_code}")
def redirect_to_long_url(short_code: str, db: Session=Depends(get_db)):
    url_entry=db.query(URL).filter(URL.short_code==short_code).first()
    if not url_entry:
        raise HTTPException(status_code=404, detail="short URL not found")
    return RedirectResponse(url=url_entry.long_url)

@app.get("/", response_class=FileResponse)
def homepage():
    return "static/index.html"
