from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone


class ProofOfReservesService:
    def create_snapshot(self, balances: dict[str, float]) -> dict:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "balances": balances,
        }
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        return {"snapshot": payload, "digest": digest}
