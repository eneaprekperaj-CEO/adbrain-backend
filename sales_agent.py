from crewai import Agent, Task, Crew, LLM
import os
from dotenv import load_dotenv

load_dotenv()

llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# ================================
# INFORMACIONI I KLIENTIT
# ================================
klienti = {
    "emri": "Artan Hoxha",
    "kompania": "TechShqip Solutions",
    "industria": "Software Development",
    "problemi": "Ka shumë klientë por nuk ka kohë t'i menaxhojë të gjithë",
    "madhesia": "20 punonjës",
    "lokacioni": "Tiranë, Shqipëri"
}

# ================================
# AGENTËT
# ================================
researcher = Agent(
    role="Client Researcher",
    goal="Analizo klientin dhe gjej pain points kryesore",
    backstory="""Ti je ekspert në analizën e bizneseve dhe klientëve.
    Kupton problemet e tyre dhe gjen mundësi për t'i ndihmuar.""",
    llm=llm,
    verbose=True
)

strategist = Agent(
    role="Sales Strategist", 
    goal="Krijo strategji shitjeje të personalizuar për klientin",
    backstory="""Ti je një sales strategist me 15 vjet eksperiencë.
    Di si të prezantosh produktin e duhur për problemin e duhur.""",
    llm=llm,
    verbose=True
)

copywriter = Agent(
    role="Email Copywriter",
    goal="Shkruaj email shitjeje që marrin përgjigje",
    backstory="""Ti je copywriter ekspert i specializuar në email marketing B2B.
    Shkruan email-e të shkurtra, personale dhe bindëse që njerëzit i lexojnë.""",
    llm=llm,
    verbose=True
)

# ================================
# DETYRAT
# ================================
detyre_research = Task(
    description=f"""Analizo këtë klient dhe gjej pain points kryesore:
    
    Emri: {klienti['emri']}
    Kompania: {klienti['kompania']}
    Industria: {klienti['industria']}
    Problemi kryesor: {klienti['problemi']}
    Madhësia: {klienti['madhesia']}
    Lokacioni: {klienti['lokacioni']}
    
    Gjej:
    1. Cilat janë 3 problemet kryesore që ka ky biznes?
    2. Si mund ta ndihmojë AI automatizimi?
    3. Çfarë rezultatesh konkrete mund të presë?""",
    expected_output="Analizë e detajuar e problemeve dhe mundësive",
    agent=researcher
)

detyre_strategji = Task(
    description=f"""Bazuar në analizën e klientit {klienti['emri']}:
    
    Krijo një strategji shitjeje që:
    1. Fokusohet në problemin kryesor të tij
    2. Prezanton vlerën konkrete të produktit tonë (AI automation)
    3. Përfshin një offer të qartë dhe specifike
    4. Ka një Call-to-Action të fortë
    
    Produkti ynë: AI Agent System që automatikon menaxhimin e klientëve""",
    expected_output="Strategji shitjeje e qartë me offer konkrete",
    agent=strategist
)

detyre_email = Task(
    description=f"""Shkruaj një email shitjeje profesionale për {klienti['emri']} nga {klienti['kompania']}.
    
    Rregullat:
    - Maximum 150 fjalë — të shkurtër dhe direkt
    - Fillo me emrin e tij — personal
    - Mention problemin e tij specifik
    - Ofro zgjidhje konkrete me AI
    - Një Call-to-Action të qartë (meeting 15 minuta)
    - Ton profesional por miqësor
    - Shkruaj në shqip""",
    expected_output="Email profesionale dhe bindëse maksimum 150 fjalë",
    agent=copywriter
)

# ================================
# CREW
# ================================
crew = Crew(
    agents=[researcher, strategist, copywriter],
    tasks=[detyre_research, detyre_strategji, detyre_email],
    verbose=True
)

print("🚀 Sales Agent po analizon klientin...\n")
rezultati = crew.kickoff()

print("\n" + "="*50)
print("📧 EMAIL FINAL PËR KLIENTIN:")
print("="*50)
print(rezultati)