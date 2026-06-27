import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI

# Cargar variables de entorno (API Key de Google)
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "cv_analyzer", ".env"))


class AnalisisTexto(BaseModel):
    resumen: str = Field(description="Resumen breve del texto.")
    sentimiento: str = Field(description="Sentimiento del texto (Positivo, neutro o negativo).")


# Usar Gemini en lugar de ChatOpenAI
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.6)

structured_llm = llm.with_structured_output(AnalisisTexto)

texto_prueba = "Me encantó la nueva película de acción, tiene muchos efectos especiales y es muy entretenida."

resultado = structured_llm.invoke(f"Analiza el siguiente texto: {texto_prueba}")

print(resultado.model_dump_json())