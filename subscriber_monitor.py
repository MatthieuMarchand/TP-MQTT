import json
import time
import os
import paho.mqtt.client as mqtt
from config import BROKER, PORT, GLOBAL_TOPIC

# Base de données en mémoire
db_salle = {}

def on_message(client, userdata, msg):
    """Fonction déclenchée à chaque réception de message."""
    try:
        data = json.loads(msg.payload.decode())
        dev_id = data['device_id']
        
        if dev_id not in db_salle:
            db_salle[dev_id] = {"metrics": {}, "history_dl": [], "count": 0}
        
        # Mise à jour
        entry = db_salle[dev_id]
        entry["metrics"] = data['metrics']
        entry["count"] += 1
        
        # Fenêtre glissante (20s)
        entry["history_dl"].append(data['metrics']['network_download_kbps'])
        if len(entry["history_dl"]) > 10: entry["history_dl"].pop(0)
            
    except Exception as e:
        print(f"Erreur décodage : {e}")

def afficher_dashboard():
    os.system('cls' if os.name == 'nt' else 'clear')
    if not db_salle:
        print("En attente de données des autres PC...")
        return

    print(f"=== SUPERVISION SALLE - {len(db_salle)} PC(s) détecté(s) ===")
    
    # 1. TOP 3 BURNOUT
    def score_burnout(item):
        m = item[1]["metrics"]
        return (m.get('cpu_usage_percent', 0) + m.get('memory_usage_percent', 0)) / 2

    top_burnout = sorted(db_salle.items(), key=score_burnout, reverse=True)[:3]
    print("\n🔥 TOP 3 BURNOUT (CPU+RAM):")
    for i, (name, info) in enumerate(top_burnout, 1):
        print(f"{i}. {name} ({score_burnout((name, info)):.1f}%)")

    # 2. DÉTECTION STREAMER
    print("\n🎬 ANALYSE STREAMING (>2000 kbps):")
    for name, info in db_salle.items():
        if info["history_dl"]:
            avg_dl = sum(info["history_dl"]) / len(info["history_dl"])
            if avg_dl > 2000:
                print(f"⚠️  {name} semble streamer ! ({avg_dl:.1f} kbps)")

# Lancement du monitor
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(BROKER, PORT)
client.subscribe(GLOBAL_TOPIC)
client.loop_start()

try:
    while True:
        afficher_dashboard()
        time.sleep(2)
except KeyboardInterrupt:
    client.disconnect()