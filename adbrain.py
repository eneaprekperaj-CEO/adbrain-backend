import os
import re
import json
import requests
from bs4 import BeautifulSoup
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

def merr_reviews(url_produkti: str) -> list:
    
    asin_match = re.search(r'/dp/([A-Z0-9]{10})', url_produkti)
    if not asin_match:
        asin = url_produkti.strip()
    else:
        asin = asin_match.group(1)
    
    print(f"⏳ Duke marrë reviews për ASIN: {asin}")
    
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
            reviews_data = data.get("data", {}).get("reviews", [])
            
            for review in reviews_data:
                komenti = review.get("review_comment", "")
                titulli = review.get("review_title", "")
                yjet = review.get("review_star_rating", "")
                
                if komenti and len(komenti) > 20:
                    reviews.append(f"[{yjet} stars] {titulli}: {komenti}")
        
        if reviews:
            print(f"✅ {len(reviews)} reviews reale u gjetën!")
            return reviews
        else:
            print(f"⚠️ Status: {data.get('status')} — Reviews lista bosh")
            return ["Great product!", "Not worth the money.", "Changed my life!"]
            
    except Exception as e:
        print(f"⚠️ Error: {e}")
        return ["Great product!", "Not worth the money.", "Changed my life!"]

def analizo_reviews(reviews: list, emri_produktit: str) -> dict:
    llm = ChatGroq(model="llama-3.3-70b-versatile")
    reviews_text = "\n".join([f"- {r}" for r in reviews])
    prompt = f"""You are a world-class direct response copywriter and consumer psychologist with 15+ years experience writing winning Meta Ads for e-commerce products.

Your job is to deeply analyze these Amazon customer reviews for "{emri_produktit}" and extract REAL psychological insights that can be used to create high-converting Meta Ads.

REVIEWS TO ANALYZE:
{reviews_text}

INSTRUCTIONS:
- Extract EXACT emotions, words, and phrases customers use
- Find the REAL pain before finding the product
- Find what they REALLY want (deeper than the product itself)
- Identify hidden fears they would never say out loud
- Find the transformation they are seeking
- Create hooks that would STOP someone scrolling on Facebook/Instagram
- Be SPECIFIC, not generic. Use "I finally sleep through the night" not "better sleep"

Return ONLY valid JSON, no other text:
{{
    "avatar": {{
        "age": "specific age range",
        "gender": "primary gender with %",
        "situation": "very specific life situation in 2 sentences"
    }},
    "avis_positifs": [
        "specific positive result customers mentioned",
        "specific positive result customers mentioned",
        "specific positive result customers mentioned"
    ],
    "avis_negatifs": [
        "specific complaint with context",
        "specific complaint with context",
        "specific complaint with context"
    ],
    "reves": [
        "deep desire behind the purchase",
        "deep desire behind the purchase",
        "deep desire behind the purchase"
    ],
    "peurs": [
        "specific fear with emotional context",
        "specific fear with emotional context",
        "specific fear with emotional context"
    ],
    "pensees_cachees": [
        "thought they have but would never say publicly",
        "thought they have but would never say publicly"
    ],
    "objections": [
        "real objection before buying with context",
        "real objection before buying with context",
        "real objection before buying with context"
    ],
    "hooks": [
        "Pattern interrupt hook — shocking or unexpected",
        "Pain agitation hook — twist the knife on their problem",
        "Dream outcome hook — paint the transformation",
        "Social proof hook — use customer language",
        "Curiosity hook — make them need to know more"
    ],
    "angles": [
        "Angle 1: name + one sentence why this angle wins",
        "Angle 2: name + one sentence why this angle wins",
        "Angle 3: name + one sentence why this angle wins"
    ],
    "verdict": "TEST or SKIP",
    "arsyeja_verdict": "specific reason based on review sentiment and market demand"
}}"""
    pergjigja = llm.invoke(prompt)
    try:
        teksti = pergjigja.content
        json_match = re.search(r'\{.*\}', teksti, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except:
        pass
    return {"error": "Nuk u analizua saktë"}

def printo_rezultatin(data: dict, emri: str):
    print("\n" + "="*60)
    print(f"🧠 ADBRAIN ANALIZA — {emri.upper()}")
    print("="*60)
    if "error" in data:
        print(f"❌ Error: {data['error']}")
        return
    avatar = data.get('avatar', {})
    print(f"\n👤 AVATAR KLIENTI:")
    print(f"   Age: {avatar.get('age', 'N/A')}")
    print(f"   Gender: {avatar.get('gender', 'N/A')}")
    print(f"   Situation: {avatar.get('situation', 'N/A')}")
    print(f"\n✅ AVIS POSITIFS:")
    for item in data.get('avis_positifs', []):
        print(f"   • {item}")
    print(f"\n❌ AVIS NÉGATIFS:")
    for item in data.get('avis_negatifs', []):
        print(f"   • {item}")
    print(f"\n💭 RÊVES:")
    for item in data.get('reves', []):
        print(f"   • {item}")
    print(f"\n😰 PEURS:")
    for item in data.get('peurs', []):
        print(f"   • {item}")
    print(f"\n🤫 PENSÉES CACHÉES:")
    for item in data.get('pensees_cachees', []):
        print(f"   • {item}")
    print(f"\n🚫 OBJECTIONS:")
    for item in data.get('objections', []):
        print(f"   • {item}")
    print(f"\n🎣 HOOKS PËR META ADS:")
    for i, hook in enumerate(data.get('hooks', []), 1):
        print(f"   {i}. {hook}")
    print(f"\n🎯 ANGLES:")
    for angle in data.get('angles', []):
        print(f"   • {angle}")
    verdict = data.get('verdict', 'N/A')
    emoji = "✅" if verdict == "TEST" else "❌"
    print(f"\n{emoji} VERDICT: {verdict}")
    print(f"   {data.get('arsyeja_verdict', '')}")
    print("="*60)

if __name__ == "__main__":
    print("🧠 ADBRAIN — Product Intelligence AI")
    print("━"*40)
    url = input("\nFut URL të produktit Amazon: ").strip()
    emri = input("Emri i produktit: ").strip()
    print("\n⏳ Duke analizuar...")
    reviews = merr_reviews(url)
    print("🤖 AI po analizon...")
    rezultati = analizo_reviews(reviews, emri)
    printo_rezultatin(rezultati, emri)