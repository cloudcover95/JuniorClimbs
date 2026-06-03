# backend/services/bitnet_iot.py
import threading
import time
import random
from typing import Optional, List
from datetime import datetime

class BitNetIoTService:
    def __init__(self):
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.event_log: List[dict] = []
        self.max_log_size = 100

    def _loop(self):
        while self.running:
            if random.random() > 0.6:
                self.process_rfid_scan(f"RFID-{random.randint(10000,99999)}")
            if random.random() > 0.75:
                cam = random.choice(["main-wall", "boulder-zone", "lead-wall"])
                wear = round(random.uniform(0.15, 0.92), 2)
                self.process_camera_telemetry(cam, wear)
            time.sleep(2.5)

    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._loop, daemon=True, name="bitnet-edge")
            self.thread.start()
            self._broadcast({"type": "system", "message": "BitNet Edge Inference Online"})

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)

    def _broadcast(self, payload: dict):
        payload["timestamp"] = datetime.utcnow().isoformat()
        self.event_log.append(payload)
        if len(self.event_log) > self.max_log_size:
            self.event_log.pop(0)

    def get_recent_events(self) -> List[dict]:
        return self.event_log

    def process_rfid_scan(self, tag: str):
        grade = random.choice(["5.10d", "5.11c", "5.12b", "V7", "V9"])
        self._broadcast({
            "type": "rfid",
            "tag": tag,
            "prediction": grade,
            "message": f"Auto-logged ascent prediction: {grade}"
        })

    def process_camera_telemetry(self, cam_id: str, wear: float):
        status = "PREDICTIVE MAINTENANCE FLAG" if wear > 0.8 else "Nominal"
        self._broadcast({
            "type": "camera",
            "camera_id": cam_id,
            "wear_score": wear,
            "message": f"Hold wear {wear:.2f} - {status}"
        })

bitnet_service = BitNetIoTService()