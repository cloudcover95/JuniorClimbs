# JuniorClimbs

**Open-Source, Edge-Native Local Management Software for Climbing Gyms with Spatial Kinematics & AI**  
Part of the [JuniorCloud LLC (`cloudcover95`)](https://github.com/cloudcover95) sovereign edge-compute ecosystem under umbrella hub [`JuniorHome`](https://github.com/cloudcover95/JuniorHome).

[![License: MIT](https://img.shields.io/badge/License-MIT-d4af37.svg)](LICENSE)
[![Stack](https://img.shields.io/badge/stack-Tauri%20%7C%20Rust%20%7C%20React%20%7C%20MLX-2b6cb0.svg)](#tech-stack)
[![Quantization](https://img.shields.io/badge/AI-BitNet%20b1.58%20Ternary-8b1d3b.svg)](#cognitive--spatial-intelligence)
[![Architecture](https://img.shields.io/badge/mode-Offline--First%20%7C%20127.0.0.1-1f8b4c.svg)](#ui-topology--gym-operations)
[![Zero-Trust](https://img.shields.io/badge/security-Zero--Trust%2002__Assets-c05621.svg)](#data-architecture--zero-trust-isolation)

> **Tags:** `local-first` · `edge-ai` · `apple-silicon` · `bitnet-b158` · `svd-manifold` · `lidar-parquet` · `tauri-pos` · `juniorhome-federation`

---

## Overview

`JuniorClimbs` is a sovereign, offline-first desktop application built for real climbing gym operations, enhanced with spatial and kinematic intelligence. Regular staff operate through a low-latency dark-mode desktop GUI (`127.0.0.1:8000`) while only the optional member-facing portal is web-based for integration with an existing gym website. No mandatory cloud tenant, no third-party SaaS lock-in, and full local persistence by default.

---

## Architecture

```mermaid
graph LR
    subgraph Sensors["Edge Sensing & Wall Alignment"]
        LIDAR["iPad Pro LiDAR / SfM<br/>(JuniorOmega)"]
        OPT["ArUco / AprilTag & Cameras<br/>+ RFID Arrays"]
        HMI["crispy-mouse<br/>(Sov.PIO Kinematic Input)"]
    end

    subgraph Bridge["Zero-Trust Data Lake (02_Assets/climbs)"]
        PQ["Direct .parquet / mmap Buffer<br/>(Zero JSON IPC Bottleneck)"]
    end

    subgraph Compute["Python + MLX Spatial & AI Core"]
        SVD["SpatialTernaryAutomata<br/>SVD Manifold (A = UΣVᵀ)"]
        BN["BitNet b1.58 Ternary Layer<br/>AbsMean γ · Neural Engine Routing"]
        OBS["Obsidian Knowledge Graph<br/>& Gaia Telemetry Export"]
    end

    subgraph Desktop["Tauri Desktop GUI (Rust + React/TS · localhost:8000)"]
        DASH["Operational Dashboard<br/>Revenue · Roster · BitNet Node"]
        POS["Edge POS & Settlement<br/>Cash · Card · Member · Brave Wallet"]
        ATH["Athletes & Waivers<br/>CRUD · Safety Zones · Scheduling"]
        VIZ["Three.js 3D Topo-Mapping<br/>Quantized Wall & Route View"]
    end

    LIDAR --> PQ
    OPT --> PQ
    HMI --> BN
    PQ --> SVD
    SVD --> BN
    BN --> VIZ
    BN --> DASH
    BN --> OBS
    Desktop <-->|"127.0.0.1 Loopback"| Compute
    Compute <-->|"Gaia Port / Telemetry"| JH["JuniorHome · JuniorCoach · JuniorQuant"]
Core FeaturesSpatial & Kinematic IntelligenceSpatialTernaryAutomata (core/spatial_automata.py): Polls high-density LiDAR and point-cloud scans directly from .parquet buffers, applies localized Singular Value Decomposition ($A = U \Sigma V^T$) for manifold compression, and maps dominant topological hold features via ternary absolute mean scaling ($\gamma$) into 1.58-bit logic ($\{-1, 0, 1\}$) for hold analysis and movement tracking.3D Topo-Mapping: React/Three.js visualizer rendering quantized hold limits and aligned wall transforms.Hybrid Wall-Pose Alignment (Planned/Staged): Pairs millimeter-accurate ArUco/AprilTag fiducial pose detection with dense JuniorOmega LiDAR geometry for projection mapping and AR route overlays.UI Topology & Gym OperationsBuilt on a high-contrast dark-mode (bg-zinc-950) React/Tauri frontend targeting localhost:8000 for terminal-less front-desk speed:Operational ModeRoute / StateCapabilitiesOperational DashboardactiveTab === 'dashboard'Intraday POS revenue aggregation, active athlete roster count, and live BitNet Inference Node status confirming RFID array and multi-optical camera streams.POS & Settlement EngineactiveTab === 'pos'Quick-preset SKU grid (day passes, gear/hardware) with synced edge stock counts, volatile cart ledger, failsafe UUID transaction primary keys, and multi-protocol settlement (Cash, Card, Member account, plus optional Brave Wallet Web3 capture for crypto_tx_hash and crypto_wallet_address).Athletes & Gym OpsactiveTab === 'athletes'Member check-in with search, expiry warnings, and digital waiver enforcement; roster CRUD (POST /api/athletes for Name, Team/Squad, Age); safety zone management; employee schedule viewing; and events/sponsorships.Cognitive & AI LayerBitNet b1.58 Quantization: Eliminates floating-point matrix bottlenecks on Apple Silicon by routing compressed spatial states through BitNet-mlx ternary weights.Adaptive Signals & Routing: Supports plasticity training signals and Neural Engine / Metal routing for low-power edge inference inside a <45 W thermal envelope.Data Architecture & Zero-Trust IsolationDiscrete Directory Isolation: Strict Zero-Trust boundaries isolating 01_Legal and 02_Assets (with 02_Assets/climbs scoped for spatial buffers) and terminating unauthorized directory traversal attempts across macOS, Linux, and Windows path separators.High-Density Storage & Automation: PyArrow/Parquet data lakes paired with TOML-driven configuration (engine_profile.toml).Obsidian Knowledge Graph Export: Exports structured Markdown telemetry with cross-domain links connecting member behavior, climbing kinematics, and broader ecosystem regimes.New in This Update (Ecosystem Sandbox Correction)Sandbox emulation on Apple Silicon (M4, MPS/Metal, Tauri Rust bridge) surfaced two root node failures that have been resolved in this architecture update:ModuleRoot Node FailureResolution ImplementedTauri-Bridge (Rust → Python IPC)Transporting raw LiDAR point clouds via Tauri IPC JSON serialization caused latency bottlenecks and sequence dimension errors.Terminated IPC JSON routing for spatial meshes; Rust backend flushes raw spatial arrays directly to .parquet / mmap streams inside 02_Assets/climbs.SpatialAutomata (MLX Compute)Feeding uncompressed $X, Y, Z$ meshes directly into BitNet-mlx 1.58b logic exceeded M4 L2 cache limits and triggered Metal Buffer OOM.Python mlx.core engine polls the .parquet buffer and runs localized SVD manifold compression ($A = U \Sigma V^T$) prior to $\gamma$-scaled ternary quantization.These fixes prevent Metal OOM on high-density gym scans and unlock autonomous spatial updates plus upcoming kinematic dampening integration with crispy-mouse.Ecosystem IntegrationRepositoryRole with JuniorClimbsJuniorHomeCentral 45W local-first orchestrator and Gaia telemetry hub (pin-driven registry slot #11, notes plane).BitNet-mlxNative Apple Silicon 1.58-bit ternary quantization and inference core.JuniorOmegaiPad Pro LiDAR / TrueDepth spatial sensor ingestion feeding dense gym geometry.JuniorCoachAthlete tracking, practice planning, and performance coaching consuming JuniorClimbs movement analysis.crispy-mouseSovereign PIO (Pneumatic-Inertial-Optical) biometric/input layer and kinematic dampening overlay.Tech StackDesktop & UI: Tauri (Rust backend) + TypeScript / React + Three.js (bg-zinc-950 local GUI at 127.0.0.1:8000)Spatial & AI Compute: Python 3.11+ with mlx.core (Apple Silicon Metal/MPS) and vectorized NumPy fallbacksData & Config: PyArrow / Apache Parquet lakes, memory-mapped I/O (mmap), TOML (engine_profile.toml)Security & Governance: Zero-Trust discrete directory isolation (01_Legal vs. 02_Assets), offline-first UUID ledgersGetting StartedInspect the new spatial manifold module in core/spatial_automata.py and run the test pipeline to validate .parquet ingestion, SVD compression, and ternary quantization locally:Bash# 1. Activate local environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Validate SpatialTernaryAutomata pipeline (Parquet -> SVD -> 1.58b)
python3 core/spatial_automata.py

# 3. Launch local backend & Tauri desktop frontend (localhost:8000)
# Full frontend/backend setup in previous repository docs remains valid.
RoadmapPhase 1: Cross-Platform Build Hardening[ ] Complete Tauri pipeline decoupling via mmap / fast-binary .parquet reads to eliminate Windows (WebView2) vs. Linux (WebKitGtk) IPC discrepancies.[ ] Standardize dual-OS toolchains: Windows MSVC/LLVM builds (validated in Windows Sandbox) and deterministic Linux GCC/Clang (-march=native) builds.[ ] Automated vectorized parity tests confirming NumPy SVD outputs on Windows/Linux match M4 mlx.core tensors within $\pm 10^{-7}$ variance.Phase 2: Live IRL Gym Infrastructure & Spatial Alignment[ ] Add ArUco / AprilTag rigid wall-pose endpoint (POST /api/v1/spatial/detect-wall-pose) and fuse rigid poses with JuniorOmega LiDAR scans in the Three.js viewer.[ ] Automated file watchers for iPad Pro LiDAR / SfM gym scans with hard input-density OOM guards.[ ] Local-network fleet orchestration (engine_profile.toml) over Starlink/Slate AX subnets so Linux/Windows tablets offload heavy quantization to a proximal M4 node (with air-gapped vectorized fallback).Phase 3: Ecosystem Convergence & Hardware Scaling[ ] Integrate crispy-mouse for real-time kinematic dampening overlay and biometric input fusion.[ ] Autonomous agent loops for unsupervised gym geometry and route-set updates.[ ] Cross-repo inference applying spatial manifold methods to JuniorQuant telemetry.[ ] M5 / Ultra / Apple Neural Engine (ANE) optimization via updated hardware backends.LicenseMIT License — Local. Sovereign. Intelligent.
---

**Integrated Context from Your Workspace Sources**
* Added concrete UI topology (`localhost:8000`, `bg-zinc-950`, `dashboard`/`pos`/`athletes` tabs, Brave Wallet settlement fields, UUID ledger, RFID/optical BitNet node status, and front-desk vs. member-portal split) alongside the full gym ops feature set.
* Expanded the Ecosystem Sandbox Correction into a structured fault/resolution table detailing the `02_Assets/climbs` `.parquet`/`mmap` handoff, M4 L2 cache / Metal Buffer OOM fix, and $\gamma$-scaled ternary quantization after SVD ($A = U \Sigma V^T$).
* Added a Mermaid architecture diagram, an ecosystem integration matrix (`JuniorHome`, `BitNet-mlx`, `JuniorOmega`, `JuniorCoach`, `crispy-mouse`), and the phased IRL Live Beta roadmap covering Windows/Linux build hardening, $\pm 10^{-7}$ NumPy/MLX SVD parity, ArUco/AprilTag wall-pose fusion, and Starlink/Slate AX M4 fleet offloading[cite: 1, 2, 3, 4, 6, 17, 19].

# JuniorClimbs

**Open-Source, Edge-Native Local Management Software for Climbing Gyms with Spatial Kinematics & AI**

JuniorClimbs is a sovereign, offline-first desktop application for climbing gyms, now enhanced with advanced spatial/kinematic intelligence. Part of the JuniorCloudllc ecosystem for edge-native sovereign compute.

## Core Features

- **Spatial & Kinematic Intelligence**: New `SpatialTernaryAutomata` module ingests LiDAR/point-cloud scans via Parquet, applies SVD manifold compression ($A = U \Sigma V^T$), and maps to 1.58b ternary logic for topological hold analysis and movement tracking.
- **Point of Sale (POS)**, Member Management, Digital Waivers, Safety Zones, Employee Scheduling, Events (as before).
- **Cognitive/AI Layer**: BitNet ternary quantization, plasticity training signals, Neural Engine routing for power-efficient inference.
- **Data Architecture**: Strict Zero-Trust (02_Assets isolation), high-density Parquet lakes, TOML-driven automation, Obsidian knowledge graph export with cross-domain links (member behavior ↔ market regimes / climbing kinematics).

## New in This Update (Ecosystem Sandbox Correction)

- Root node failures in Tauri IPC and raw mesh processing resolved by direct Parquet ingestion + SVD compression before ternary quantization.
- Prevents Metal OOM on high-density spatial data.
- Enables autonomous spatial updates and kinematic dampening integration (future merge with crispy-mouse).

## Tech Stack

- Tauri (Rust + TS/React)
- Python + mlx.core for spatial automata and AI
- PyArrow/Parquet for data lakes
- Zero-trust isolation (01_Legal vs 02_Assets)

## Getting Started

See core/spatial_automata.py for the new module. Run the test pipeline to validate.

Full setup in previous README sections remains valid.

## Roadmap

- Integrate with crispy-mouse for kinematic dampening overlay
- Autonomous agent loops for unsupervised gym geometry updates
- Cross-repo inference (apply spatial methods to JuniorQuant telemetry)
- M5/Ultra/ANE optimization via new hardware backend

MIT License. Local. Sovereign. Intelligent.
