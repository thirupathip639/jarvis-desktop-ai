import threading
import time
import psutil
import requests

class ProactiveObserver:
    def __init__(self, host="http://localhost:5000"):
        self.host = host
        self.running = False
        self.check_interval = 30  # seconds
        self.alerts_sent = set()  # avoid repeat alerts

    def _check_system(self):
        alerts = []

        # CPU check
        cpu = psutil.cpu_percent(interval=1)
        if cpu > 85:
            key = "cpu_high"
            if key not in self.alerts_sent:
                alerts.append(f"Sir, CPU usage is critically high at {cpu:.0f}%. You may want to close some applications.")
                self.alerts_sent.add(key)
        else:
            self.alerts_sent.discard("cpu_high")

        # RAM check
        ram = psutil.virtual_memory()
        if ram.percent > 85:
            key = "ram_high"
            if key not in self.alerts_sent:
                alerts.append(f"Sir, RAM usage is at {ram.percent:.0f}%. Only {ram.available // (1024**2)}MB remaining.")
                self.alerts_sent.add(key)
        else:
            self.alerts_sent.discard("ram_high")

        # Battery check
        battery = psutil.sensors_battery()
        if battery:
            if battery.percent < 20 and not battery.power_plugged:
                key = "battery_low"
                if key not in self.alerts_sent:
                    alerts.append(f"Sir, battery is at {battery.percent:.0f}%. I recommend plugging in your charger.")
                    self.alerts_sent.add(key)
            else:
                self.alerts_sent.discard("battery_low")

        # Disk check
        disk = psutil.disk_usage('/')
        if disk.percent > 90:
            key = "disk_full"
            if key not in self.alerts_sent:
                alerts.append(f"Sir, disk usage is at {disk.percent:.0f}%. You are running low on storage.")
                self.alerts_sent.add(key)
        else:
            self.alerts_sent.discard("disk_full")

        return alerts

    def _observer_loop(self):
        print("[JARVIS] Proactive observer active — monitoring system health...")
        while self.running:
            try:
                alerts = self._check_system()
                for alert in alerts:
                    print(f"[JARVIS] ALERT: {alert}")
                    try:
                        requests.post(
                            f"{self.host}/api/alert",
                            json={"message": alert},
                            timeout=5
                        )
                    except:
                        pass
            except Exception as e:
                print(f"[JARVIS] Observer error: {e}")
            time.sleep(self.check_interval)

    def start(self):
        self.running = True
        thread = threading.Thread(target=self._observer_loop, daemon=True)
        thread.start()

    def stop(self):
        self.running = False