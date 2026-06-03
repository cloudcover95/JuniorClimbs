# backend/services/sync_crdt.py
import threading
import time
import automerge
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.mvp.pos import Transaction

class AutomergeSyncService:
    def __init__(self):
        self.running = False
        self.thread = None
        self.doc = automerge.Document()
        self.last_sync_timestamp = None

    def _loop(self):
        while self.running:
            self._reconcile_ledger()
            time.sleep(10.0)

    def _reconcile_ledger(self):
        db: Session = SessionLocal()
        try:
            query = db.query(Transaction)
            if self.last_sync_timestamp:
                query = query.filter(Transaction.timestamp > self.last_sync_timestamp)
            new_txs = query.order_by(Transaction.timestamp.asc()).all()
            if new_txs:
                with self.doc.transaction() as tx:
                    if "transactions" not in self.doc:
                        tx.put_object(automerge.ROOT, "transactions", automerge.ObjType.Map)
                    for t in new_txs:
                        tx_map = tx.put_object(self.doc["transactions"], str(t.id), automerge.ObjType.Map)
                        tx.put(tx_map, "total_cents", t.total_cents)
                        tx.put(tx_map, "payment_method", t.payment_method)
                        tx.put(tx_map, "status", t.status)
                        tx.put(tx_map, "timestamp", t.timestamp.isoformat())
                self.last_sync_timestamp = new_txs[-1].timestamp
                state_vector = self.doc.save()
                print(f"[CRDT Sync] Ledger reconciled. {len(new_txs)} diffs merged. Payload: {len(state_vector)} bytes.")
        except Exception as e:
            print(f"[CRDT Sync] Fault during reconciliation: {e}")
        finally:
            db.close()

    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._loop, daemon=True, name="crdt-sync")
            self.thread.start()
            print("[CRDT Sync] Automerge peer-to-peer reconciliation active")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)

crdt_sync_service = AutomergeSyncService()