import os
import sqlite3
import time

import pandas as pd
import streamlit as st

DB = os.getenv("DB_PATH", "/data/aire.db")

st.set_page_config(page_title="Calidad del aire - Lima", page_icon="🌫️", layout="wide")
st.title("🌫️ Monitoreo de calidad del aire - Lima Norte")


def nivel(pm25):
    if pm25 <= 25:
        return "🟢 Bueno"
    if pm25 <= 50:
        return "🟡 Moderado"
    if pm25 <= 75:
        return "🟠 Dañino para grupos sensibles"
    return "🔴 Dañino"


try:
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM lecturas ORDER BY id DESC LIMIT 200", conn)
    conn.close()
except Exception:
    df = pd.DataFrame()

if df.empty:
    st.info("Esperando datos de los sensores...")
else:
    df = df.sort_values("id")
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

time.sleep(3)
st.rerun()
