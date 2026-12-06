import os
import sqlite3

import pandas as pd
import streamlit as st
from openai import OpenAI

DB = os.getenv("DB_PATH", "/data/aire.db")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

st.set_page_config(page_title="Calidad del aire - Lima", page_icon="🌫️", layout="wide")
st.title("🌫️ Monitoreo de calidad del aire - Lima Norte")


def leer(n=200):
    try:
        conn = sqlite3.connect(DB)
        df = pd.read_sql("SELECT * FROM lecturas ORDER BY id DESC LIMIT ?", conn, params=(n,))
        conn.close()
        return df.sort_values("id")
    except Exception:
        return pd.DataFrame()


def nivel(pm25):
    if pm25 <= 25:
        return "🟢 Bueno"
    if pm25 <= 50:
        return "🟡 Moderado"
    if pm25 <= 75:
        return "🟠 Alto"
    return "🔴 Muy alto"


@st.fragment(run_every=3)
def panel():
    df = leer()
    if df.empty:
        st.info("Esperando datos de los sensores...")
        return
    df["hora"] = pd.to_datetime(df["hora"])
    ultimo = df.iloc[-1]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("PM2.5 (µg/m³)", ultimo["pm25"])
    c2.metric("Temperatura (°C)", ultimo["temperatura"])
    c3.metric("Humedad (%)", ultimo["humedad"])
    c4.metric("Nivel", nivel(ultimo["pm25"]))

    st.subheader("Evolución del PM2.5")
    st.line_chart(df.set_index("hora")["pm25"])

    st.subheader("Últimas lecturas")
    st.dataframe(df.tail(10).sort_values("id", ascending=False), use_container_width=True)


panel()

# ---------------- Asistente con IA ----------------
st.divider()
st.subheader("🤖 Asistente de calidad del aire")

SYSTEM = """Eres un asistente de salud ambiental para personas en Lima, Perú.
Recibirás lecturas de un sensor de calidad del aire entre las etiquetas <datos></datos>.

Reglas:
- Usa SOLO los datos entregados. Si no hay datos, dilo y no inventes valores.
- No des diagnósticos médicos. Ante síntomas graves, recomienda acudir a un centro de salud.
- Responde en español, en lenguaje simple.
- Referencia de PM2.5 (µg/m³): 0-25 bueno, 26-50 moderado, 51-75 alto, más de 75 muy alto.

Formato de respuesta:
**Estado actual:** una frase con el nivel y el valor de PM2.5.
**Tendencia:** sube, baja o estable, según las últimas lecturas.
**Recomendaciones:** 3 viñetas breves y concretas.
**Grupos sensibles:** una frase para niños, adultos mayores y personas con asma.
"""

if not os.getenv("OPENAI_API_KEY"):
    st.warning("Falta OPENAI_API_KEY en el archivo .env")
else:
    if "chat" not in st.session_state:
        st.session_state.chat = []

    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    pregunta = st.chat_input("Pregunta, por ejemplo: ¿puedo salir a correr ahora?")
    if pregunta:
        st.session_state.chat.append({"role": "user", "content": pregunta})
        with st.chat_message("user"):
            st.markdown(pregunta)

        recientes = leer(10)
        datos = recientes.to_csv(index=False) if not recientes.empty else "sin datos"
        mensajes = [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"<datos>\n{datos}\n</datos>"},
        ] + st.session_state.chat[-6:]

        with st.chat_message("assistant"):
            try:
                client = OpenAI()
                r = client.chat.completions.create(
                    model=MODEL, messages=mensajes, temperature=0.3
                )
                respuesta = r.choices[0].message.content
            except Exception as e:
                respuesta = f"No pude consultar la IA: {e}"
            st.markdown(respuesta)
        st.session_state.chat.append({"role": "assistant", "content": respuesta})
