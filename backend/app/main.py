from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime,timedelta
import requests
from bs4 import BeautifulSoup

from .database import SessionLocal,engine
from .models import Base,WishlistItem

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
CORSMiddleware,
allow_origins=["*"],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message":"PensaBem API running"}

@app.get("/calculate")
def calculate(price:float,salary:float,hours_month:int):

    hourly = salary / hours_month

    hours_needed = round(price/hourly,2)

    days_needed = round(hours_needed/8,2)

    percent = round((price/salary)*100,2)

    return{
        "hours":hours_needed,
        "days":days_needed,
        "percent_salary":percent
    }

@app.post("/wishlist")
def add_wishlist(name:str,price:float):

    db = SessionLocal()

    item = WishlistItem(name=name,price=price)

    db.add(item)

    db.commit()

    db.refresh(item)

    return item

@app.get("/wishlist")
def get_wishlist():

    db = SessionLocal()

    items = db.query(WishlistItem).all()

    return items

@app.get("/stats")
def stats():

    db = SessionLocal()

    items = db.query(WishlistItem).all()

    saved = sum([item.price for item in items])

    return{
        "money_saved":saved,
        "items":len(items)
    }

@app.get("/scrape")
def scrape(url:str):

    headers = {
        "User-Agent":"Mozilla/5.0"
    }

    page = requests.get(url,headers=headers)

    soup = BeautifulSoup(page.text,"html.parser")

    title = soup.title.string if soup.title else "Produto"

    price = None

    for tag in soup.find_all("span"):

        text = tag.get_text()

        if "€" in text:

            price = text

            break

    return{
        "name":title,
        "price":price
    }