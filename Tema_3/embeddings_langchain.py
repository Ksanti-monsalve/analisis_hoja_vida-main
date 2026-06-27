import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import numpy as np

# Cargar variables de entorno (API Key de Google)
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "Tema_2", "cv_analyzer", ".env"))

# Usar GoogleGenerativeAIEmbeddings (Gemini) en lugar de OpenAIEmbeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")

texto1 = "La capital de Francia es París."
texto2 = "París es un nombre común para mascotas."

vec1 = embeddings.embed_query(texto1)
vec2 = embeddings.embed_query(texto2)

print(f"Dimensión de los vectores: {len(vec1)}")

cos_sim = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

print(f"Similitud coseno entre vec1 y vec2: {cos_sim:.3f}")