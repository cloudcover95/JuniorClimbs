#!/usr/bin/env python3
# Protocol: goldend-osai-omega/1
"""Land-pin envelope for JuniorClimbs. L0 default, L1 optional, not a C kernel."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from core.trit_unpack import pack  # noqa: E402

REPO = "JuniorClimbs"
DOMAIN = "land"
PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05
BIND = "127.0.0.1"


def probe() -> dict[str, bool]:
    have = {"L0": True, "L1": False}
    try:
        import numpy  # noqa: F401
        have["L1"] = True
    except Exception:
        have["L1"] = False
    return have


def place(force_l0: bool = False) -> dict[str, Any]:
    have = probe()
    chosen = "L1" if have["L1"] and not force_l0 else "L0"
    reason = "force_l0" if force_l0 else (None if chosen == "L1" else "l1_numpy_absent")
    return {"repo": REPO, "domain": DOMAIN, "chosen": chosen, "default": "L0",
            "optional": ["L1"], "present": have, "c_kernel": False, "cpu_bound": True,
            "fallback_reason": reason}


def _work() -> list[list[float]]:
    return [[float(i), float(-i), 0.0, float(i % 7 - 3)] for i in range(32)]


def run_l0(rows: list[list[float]]) -> list[dict[str, Any]]:
    return [pack(r) for r in rows]


def run_l1(rows: list[list[float]]) -> list[dict[str, Any]]:
    import numpy as np
    out = []
    for row in rows:
        xs = [float(v) for v in row] or [0.0]
        a = np.asarray(xs, dtype=np.float64)
        tau = float(np.sort(np.abs(a))[max(0, int(0.95 * (len(a) - 1)))]) or 1.0
        clipped = np.clip(a, -tau, tau)
        gamma = float(np.mean(np.abs(clipped))) or 1.0
        q = np.rint(clipped / gamma).astype(int)
        trits = [1 if v > 0 else (-1 if v < 0 else 0) for v in q]
        bits = 0
        for t in trits:
            bits = (bits << 2) | (t + 1)
        out.append({"gamma": round(gamma, 6), "trits": trits, "i2s_hex": format(bits, "x"),
                    "i2s_bits": bits, "n": len(trits), "mode": "raw", "collision_resistant": False})
    return out


def execute(force_l0: bool = False) -> dict[str, Any]:
    rows = _work()
    placement = place(force_l0)
    t0 = time.perf_counter()
    l0 = run_l0(rows)
    l0_ms = (time.perf_counter() - t0) * 1000
    used, used_rows, used_ms, reason = "L0", l0, l0_ms, placement["fallback_reason"]
    parity = {"checked": False, "exact": None}
    if placement["chosen"] == "L1":
        try:
            t1 = time.perf_counter()
            l1 = run_l1(rows)
            l1_ms = (time.perf_counter() - t1) * 1000
            exact = l1 == l0
            parity = {"checked": True, "exact": exact}
            if exact:
                used, used_rows, used_ms, reason = "L1", l1, l1_ms, None
            else:
                reason = "l1_parity_mismatch"
        except Exception as exc:
            reason = f"l1_error:{type(exc).__name__}"
            parity = {"checked": True, "exact": False}
    digest = hashlib.sha256(json.dumps(used_rows, sort_keys=True).encode()).hexdigest()[:16]
    note = f"{REPO} land pin used={used}"
    close = hashlib.sha256(f"{PROTOCOL}|{RATE}|{note}|{digest}".encode()).hexdigest()[:16]
    return {
        "ok": True, "repo": REPO, "domain": DOMAIN, "registry_side": "land",
        "default_layer": "L0", "optional_layers": ["L1"], "c_kernel": False,
        "c_kernel_owner": "goldend", "cpu_bound": True, "protocol": PROTOCOL,
        "rate": RATE, "model_pull": False, "bind": BIND, "hid_on_equity": False,
        "home_is_linux_kernel_tree": False, "host_arch": platform.machine(),
        "watts_measured": False, "m4_claim_used": False, "boundary": "user-space",
        "placed_layer": placement["chosen"], "layer_used": used,
        "fallback_reason": reason, "parity_vs_l0": parity,
        "l0_ms": round(l0_ms, 3), "used_ms": round(used_ms, 3),
        "result_digest": digest, "note": note, "close": close,
    }


def selftest() -> dict[str, Any]:
    row = execute()
    assert row["c_kernel"] is False
    assert row["domain"] == "land"
    assert row["default_layer"] == "L0"
    forced = execute(force_l0=True)
    assert forced["layer_used"] == "L0"
    return {"ok": True, "selftest": "PASS", "layer_used": row["layer_used"],
            "parity": row["parity_vs_l0"], "close": row["close"]}


if __name__ == "__main__":
    print(json.dumps(selftest(), indent=2))
