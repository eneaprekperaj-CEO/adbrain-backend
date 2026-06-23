from crewai import Agent, Task, Crew, LLM
import os
from dotenv import load_dotenv

load_dotenv()

# ================================
# LLM — mënyrë e re për CrewAI
# ================================
llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# ================================
# AGENTËT
# ================================
researcher = Agent(
    role="Researcher",
    goal="Kërko dhe gjej informacion të detajuar për temën e dhënë",
    backstory="""Ti je një researcher ekspert me 10 vjet eksperiencë.
    Gjen informacion të saktë dhe të detajuar për çdo temë.""",
    llm=llm,
    verbose=True
)

analyst = Agent(
    role="Analyst",
    goal="Analizo informacionin dhe gjej insights të rëndësishme",
    backstory="""Ti je një analist biznesesh me eksperiencë në AI dhe tech.
    Transformon informacionin në insights praktike.""",
    llm=llm,
    verbose=True
)

writer = Agent(
    role="Writer",
    goal="Shkruaj raporte të qarta dhe profesionale",
    backstory="""Ti je një shkrimtar profesional i specializuar në tech dhe biznes.
    Krijon raporte të qarta që edhe jo-teknikët i kuptojnë.""",
    llm=llm,
    verbose=True
)

# ================================
# DETYRAT
# ================================
detyre_research = Task(
    description="""Kërko informacion të detajuar për:
    'Si po ndryshon AI industrinë e biznesit në 2025-2026?'
    Gjej të paktën 5 pika kryesore me shembuj konkretë.""",
    expected_output="Listë e detajuar me 5 pika kryesore dhe shembuj",
    agent=researcher
)

detyre_analiza = Task(
    description="""Bazuar në research-in e mëparshëm:
    Analizo cilat janë 3 opportunitetet më të mira për startup-et e reja AI.
    Fokusohu në mundësi praktike dhe reale.""",
    expected_output="Analizë e 3 opportuniteteve me pros dhe cons",
    agent=analyst
)

detyre_raport = Task(
    description="""Shkruaj një raport profesional dhe të shkurtër bazuar në
    research-in dhe analizën e mëparshme.
    Formati: Titull, Përmbledhje, Gjetjet Kryesore, Rekomandime""",
    expected_output="Raport i strukturuar dhe profesional",
    agent=writer
)

# ================================
# CREW
# ================================
crew = Crew(
    agents=[researcher, analyst, writer],
    tasks=[detyre_research, detyre_analiza, detyre_raport],
    verbose=True
)

print("🚀 Ekipi AI po fillon punën...\n")
rezultati = crew.kickoff()
print("\n" + "="*50)
print("📊 RAPORTI FINAL:")
print("="*50)
print(rezultati)