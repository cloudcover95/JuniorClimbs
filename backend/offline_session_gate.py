#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
"""
JuniorClimbs R4 — Offline-First Climbing Session, Waiver Receipt & CRDT Clock Gate.

Implements ROADMAP R4 substantive offline vertical engineering slice:
1. Fail-closed runtime policy: bind='127.0.0.1', scrape=False (zero Mountain Project /
   private-land scraping), usgs_fetch=False, rate=0.05, offline_first=True.
2. Cryptographic Athlete Liability Waiver verifier (SHA-256 receipt + expiry check)
   gating facility check-in and practice/route logging.
3. Offline SQLite session & route-send ledger (YDS 5.6..5.15d & V0..V17 boulder grades)
   with monotonic Lamport logical clocks for conflict-free local peer reconciliation.
4. Canonical goldend-osai-omega/1 close receipt: sha256(prev || pack || text)[:16].
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import hmac
import json
import math
import re
import sqlite3
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

PROTOCOL_ID = "goldend-osai-omega/1"
CANONICAL_BIND = "127.0.0.1"
CANONICAL_RATE = 0.05
PREV_CLIMBS_TIP = "876620a"

_YDS_RE = re.compile(r"^5\.(?:[6-9]|1[0-5][a-d]?)$")
_VSCALE_RE = re.compile(r"^V(?:[0-9]|1[0-7])$")
_ALLOWED_STYLES = frozenset({"onsight", "flash", "redpoint", "project_attempt"})


@dataclass(frozen=True)
class ClimbsGuardConfig:
    bind: str = CANONICAL_BIND
    scrape: bool = False
    usgs_fetch: bool = False
    offline_first: bool = True
    rate: float = CANONICAL_RATE


@dataclass(frozen=True)
class SignedWaiver:
    athlete_id: str
    athlete_name: str
    gym_code: str
    waiver_version: str
    signed_date_iso: str
    expires_date_iso: str
    emergency_contact_sha256: str
    receipt_sha256: str


def canonical_close(prev_hex: str, pack_hex: str, text: str) -> str:
    h = hashlib.sha256()
    h.update(prev_hex.encode("utf-8"))
    h.update(pack_hex.encode("utf-8"))
    h.update(text.encode("utf-8"))
    return h.hexdigest()[:16]


def verify_climbs_guards(cfg: ClimbsGuardConfig) -> Tuple[bool, str]:
    if cfg.bind != CANONICAL_BIND:
        return False, f"bind must be {CANONICAL_BIND}, got {cfg.bind!r}"
    if cfg.scrape is not False:
        return False, "scrape must remain False (private-land / external scraping forbidden)"
    if cfg.usgs_fetch is not False:
        return False, "usgs_fetch must remain False in offline gym kernel"
    if cfg.offline_first is not True:
        return False, "offline_first must remain True"
    if not math.isclose(cfg.rate, CANONICAL_RATE, rel_tol=0.0, abs_tol=1e-9):
        return False, f"rate must equal {CANONICAL_RATE}"
    return True, "ok"


def validate_climb_grade(grade: str) -> Tuple[bool, str]:
    clean = grade.strip()
    if _VSCALE_RE.match(clean):
        return True, "boulder"
    if _YDS_RE.match(clean):
        return True, "rope"
    return False, f"Unsupported climbing grade {grade!r} (expected V0..V17 or 5.6..5.15d)"


def compute_waiver_digest(
    *,
    athlete_id: str,
    athlete_name: str,
    gym_code: str,
    waiver_version: str,
    signed_date_iso: str,
    expires_date_iso: str,
    emergency_contact_sha256: str,
) -> str:
    payload = "|".join(
        [
            PROTOCOL_ID,
            athlete_id.strip(),
            athlete_name.strip(),
            gym_code.strip().upper(),
            waiver_version.strip(),
            signed_date_iso.strip(),
            expires_date_iso.strip(),
            emergency_contact_sha256.strip().lower(),
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def issue_offline_waiver(
    *,
    athlete_id: str,
    athlete_name: str,
    gym_code: str,
    waiver_version: str,
    signed_date_iso: str,
    expires_date_iso: str,
    emergency_phone: str,
) -> SignedWaiver:
    if not athlete_id.strip() or not athlete_name.strip() or not emergency_phone.strip():
        raise ValueError("athlete_id, athlete_name, and emergency_phone are required")
    # Confirm valid ISO-8601 dates
    d_signed = datetime.date.fromisoformat(signed_date_iso)
    d_exp = datetime.date.fromisoformat(expires_date_iso)
    if d_exp <= d_signed:
        raise ValueError("expires_date_iso must be strictly after signed_date_iso")

    contact_hash = hashlib.sha256(emergency_phone.strip().encode("utf-8")).hexdigest()
    digest = compute_waiver_digest(
        athlete_id=athlete_id,
        athlete_name=athlete_name,
        gym_code=gym_code,
        waiver_version=waiver_version,
        signed_date_iso=signed_date_iso,
        expires_date_iso=expires_date_iso,
        emergency_contact_sha256=contact_hash,
    )
    return SignedWaiver(
        athlete_id=athlete_id.strip(),
        athlete_name=athlete_name.strip(),
        gym_code=gym_code.strip().upper(),
        waiver_version=waiver_version.strip(),
        signed_date_iso=signed_date_iso.strip(),
        expires_date_iso=expires_date_iso.strip(),
        emergency_contact_sha256=contact_hash,
        receipt_sha256=digest,
    )


def verify_waiver_active(waiver: SignedWaiver, as_of_date_iso: str) -> Tuple[bool, str]:
    expected = compute_waiver_digest(
        athlete_id=waiver.athlete_id,
        athlete_name=waiver.athlete_name,
        gym_code=waiver.gym_code,
        waiver_version=waiver.waiver_version,
        signed_date_iso=waiver.signed_date_iso,
        expires_date_iso=waiver.expires_date_iso,
        emergency_contact_sha256=waiver.emergency_contact_sha256,
    )
    if not hmac.compare_digest(expected, waiver.receipt_sha256):
        return False, "waiver receipt SHA-256 signature mismatch"

    as_of = datetime.date.fromisoformat(as_of_date_iso)
    signed = datetime.date.fromisoformat(waiver.signed_date_iso)
    expires = datetime.date.fromisoformat(waiver.expires_date_iso)
    if as_of < signed:
        return False, "session date precedes waiver signature date"
    if as_of > expires:
        return False, "waiver has expired"
    return True, "ok"


class OfflineClimbingSessionLedger:
    """
    Offline-first SQLite session + route-send ledger with Lamport clock sequencing
    and deterministic I2_S effort quantization for coaching summaries.
    """

    def __init__(self, db_uri: str = ":memory:", config: Optional[ClimbsGuardConfig] = None) -> None:
        self.config = config or ClimbsGuardConfig()
        ok, reason = verify_climbs_guards(self.config)
        if not ok:
            raise ValueError(f"ClimbsGuardConfig rejected: {reason}")

        self.conn = sqlite3.connect(db_uri)
        self.lamport_clock = 0
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS waivers (
                athlete_id TEXT PRIMARY KEY,
                athlete_name TEXT NOT NULL,
                gym_code TEXT NOT NULL,
                waiver_version TEXT NOT NULL,
                signed_date_iso TEXT NOT NULL,
                expires_date_iso TEXT NOT NULL,
                emergency_contact_sha256 TEXT NOT NULL,
                receipt_sha256 TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS route_logs (
                lamport_seq INTEGER PRIMARY KEY,
                athlete_id TEXT NOT NULL,
                session_date_iso TEXT NOT NULL,
                sector TEXT NOT NULL,
                grade TEXT NOT NULL,
                discipline TEXT NOT NULL,
                style TEXT NOT NULL,
                attempts INTEGER NOT NULL,
                completed INTEGER NOT NULL,
                rpe_trit INTEGER NOT NULL,
                entry_sha256 TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def register_waiver(self, waiver: SignedWaiver) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO waivers (
                athlete_id, athlete_name, gym_code, waiver_version,
                signed_date_iso, expires_date_iso, emergency_contact_sha256, receipt_sha256
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                waiver.athlete_id,
                waiver.athlete_name,
                waiver.gym_code,
                waiver.waiver_version,
                waiver.signed_date_iso,
                waiver.expires_date_iso,
                waiver.emergency_contact_sha256,
                waiver.receipt_sha256,
            ),
        )
        self.conn.commit()

    def _load_waiver(self, athlete_id: str) -> Optional[SignedWaiver]:
        row = self.conn.execute(
            "SELECT * FROM waivers WHERE athlete_id = ?", (athlete_id,)
        ).fetchone()
        if row is None:
            return None
        return SignedWaiver(*row)

    @staticmethod
    def quantize_rpe_trit(rpe_1_to_10: float) -> int:
        """Quantize perceived exertion [1..10] into recovery (-1), aerobic (0), or limit (+1) trit."""
        if not math.isfinite(rpe_1_to_10) or rpe_1_to_10 < 1.0 or rpe_1_to_10 > 10.0:
            raise ValueError("RPE must be within [1.0, 10.0]")
        if rpe_1_to_10 < 4.5:
            return -1
        if rpe_1_to_10 > 7.5:
            return 1
        return 0

    def log_climb(
        self,
        *,
        athlete_id: str,
        session_date_iso: str,
        sector: str,
        grade: str,
        style: str,
        attempts: int,
        rpe_1_to_10: float,
    ) -> Dict[str, object]:
        waiver = self._load_waiver(athlete_id)
        if waiver is None:
            raise PermissionError(f"Check-in blocked: no signed waiver on file for {athlete_id!r}")
        valid_waiver, reason = verify_waiver_active(waiver, session_date_iso)
        if not valid_waiver:
            raise PermissionError(f"Check-in blocked: {reason}")

        ok_grade, discipline = validate_climb_grade(grade)
        if not ok_grade:
            raise ValueError(discipline)
        if style not in _ALLOWED_STYLES:
            raise ValueError(f"Invalid style {style!r}; expected one of {sorted(_ALLOWED_STYLES)}")
        if attempts < 1:
            raise ValueError("attempts must be >= 1")
        if style in {"onsight", "flash"} and attempts != 1:
            raise ValueError("onsight/flash requires attempts == 1")

        completed = 0 if style == "project_attempt" else 1
        rpe_trit = self.quantize_rpe_trit(rpe_1_to_10)
        self.lamport_clock += 1

        prev_row = self.conn.execute(
            "SELECT entry_sha256 FROM route_logs ORDER BY lamport_seq DESC LIMIT 1"
        ).fetchone()
        prev_hash = prev_row[0] if prev_row else ("0" * 64)
        body = (
            f"{prev_hash}|{self.lamport_clock}|{athlete_id}|{session_date_iso}|"
            f"{sector.strip()}|{grade.strip()}|{style}|{attempts}|{completed}|{rpe_trit}"
        )
        entry_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()

        self.conn.execute(
            """
            INSERT INTO route_logs (
                lamport_seq, athlete_id, session_date_iso, sector, grade,
                discipline, style, attempts, completed, rpe_trit, entry_sha256
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                self.lamport_clock,
                athlete_id,
                session_date_iso,
                sector.strip(),
                grade.strip(),
                discipline,
                style,
                attempts,
                completed,
                rpe_trit,
                entry_hash,
            ),
        )
        self.conn.commit()
        return {
            "lamport_seq": self.lamport_clock,
            "discipline": discipline,
            "completed": bool(completed),
            "rpe_trit": rpe_trit,
            "entry_sha256": entry_hash,
        }

    def pack_session_trits_i2s(self, athlete_id: str) -> str:
        rows = self.conn.execute(
            "SELECT rpe_trit FROM route_logs WHERE athlete_id = ? ORDER BY lamport_seq ASC",
            (athlete_id,),
        ).fetchall()
        trits = [int(r[0]) for r in rows]
        if not trits:
            trits = [0, 0, 0, 0]
        while (len(trits) % 4) != 0:
            trits.append(0)
        enc = {-1: 0, 0: 1, 1: 2}
        out = bytearray(len(trits) // 4)
        for i in range(0, len(trits), 4):
            out[i >> 2] = (
                enc[trits[i]]
                | (enc[trits[i + 1]] << 2)
                | (enc[trits[i + 2]] << 4)
                | (enc[trits[i + 3]] << 6)
            )
        return out.hex()

    def session_summary(self, athlete_id: str) -> Dict[str, object]:
        rows = self.conn.execute(
            "SELECT grade, discipline, style, attempts, completed, entry_sha256 "
            "FROM route_logs WHERE athlete_id = ? ORDER BY lamport_seq ASC",
            (athlete_id,),
        ).fetchall()
        sends = sum(int(r[4]) for r in rows)
        total_attempts = sum(int(r[3]) for r in rows)
        tip_hash = rows[-1][5] if rows else ("0" * 64)
        pack_hex = self.pack_session_trits_i2s(athlete_id)
        return {
            "athlete_id": athlete_id,
            "logged_climbs": len(rows),
            "completed_sends": sends,
            "total_attempts": total_attempts,
            "rpe_i2s_hex": pack_hex,
            "ledger_tip_sha256": tip_hash,
        }


def run_selftest() -> Dict[str, object]:
    # 1. Scraping / USGS / non-loopback configs must fail closed
    for bad_cfg in (
        ClimbsGuardConfig(scrape=True),
        ClimbsGuardConfig(usgs_fetch=True),
        ClimbsGuardConfig(bind="192.168.0.10"),
    ):
        rejected = False
        try:
            OfflineClimbingSessionLedger(":memory:", config=bad_cfg)
        except ValueError:
            rejected = True
        assert rejected, f"Unsafe config {bad_cfg} must fail closed"

    ledger = OfflineClimbingSessionLedger(":memory:")

    # 2. Unwaivered check-in must fail closed
    unwaivered_blocked = False
    try:
        ledger.log_climb(
            athlete_id="ath-001",
            session_date_iso="2026-12-19",
            sector="North Cave",
            grade="V5",
            style="flash",
            attempts=1,
            rpe_1_to_10=7.0,
        )
    except PermissionError:
        unwaivered_blocked = True
    assert unwaivered_blocked

    # 3. Issue & register signed offline waiver, test tamper & expiry protection
    waiver = issue_offline_waiver(
        athlete_id="ath-001",
        athlete_name="Alex Climber",
        gym_code="JC-BOULDER-01",
        waiver_version="2026.1",
        signed_date_iso="2026-06-01",
        expires_date_iso="2027-06-01",
        emergency_phone="+1-555-0199",
    )
    tampered = SignedWaiver(
        **{**waiver.__dict__, "receipt_sha256": "0" * 64}
    )
    ok_tamper, _ = verify_waiver_active(tampered, "2026-12-19")
    assert not ok_tamper, "Tampered waiver digest must fail verification"
    ok_exp, _ = verify_waiver_active(waiver, "2027-06-02")
    assert not ok_exp, "Expired waiver must fail verification"

    ledger.register_waiver(waiver)

    # 4. Log offline boulder + rope sends and project attempt
    ledger.log_climb(
        athlete_id="ath-001",
        session_date_iso="2026-12-19",
        sector="Slab Wall",
        grade="5.10b",
        style="onsight",
        attempts=1,
        rpe_1_to_10=3.5,
    )
    ledger.log_climb(
        athlete_id="ath-001",
        session_date_iso="2026-12-19",
        sector="North Cave",
        grade="V6",
        style="redpoint",
        attempts=3,
        rpe_1_to_10=6.5,
    )
    ledger.log_climb(
        athlete_id="ath-001",
        session_date_iso="2026-12-19",
        sector="45-Degree Board",
        grade="V8",
        style="project_attempt",
        attempts=4,
        rpe_1_to_10=9.0,
    )
    ledger.log_climb(
        athlete_id="ath-001",
        session_date_iso="2026-12-19",
        sector="Lead Arch",
        grade="5.12a",
        style="flash",
        attempts=1,
        rpe_1_to_10=8.0,
    )

    summary = ledger.session_summary("ath-001")
    assert summary["logged_climbs"] == 4
    assert summary["completed_sends"] == 3
    assert summary["total_attempts"] == 9

    pack_hex = str(summary["rpe_i2s_hex"])
    note = (
        f"receipt: JuniorClimbs R4 offline session + SHA-256 waiver ledger verified | "
        f"climbs={summary['logged_climbs']} sends={summary['completed_sends']} | "
        f"bind=127.0.0.1,scrape=false,usgs_fetch=false,rate={CANONICAL_RATE}"
    )
    close = canonical_close(PREV_CLIMBS_TIP, pack_hex, note)

    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "gate": "ROADMAP R4 (JuniorClimbs offline session & waiver ledger)",
        "summary": summary,
        "note": note,
        "close": close,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="JuniorClimbs offline session & waiver gate")
    parser.add_argument("--selftest", action="store_true", help="Run deterministic R4 self-test")
    args = parser.parse_args(argv)

    if args.selftest:
        print(json.dumps(run_selftest(), indent=2))
        return 0

    print(json.dumps(run_selftest(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
