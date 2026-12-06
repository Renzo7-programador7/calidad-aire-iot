import json
import os
import sqlite3
import time

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
DB = os.getenv("DB_PATH", "/data/aire.db")

conn = sqlite3.connect(DB, check_same_thread=False)
conn.execute("PRAGMA journal_mode=WAL")
conn.execute(
    """CREATE TABLE IF NOT EXISTS lecturas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sensor TEXT, zona TEXT, pm25 REAL,
        temperatura REAL, humedad REAL, hora TEXT)"""
)
conn.commit()


def on_connect(client, userdata, flags, reason_code, properties):
    print("Conectado al broker MQTT", flush=True)
    client.subscribe("aire/#")


def on_message(client, userdata, msg):
    d = json.loads(msg.payload)
    conn.execute(
        "INSERT INTO lecturas (sensor, zona, pm25, temperatura, humedad, hora) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (d["sensor"], d["zona"], d["pm25"], d["temperatura"], d["humedad"], d["hora"]),
    )
    conn.commit()
    print("Guardado:", d, flush=True)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

while True:
    try:
        client.connect(BROKER, PORT)
        break
    except Exception:
        print("Esperando al broker MQTT...", flush=True)
        time.sleep(2)

client.loop_forever()
