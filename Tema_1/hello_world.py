import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Cargar variables de entorno del proyecto
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "Tema_2", "cv_analyzer", ".env"))

# Usar Gemini en lugar de ChatOpenAI
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)

pregunta = "¿En qué año llegó el ser humano a la luna por primera vez?"

respuesta = llm.invoke(pregunta)
print("Respuesta:", respuesta.content)