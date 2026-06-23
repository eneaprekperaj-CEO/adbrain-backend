from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv

load_dotenv()

print("📄 Duke ngarkuar PDF...")

# 1. NGARKO PDF-në
loader = PyPDFLoader("kompania.pdf.pdf")
dokumentet = loader.load()
print(f"✅ PDF u ngarkua — {len(dokumentet)} faqe")

# 2. PRIT në copa
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(dokumentet)
print(f"✅ U pre në {len(chunks)} pjesë")

# 3. EMBEDDINGS + DATABASE
print("🧠 Duke krijuar vector database...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
db = Chroma.from_documents(chunks, embeddings)
print("✅ Database u krijua!")

# 4. CHAT me dokumentin
llm = ChatGroq(model="llama-3.1-8b-instant")

print("\n" + "="*50)
print("💬 CHAT ME DOKUMENTIN TËND")
print("="*50)
print("Shkruaj 'exit' për të dalë\n")

while True:
    pyetja = input("Ti: ")
    
    if pyetja.lower() == "exit":
        print("Mirupafshim!")
        break
    
    # Kërko në PDF
    rezultatet = db.similarity_search(pyetja, k=3)
    konteksti = "\n".join([r.page_content for r in rezultatet])
    
    # Dërgo te AI
    prompt = f"""Bazuar në dokumentin e kompanisë:

{konteksti}

Përgjigju pyetjes: {pyetja}
Përgjigju shkurt dhe saktë."""

    pergjigje = llm.invoke(prompt)
    print(f"\n🤖 AI: {pergjigje.content}\n")