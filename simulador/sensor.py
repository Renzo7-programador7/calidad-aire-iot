import json
import os
import random
import time
from datetime import datetime

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "aire/lima/sensor1"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

while True:
    try:
        client.connect(BROKER, PORT)
        break
    except Exception:
        print("Esperando al broker MQTT...")
        time.sleep(2)

client.loop_start()
pm25 = 25.0

while True:
    pm25 = max(5.0, min(150.0, pm25 + 0.08 * (35 - pm25) + random.uniform(-6, 7)))
    dato = {
        "sensor": "sensor1",
        "zona": "Lima Norte",
        "pm25": round(pm25, 1),
        "temperatura": round(random.uniform(17, 26), 1),
        "humedad": round(random.uniform(60, 90), 1),
        "hora": datetime.now().isoformat(timespec="seconds"),
    }
    client.publish(TOPIC, json.dumps(dato))
    print("Publicado:", dato, flush=True)
    time.sleep(3)
