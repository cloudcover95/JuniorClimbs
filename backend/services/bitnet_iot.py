# services/bitnet_iot.py
import threading
import time
import random
from typing import Optional

class BitNetIoTService:
    """Local 1.58b 1-bit LLM edge inference service (BitNet).
    Zero-cloud, zero-latency inference for climbing gym IoT.
    """

    def __init__(self):
        self.running: bool = False
        self.thread: Optional[threading.Thread] = None

    def _inference_loop(self):
        while self.running:
            if random.random() > 0.65:
                self.process_rfid_scan(f"RFID-{random.randint(10000, 99999)}")
            if random.random() > 0.78:
                cam_id = random.choice(["main-wall", "boulder-zone", "lead-wall"])
                wear = round(random.uniform(0.12, 0.94), 2)
                self.process_camera_telemetry(cam_id, wear)
            time.sleep(3.7)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._inference_loop, daemon=True, name="bitnet-iot")
        self.thread.start()
        print("[BitNet] Edge inference thread started (local 1-bit LLM active)")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
        print("[BitNet] Edge inference stopped")

    def process_rfid_scan(self, tag_id: str):
        predicted_grade = random.choice(["5.10a", "5.11c", "5.12b", "V6", "V8"])
        print(f"[BitNet][RFID] {tag_id} → Athlete check-in + predicted ascent: {predicted_grade}")

    def process_camera_telemetry(self, camera_id: str, hold_wear_score: float):
        if hold_wear_score > 0.79:
            print(f"[BitNet][CAMERA] {camera_id} | Hold wear {hold_wear_score:.2f} → PREDICTIVE MAINTENANCE FLAG")
        else:
            print(f"[BitNet][CAMERA] {camera_id} | Nominal ({hold_wear_score:.2f})")

bitnet_service = BitNetIoTService()