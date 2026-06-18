import os
import re
import json
import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AdBrain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProduktInput(BaseModel):
    url: str
    emri: str

def merr_reviews(url_produkti: str) -> list:
    asin_match = re.search(r'/dp/([A-Z0-9]{10})', url_produkti)
    if not asin_match:
        asin = url_produkti.strip()
    else:
        asin = asin_match.group(1)
    
    rapidapi_key = os.getenv("RAPIDAPI_KEY")
    url = "https://real-time-amazon-data.p.rapidapi.com/product-reviews"
    headers = {
        "x-rapidapi-key": rapidapi_key,
        "x-rapidapi-host": "real-time-amazon-data.p.rapidapi.com"
    }
    params = {
        "asin": asin,
        "country": "US",
        "sort_by": "TOP_REVIEWS",
        "star_rating": "ALL",
        "verified_purchases_only": "false",
        "images_or_videos_only": "false",
        "current_format_only": "false"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        reviews = []
        if data.get("status") == "OK":
            for review in data.get("data", {}).get("reviews", []):
                komenti = review.get("review_comment", "")
                titulli = review.get("review_title", "")
                yjet = review.get("review_star_rating", "")
                if komenti and len(komenti) > 20:
                    reviews.append(f"[{yjet} stars] {titulli}: {komenti}")
        return reviews if reviews else ["Great product!", "Not worth the money."]
    except:
        return ["Great product!", "Not worth the money."]

def analizo_reviews(reviews: list, emri_produktit: str) -> dict:
    llm = ChatGroq(model="llama-3.3-70b-versatile")
    reviews_text = "\n".join([f"- {r}" for r in reviews])
    prompt = f"""You are a world-class direct response copywriter and consumer psychologist with 15+ years experience writing winning Meta Ads for e-commerce products.

Analyze these Amazon reviews for "{emri_produktit}" and extract psychological insights for high-converting Meta Ads.

REVIEWS:
{reviews_text}

Return ONLY valid JSON:
{{
    "avatar": {{
        "age": "specific age range",
        "gender": "primary gender with %",
        "situation": "very specific life situation in 2 sentences"
    }},
    "avis_positifs": ["result 1", "result 2", "result 3"],
    "avis_negatifs": ["complaint 1", "complaint 2", "complaint 3"],
    "reves": ["deep desire 1", "deep desire 2", "deep desire 3"],
    "peurs": ["fear 1", "fear 2", "fear 3"],
    "pensees_cachees": ["hidden thought 1", "hidden thought 2"],
    "objections": ["objection 1", "objection 2", "objection 3"],
    "hooks": [
        "Pattern interrupt hook",
        "Pain agitation hook",
        "Dream outcome hook",
        "Social proof hook",
        "Curiosity hook"
    ],
    "angles": [
        "Angle 1: name + why it wins",
        "Angle 2: name + why it wins",
        "Angle 3: name + why it wins"
    ],
    "verdict": "TEST or SKIP",
    "arsyeja_verdict": "specific reason"
}}"""
    
    pergjigja = llm.invoke(prompt)
    try:
        teksti = pergjigja.content
        json_match = re.search(r'\{.*\}', teksti, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except:
        pass
    return {"error": "Analiza dështoi"}
from pytrends.request import TrendReq

def merr_trends(emri_produktit: str) -> dict:
    try:
        pytrends = TrendReq(hl='en-US', tz=360)
        pytrends.build_payload([emri_produktit], timeframe='today 3-m')
        data = pytrends.interest_over_time()
        
        if data.empty:
            return {"trend": "N/A", "score": 0, "drejtimi": "neutral"}
        
        vlerat = data[emri_produktit].tolist()
        score_tani = vlerat[-1]
        score_para = vlerat[0]
        
        if score_tani > score_para * 1.2:
            drejtimi = "📈 Po rritet"
        elif score_tani < score_para * 0.8:
            drejtimi = "📉 Po bie"
        else:
            drejtimi = "➡️ Stabil"
        
        return {
            "score": score_tani,
            "drejtimi": drejtimi,
            "peak": max(vlerat),
            "vlerat": vlerat[-10:]
        }
    except Exception as e:
        return {"trend": "N/A", "score": 0, "drejtimi": "N/A", "error": str(e)}
@app.get("/")
def home():
    return {"mesazh": "AdBrain API funksionon!"}
@app.post("/analizo")
def analizo(produkt: ProduktInput):
    reviews = merr_reviews(produkt.url)
    rezultati = analizo_reviews(reviews, produkt.emri)
    rezultati["reviews_count"] = len(reviews)
    rezultati["trends"] = merr_trends(produkt.emri)
    return rezultati