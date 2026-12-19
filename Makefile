# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# JuniorClimbs Offline-First Local Gate (127.0.0.1 only, scrape=false, usgs_fetch=false).

PYTHON ?= python3

.PHONY: gate offline-gate

offline-gate:
	$(PYTHON) backend/offline_session_gate.py --selftest

gate: offline-gate
