import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Cargar variables de entorno (API Key de Google)
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "Tema_2", "cv_analyzer", ".env"))

# 1. Cargar el documento PDF de forma relativa y portable
pdf_path = os.path.join(os.path.dirname(__file__), "Hoja De Vida - Personal.pdf")
if not os.path.exists(pdf_path):
    pdf_path = "Tema_3/Hoja De Vida - Personal.pdf"

loader = PyPDFLoader(pdf_path)
pages = loader.load()

# Dividir el texto en chunks más pequeños
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=100
)

chunks = text_splitter.split_documents(pages)

# 3. Pasar el texto al LLM (Gemini)
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.2)
summaries = []

i = 0
for chunk in chunks:
    if i > 5:
        break
    response = llm.invoke(f"Haz un resumen de los puntos mas importantes del siguiente texto: {chunk.page_content}")
    summaries.append(response.content)
    i += 1
    
print("Resúmenes de chunks:")
print(summaries)
print("-" * 50)

# Combinar resúmenes
final_summary_response = llm.invoke(f"combina y sintetiza estos resúmenes en un resumen coherente y completo: {' '.join(summaries)}")
final_summary = final_summary_response.content

print("Resumen final combinado:")
print(final_summary)  # Corregido: ya no llama a final_summary.content sobre un string