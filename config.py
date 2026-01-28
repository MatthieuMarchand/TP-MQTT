import socket

# Paramètres de connexion
BROKER = "10.33.15.158"
PORT = 1883

# Identification de la machine
DEVICE_ID = socket.gethostname()

# Topics
BASE_TOPIC = "pc/sensors"
MY_TOPIC = f"{BASE_TOPIC}/{DEVICE_ID}"
GLOBAL_TOPIC = f"{BASE_TOPIC}/#"