import json
import re
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from models.cv_model import AnalisisCV, HabilidadClave


def _es_error_cuota(error: Exception) -> bool:
    """Determina si un error se debe a límites de cuota o tasa de solicitudes."""
    error_str = str(error).lower()
    keywords = [
        "429", 
        "resource_exhausted", 
        "quota", 
        "rate limit", 
        "limite de solicitudes", 
        "límite de solicitudes", 
        "limite de tasa", 
        "límite de tasa"
    ]
    return any(kw in error_str for kw in keywords)


def _invocar_con_reintentos(modelo, mensajes, max_intentos=3, espera_segundos=15):
    """Invoca el modelo con reintentos automáticos si hay límite de tasa (429)."""
    for intento in range(max_intentos):
        try:
            return modelo.invoke(mensajes)
        except Exception as e:
            if _es_error_cuota(e):
                error_str = str(e).lower()
                # Si la cuota diaria está agotada (limit: 0), no tiene sentido esperar
                if "limit: 0" in error_str or "limit=0" in error_str:
                    raise RuntimeError(
                        "Se alcanzó el límite diario de solicitudes gratuitas de Google AI Studio (RESOURCE_EXHAUSTED). "
                        "Espera a que se restablezca la cuota diaria o configura una nueva clave API."
                    )
                
                if intento < max_intentos - 1:
                    print(f"⏳ Límite de tasa alcanzado. Esperando {espera_segundos}s (intento {intento + 1}/{max_intentos})...")
                    time.sleep(espera_segundos)
                    espera_segundos *= 2  # backoff exponencial
                else:
                    raise RuntimeError(
                        "Se alcanzó el límite de solicitudes gratuitas de Google AI Studio (429 RESOURCE_EXHAUSTED). "
                        "Espera unos minutos e intenta de nuevo."
                    )
            else:
                raise


def evaluar_candidato(texto_cv: str, descripcion_puesto: str) -> AnalisisCV:
    try:
        modelo = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0,
        )

        # --- Intento 1: with_structured_output ---
        try:
            modelo_estructurado = modelo.with_structured_output(AnalisisCV)
            resultado = _invocar_con_reintentos(modelo_estructurado, [
                SystemMessage(content=(
                    "Eres un experto reclutador senior con 15 años de experiencia en selección de talento tecnológico. "
                    "Analiza currículums de manera objetiva, profesional y constructiva. "
                    "Considera: experiencia laboral, habilidades técnicas, formación académica, coherencia profesional y potencial."
                )),
                HumanMessage(content=f"""Analiza este CV y evalúa el ajuste al puesto descrito.

DESCRIPCIÓN DEL PUESTO:
{descripcion_puesto}

CURRÍCULUM DEL CANDIDATO:
{texto_cv}

INSTRUCCIONES:
1. Extrae nombre completo, años de experiencia y educación.
2. Identifica 5-7 habilidades técnicas clave del puesto; indica si el candidato las tiene (presente=true/false).
3. Resume la experiencia relevante para el puesto.
4. Lista 3-5 fortalezas y 2-4 áreas de mejora.
5. Asigna porcentaje de ajuste (0-100): experiencia 40%, habilidades 35%, formación 15%, coherencia 10%.""")
            ])
            return resultado

        except Exception as e_struct:
            if _es_error_cuota(e_struct):
                raise  # propagar el error de cuota para manejo externo

            print(f"⚠️  structured_output falló, usando JSON directo: {e_struct}")

            # --- Intento 2: JSON manual ---
            prompt_json = f"""Eres un experto reclutador senior. Analiza el CV y devuelve ÚNICAMENTE un JSON válido, sin texto extra ni markdown.

Estructura requerida:
{{
  "nombre_candidato": "nombre completo",
  "experiencia_años": 3,
  "habilidades_clave": [
    {{"nombre": "Python", "presente": true}},
    {{"nombre": "SQL", "presente": false}}
  ],
  "education": "nivel educativo y especialización",
  "experiencia_relevante": "resumen de la experiencia más relevante al puesto",
  "fortalezas": ["fortaleza 1", "fortaleza 2", "fortaleza 3"],
  "areas_mejora": ["área 1", "área 2"],
  "porcentaje_ajuste": 75
}}

DESCRIPCIÓN DEL PUESTO:
{descripcion_puesto}

CV DEL CANDIDATO:
{texto_cv}

Responde SOLO con el JSON. El porcentaje_ajuste debe ser un entero entre 0 y 100."""

            respuesta = _invocar_con_reintentos(modelo, [HumanMessage(content=prompt_json)])
            texto_raw = respuesta.content.strip()

            # Buscar el bloque JSON en el texto de forma más robusta
            match = re.search(r'\{.*\}', texto_raw, re.DOTALL)
            if match:
                texto_limpio = match.group(0)
            else:
                texto_limpio = texto_raw

            datos = json.loads(texto_limpio)
            
            # Procesar habilidades
            habilidades_raw = datos.get("habilidades_clave", [])
            habilidades = []
            for h in habilidades_raw:
                if isinstance(h, dict) and "nombre" in h:
                    habilidades.append(
                        HabilidadClave(nombre=h["nombre"], presente=bool(h.get("presente", False)))
                    )

            try:
                porcentaje = int(datos.get("porcentaje_ajuste", 0))
            except (ValueError, TypeError):
                porcentaje = 0

            try:
                experiencia = int(datos.get("experiencia_años", 0))
            except (ValueError, TypeError):
                experiencia = 0

            return AnalisisCV(
                nombre_candidato=datos.get("nombre_candidato", "Desconocido"),
                experiencia_años=experiencia,
                habilidades_clave=habilidades,
                education=datos.get("education", "No especificada"),
                experiencia_relevante=datos.get("experiencia_relevante", ""),
                fortalezas=datos.get("fortalezas", []),
                areas_mejora=datos.get("areas_mejora", []),
                porcentaje_ajuste=porcentaje
            )

    except Exception as e:
        if _es_error_cuota(e):
            # Mensaje amigable para el usuario en la UI
            raise RuntimeError(
                f"⏳ Límite de solicitudes alcanzado en Google AI Studio (plan gratuito). "
                f"Detalles: {str(e)}"
            )
        print(f"ERROR REAL EN LA EVALUACIÓN: {e}")
        raise RuntimeError(f"Error al analizar el currículum con Inteligencia Artificial. Detalles: {str(e)}")