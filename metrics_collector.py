import psutil
import time
from datetime import datetime

class MetricsCollector:
    """Classe spécialisée dans la lecture des métriques système."""
    
    def __init__(self):
        # Initialisation des compteurs pour calculer les débits
        self.last_net = psutil.net_io_counters()
        self.last_disk = psutil.disk_io_counters()
        self.last_time = time.time()

    def lire_tout(self):
        """Récupère l'ensemble des métriques demandées."""
        now = time.time()
        elapsed = now - self.last_time
        
        # Nouvelles mesures
        net_now = psutil.net_io_counters()
        disk_now = psutil.disk_io_counters()

        # Calcul des débits (vitesse)
        download = ((net_now.bytes_recv - self.last_net.bytes_recv) * 8 / 1024) / elapsed
        upload = ((net_now.bytes_sent - self.last_net.bytes_sent) * 8 / 1024) / elapsed
        d_read = ((disk_now.read_bytes - self.last_disk.read_bytes) / (1024*1024)) / elapsed
        d_write = ((disk_now.write_bytes - self.last_disk.write_bytes) / (1024*1024)) / elapsed

        # Mise à jour des archives
        self.last_net, self.last_disk, self.last_time = net_now, disk_now, now

        return {
            "cpu_usage_percent": psutil.cpu_percent(interval=None),
            "memory_usage_percent": psutil.virtual_memory().percent,
            "disk_usage_percent": psutil.disk_usage('/').percent,
            "network_download_kbps": round(download, 2),
            "network_upload_kbps": round(upload, 2),
            "disk_read_mbps": round(d_read, 2),
            "disk_write_mbps": round(d_write, 2),
            "process_count": len(psutil.pids())
        }