@echo off
title Launcher MQTT - TP
echo Démarrage de l'environnement MQTT...

:: Lance l'émetteur (Publisher) dans une nouvelle fenêtre
start "MQTT Publisher" cmd /k python publisher_pc.py

:: Lance le superviseur console (Subscriber) dans une nouvelle fenêtre
start "MQTT Subscriber Console" cmd /k python subscriber_monitor.py

:: Lance l'interface graphique (GUI)
echo Lancement de la GUI...
start "MQTT GUI Monitor" python gui_v2_graphiques.py

echo Tout est lancé !
pause