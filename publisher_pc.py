import json
import time
from datetime import datetime
import paho.mqtt.client as mqtt
from config import BROKER, PORT, DEVICE_ID, MY_TOPIC
from metrics_collector import MetricsCollector

collector = MetricsCollector()
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"pub-{DEVICE_ID}")

def run_publisher():
    print(f"Sensor actif sur : {DEVICE_ID}")
    try:
        client.connect(BROKER, PORT)
        client.loop_start()
        
        while True:
            # Récolte
            metriques = collector.lire_tout()
            timestamp = datetime.now().isoformat()
            
            # Publication du paquet complet (JSON)
            payload_complet = {
                "device_id": DEVICE_ID,
                "timestamp": timestamp,
                "metrics": metriques
            }
            client.publish(MY_TOPIC, json.dumps(payload_complet))
            
            # Publication Multi-topics (chaque métrique séparée)
            # Topics : pc/sensors/NOM-PC/cpu, pc/sensors/NOM-PC/ram, etc.
            client.publish(f"{MY_TOPIC}/cpu", metriques["cpu_usage_percent"])
            client.publish(f"{MY_TOPIC}/ram", metriques["memory_usage_percent"])
            client.publish(f"{MY_TOPIC}/disk", metriques["disk_usage_percent"])
            
            print(f"Données envoyées (JSON + Multi-topics)")
            time.sleep(10)
            
    except KeyboardInterrupt:
        client.disconnect()

if __name__ == "__main__":
    run_publisher()