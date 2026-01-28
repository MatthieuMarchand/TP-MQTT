import paho.mqtt.client as mqtt
import json
import time
import os
import csv
from config import BROKER, PORT, GLOBAL_TOPIC

# Mémoire vive
db_salle = {}
CSV_FILE = "stats_tp.csv"

# Initialiser le fichier CSV avec des entêtes s'il n'existe pas
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Device_ID", "CPU_%", "RAM_%", "DL_kbps"])

def on_message(client, userdata, msg):
    try:
        # On ne traite que les messages JSON
        # On ignore les messages individuels
        if not msg.topic.endswith(tuple(['cpu', 'ram', 'disk'])):
            data = json.loads(msg.payload.decode())
            dev_id = data['device_id']
            metrics = data['metrics']
            cpu = metrics['cpu_usage_percent']

            # --- ALERTE CPU ---
            if cpu > 80:
                print(f"\a") # Bip sonore (optionnel)
                print(f"ALERTE : CPU CRITIQUE ({cpu}%) sur {dev_id}")

            # --- SAUVEGARDE CSV ---
            with open(CSV_FILE, mode='a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([data['timestamp'], dev_id, cpu, metrics['memory_usage_percent'], metrics['network_download_kbps']])

            # Mise à jour mémoire pour l'affichage
            if dev_id not in db_salle:
                db_salle[dev_id] = {"metrics": {}, "history_dl": []}
            
            db_salle[dev_id]["metrics"] = metrics
            db_salle[dev_id]["history_dl"].append(metrics['network_download_kbps'])
            if len(db_salle[dev_id]["history_dl"]) > 10: db_salle[dev_id]["history_dl"].pop(0)

    except Exception as e:
        pass # Ignorer les messages mal formés

# --- SETUP ET BOUCLE ---
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(BROKER, PORT)
client.subscribe(GLOBAL_TOPIC)
client.loop_start()

try:
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=== MONITORING SALLE TP (Alertes 80% active) ===")
        if not db_salle:
            print("En attente de données...")
        else:
            for name, info in db_salle.items():
                m = info["metrics"]
                print(f"PC: {name:15} | CPU: {m['cpu_usage_percent']}% | RAM: {m['memory_usage_percent']}%")
        
        print(f"\nDonnées enregistrées dans : {CSV_FILE}")
        time.sleep(2)
except KeyboardInterrupt:
    client.disconnect()