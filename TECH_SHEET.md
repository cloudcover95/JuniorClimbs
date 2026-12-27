# JuniorClimbs — Tech Sheet
<!-- adroit-equal: MIT where LICENSE present; loopback-only; goldend-osai-omega/1 -->
| Field | Value |
|---|---|
| Slot / plane / role | 9 / notes / vertical |
| Pin / image | pin:live / full |
| Registry binding | `native/jhcore/climbs.py stonefield` |
| Protocol | `goldend-osai-omega/1` rate `0.05` bind `127.0.0.1` |
| Flags | mint/socket/fetch/model_pull/ue5_launch/ml_kem = false |
| Python files / test files | 119 / 7 |
| README bytes | 2093 |
| LICENSE file | present |
| Gaia modules | `gaia_bridge.py`, `core/gaia_threads.py`, `scripts/gaia_trit_prod.py`, `tests/test_gaia_threads.py`, `backend/routers/gaia.py` |

## Run / test (verified paths, not executed here)
- Entry candidates: `001_create_inital_tables.py`, `README.md`, `athletes.py`, `auth.py`, `bitnet_iot.py`, `conftest.py`, `database.py`, `env.py`, `lean_read.py`, `main.py`, `pos.py`, `practices.py`
- Tests: `test_pos.py`, `test_posGemini.py`, `tests/test_gaia_threads.py`, `tests/test_pos.py`, `tests/test_posGemini.py`, `tests/test_stonefield_engines.py`
- Test cmd: `python3 -m pytest -q` if pytest installed, else sandbox swarm plane vote.
- Serve: loopback only; never 0.0.0.0. Transient self-check, kill after.

## Honest labels
- Watts measured=false unless wall-measured on named host.
- I2_S internal gaia mapping (-1→10,0→00,+1→01 LSB-first); MS mapping only at GGUF/bitnetd export.
- No commits from automation; milestone pack/email deployment.
