from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

# 1. TEKSTI YNË
teksti = """
Enea është një programues shqiptar që jeton në Francë.
Ai ndertoj AI me te fuqishem ne bote dhe ofroji nje siguri
maksimale per AI. Krijimi i tij ka ndryshuar boten dhe 
menyren si njerzit e shohin AI ne te ardhmen. 
"""

# 2. PRIT tekstin në pjesë
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
chunks = splitter.split_text(teksti)
print(f"✅ Teksti u pre në {len(chunks)} pjesë")

# 3. EMBEDDINGS
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 4. VECTOR DATABASE
db = Chroma.from_texts(chunks, embeddings)
print("✅ Vector database u krijua!")

# 5. PYETJE DIREKTE
llm = ChatGroq(model="llama-3.1-8b-instant")

pyetja = "Kush eshte Enea dhe cfare ndryshimi solli ne bote?"

# Kërko në database
rezultatet = db.similarity_search(pyetja, k=3)
konteksti = "\n".join([r.page_content for r in rezultatet])

# Dërgo te AI me kontekst
prompt = f"""Bazuar në këtë informacion:
{konteksti}

Përgjigju pyetjes: {pyetja}"""

pergjigje = llm.invoke(prompt)
print("\n🧠 Përgjigja:", pergjigje.content)