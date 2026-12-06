import os
import sqlite3
import time
import urllib.parse
import urllib.request

from openai import OpenAI

DB = os.getenv("DB_PATH", "/data/aire.db")
TOKEN = os.getenv("TELEGRAM_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
UMBRAL = float(os.getenv("UMBRAL_PM25", "60"))
ESPERA = int(os.getenv("ESPERA_SEG", "300"))
MODELO = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def enviar(texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    datos = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": texto}).encode()
    urllib.request.urlopen(url, datos, timeout=15)


def ultima_lectura():
    try:
        conn = sqlite3.connect(DB)
        fila = conn.execute(
            "SELECT zona, pm25, temperatura, humedad, hora "
            "FROM lecturas ORDER BY id DESC LIMIT 1"
        ).fetchone()
        conn.close()
        return fila
    except Exception:
        return None


def redactar(zona, pm25, hora):
    base = (
        f"ALERTA: PM2.5 en {zona} = {pm25} ug/m3 (umbral {UMBRAL}). "
        "Evita ejercicio al aire libre y usa mascarilla si sales."
    )
    if not os.getenv("OPENAI_API_KEY"):
        return base
    try:
        r = OpenAI().chat.completions.create(
            model=MODELO,
            temperature=0.3,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Redactas alertas breves de calidad del aire para Lima, Peru. "
                        "Maximo 3 lineas, espanol simple, sin diagnosticos medicos. "
                        "Incluye el valor de PM2.5 y una recomendacion concreta."
                    ),
                },
                {
                    "role": "user",
                    "content": f"<datos>zona={zona}; pm25={pm25}; hora={hora}</datos>",
                },
            ],
        )
        return "🚨 " + r.choices[0].message.content.strip()
    except Exception as e:
        print("IA no disponible:", e, flush=True)
        return base


if not TOKEN or not CHAT_ID:
    print("Faltan TELEGRAM_TOKEN o TELEGRAM_CHAT_ID en el .env", flush=True)
    while True:
        time.sleep(3600)

try:
    enviar("✅ Bot de alertas de calidad del aire activo")
except Exception as e:
    print("No se pudo enviar el mensaje de inicio:", e, flush=True)

ultimo_envio = 0
while True:
    fila = ultima_lectura()
    if fila:
        zona, pm25, temp, hum, hora = fila
        if pm25 >= UMBRAL and time.time() - ultimo_envio > ESPERA:
            try:
                enviar(redactar(zona, pm25, hora))
                ultimo_envio = time.time()
                print("Alerta enviada:", pm25, flush=True)
            except Exception as e:
                print("Error al enviar:", e, flush=True)
    time.sleep(5)
