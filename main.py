from fastapi import FastAPI
from pydantic import BaseModel
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# ================================
# FASTAPI APP
# ================================
app = FastAPI(title="AI API", description="API profesionale me AI", version="1.0")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ================================
# MODELI I TË DHËNAVE
# ================================
class Pyetja(BaseModel):
    teksti: str

class Pergjigja(BaseModel):
    pergjigja: str
    gjatesia: int

# ================================
# ENDPOINTS
# ================================

# Endpoint 1 — Testo nëse API funksionon
@app.get("/")
def home():
    return {"mesazh": "AI API funksionon!", "versioni": "1.0"}

# Endpoint 2 — Dërgo pyetje te AI
@app.post("/pyet")
def pyet_ai(pyetja: Pyetja):
    llm = ChatGroq(model="llama-3.1-8b-instant")
    pergjigja = llm.invoke(pyetja.teksti)
    
    return Pergjigja(
        pergjigja=pergjigja.content,
        gjatesia=len(pergjigja.content)
    )

# Endpoint 3 — Përkthe tekst
@app.post("/perkthe")
def perkthe(pyetja: Pyetja):
    llm = ChatGroq(model="llama-3.1-8b-instant")
    prompt = f"Përkthe këtë tekst në anglisht: {pyetja.teksti}"
    pergjigja = llm.invoke(prompt)
    
    return {"origjinali": pyetja.teksti, "perkthimi": pergjigja.content}