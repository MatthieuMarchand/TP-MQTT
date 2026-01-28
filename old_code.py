import paho.mqtt.client as mqtt
import json
import time
import os

# --- CONFIGURATION ---
BROKER = "10.33.15.158"
PORT = 1883
TOPIC_ALL = "pc/sensors/#"

# Notre mémoire vive (le tableau de l'aiguilleur)
base_donnees = {}

def on_message(client, userdata, msg):
    try:
        # 3. Parser le JSON
        data = json.loads(msg.payload.decode())
        dev_id = data['device_id']
        metrics = data['metrics']
        
        # 4. Stocker ou mettre à jour les données du PC
        if dev_id not in base_donnees:
            base_donnees[dev_id] = {
                "metrics": {},
                "count": 0,
                "history_download": [] # Pour la fenêtre glissante
            }
        
        db = base_donnees[dev_id]
        db["metrics"] = metrics
        db["timestamp"] = data['timestamp']
        db["count"] += 1
        
        # Gestion de la fenêtre glissante (on garde les 10 derniers relevés)
        db["history_download"].append(metrics['network_download_kbps'])
        if len(db["history_download"]) > 10:
            db["history_download"].pop(0)
            
    except Exception as e:
        print(f"Erreur de lecture : {e}")

# --- SETUP MQTT ---
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(BROKER, PORT)
client.subscribe(TOPIC_ALL)
client.loop_start()

# --- ANALYSE ET AFFICHAGE ---
try:
    while True:
        # Effacer l'écran (cls sur Windows, clear sur Mac/Linux)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        if not base_donnees:
            print("En attente de messages de la salle...")
        else:
            print("=== MONITORING DE LA SALLE (MQTT) ===")
            
            # --- CALCUL TOP 3 BURNOUT ---
            def calcul_burnout(item):
                m = item[1]["metrics"]
                return (m.get('cpu_usage_percent', 0) + m.get('memory_usage_percent', 0)) / 2

            top_burnout = sorted(base_donnees.items(), key=calcul_burnout, reverse=True)[:3]

            print("\nTOP 3 PC EN BURNOUT :")
            for i, (name, info) in enumerate(top_burnout, 1):
                score = calcul_burnout((name, info))
                print(f"{i}. {name} - Stress: {score:.1f}%")

            # --- CALCUL STREAMER ---
            print("\nDÉTECTION STREAMER (>2000 kbps) :")
            streamer_name = "Aucun"
            max_avg_dl = 0
            
            for name, info in base_donnees.items():
                if info["history_download"]:
                    moyenne_dl = sum(info["history_download"]) / len(info["history_download"])
                    if moyenne_dl > max_avg_dl:
                        max_avg_dl = moyenne_dl
                        streamer_name = name
            
            status = "ALERT" if max_avg_dl > 2000 else "Normal"
            print(f"Plus gros débit: {streamer_name} ({max_avg_dl:.1f} kbps) - Status: {status}")

            print("\n" + "-"*40)
            print(f"Total PC détectés : {len(base_donnees)}")

        time.sleep(10)

except KeyboardInterrupt:
    client.loop_stop()
    print("Arrêt de la supervision.")