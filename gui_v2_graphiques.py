import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import paho.mqtt.client as mqtt
import json
import collections
from config import BROKER, PORT, GLOBAL_TOPIC

class SuperviseurGraphique(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Supervision Temps Réel - Salle de TP")
        self.geometry("1000x700")

        # --- DONNÉES ---
        # Structure : { "Nom-PC": { "cpu": [valeurs], "ram": [valeurs], ... } }
        self.db_salle = {}
        self.points_max = 20
        self.metrique_actuelle = "cpu_usage_percent"

        # --- INTERFACE ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barre latérale
        self.sidebar = ctk.CTkFrame(self, width=200)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(self.sidebar, text="Configuration", font=("Arial", 16, "bold")).pack(pady=10)

        ctk.CTkLabel(self.sidebar, text="Métrique à afficher :").pack(pady=5)
        self.menu_metrique = ctk.CTkOptionMenu(self.sidebar, 
                                               values=["cpu_usage_percent", "memory_usage_percent", "network_download_kbps", "process_count"],
                                               command=self.changer_metrique)
        self.menu_metrique.pack(pady=10)

        self.label_info = ctk.CTkLabel(self.sidebar, text="PC Connectés : 0", justify="left")
        self.label_info.pack(pady=20)

        # Zone Graphique
        self.graph_frame = ctk.CTkFrame(self, fg_color="white")
        self.graph_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        # Setup Matplotlib
        self.fig, self.ax = plt.subplots(figsize=(6, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # --- MQTT ---
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_message = self.on_message
        self.client.connect(BROKER, PORT)
        self.client.subscribe(GLOBAL_TOPIC)
        self.client.loop_start()

        # Boucle d'update
        self.update_plot()

    def on_message(self, client, userdata, msg):
        try:
            # Ignorer les messages qui ne sont pas le JSON complet
            if msg.topic.endswith(tuple(['cpu', 'ram', 'disk'])): return
            
            data = json.loads(msg.payload.decode())
            dev_id = data['device_id']
            m = data['metrics']

            if dev_id not in self.db_salle:
                # deque pour supprimer les vieux points
                self.db_salle[dev_id] = {
                    "cpu_usage_percent": collections.deque(maxlen=self.points_max),
                    "memory_usage_percent": collections.deque(maxlen=self.points_max),
                    "network_download_kbps": collections.deque(maxlen=self.points_max),
                    "process_count": collections.deque(maxlen=self.points_max)
                }
            
            # Stockage des nouvelles valeurs
            for key in self.db_salle[dev_id].keys():
                self.db_salle[dev_id][key].append(m.get(key, 0))

        except Exception as e:
            pass

    def changer_metrique(self, nouvelle_metrique):
        self.metrique_actuelle = nouvelle_metrique

    def update_plot(self):
        self.ax.clear()
        self.ax.set_title(f"Historique : {self.metrique_actuelle}")
        self.ax.set_ylabel("Valeur")
        self.ax.set_xlabel("Temps (échantillons)")

        if self.db_salle:
            for dev_id, scores in self.db_salle.items():
                data_to_plot = list(scores[self.metrique_actuelle])
                if data_to_plot:
                    self.ax.plot(data_to_plot, label=dev_id, marker='o', markersize=4)
            
            self.ax.legend(loc='upper left', fontsize='small')
            self.label_info.configure(text=f"PC Connectés : {len(self.db_salle)}")

        self.canvas.draw()
        # Vitesse de publication
        self.after(10000, self.update_plot)

if __name__ == "__main__":
    app = SuperviseurGraphique()
    app.mainloop()