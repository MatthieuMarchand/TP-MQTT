import socket

BROKER = "10.33.15.158"
PORT = 1883
DEVICE_ID = socket.gethostname()

BASE_TOPIC = "pc/sensors"
MY_TOPIC = f"{BASE_TOPIC}/{DEVICE_ID}"
GLOBAL_TOPIC = "pc/sensors/#"