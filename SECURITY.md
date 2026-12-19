# Security Policy — JuniorClimbs (`cloudcover95`)

## Local-First & Privacy Invariants
- **Loopback Only:** Local backend development binds exclusively to `127.0.0.1` (`backend/main.py`).
- **Zero External Scraping:** `scrape: false` and `usgs_fetch: false` are enforced fail-closed; Mountain Project or private-land scraping is prohibited.
- **Waiver & PII Protection:** Athlete emergency contacts are hashed with SHA-256 inside offline waiver receipts; raw PII and facility databases must never be committed to Git.

## Verification
```bash
make gate
```
