import json
import time
from datetime import datetime
import paho.mqtt.client as mqtt
from config import BROKER, PORT, DEVICE_ID, MY_TOPIC
from metrics_collector import MetricsCollector

# Initialisation
collector = MetricsCollector()
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"pub-{DEVICE_ID}")

def run_publisher():
    print(f"🚀 Démarrage du Sensor sur {DEVICE_ID}...")
    try:
        client.connect(BROKER, PORT)
        client.loop_start()
        
        while True:
            # Préparation du colis (Payload)
            payload = {
                "device_id": DEVICE_ID,
                "timestamp": datetime.now().isoformat(),
                "metrics": collector.lire_tout()
            }
            
            # Envoi
            client.publish(MY_TOPIC, json.dumps(payload))
            print(f"📡 Données envoyées sur {MY_TOPIC}")
            time.sleep(10)
            
    except KeyboardInterrupt:
        print("Arrêt du publisher...")
        client.disconnect()

if __name__ == "__main__":
    run_publisher()