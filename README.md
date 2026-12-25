<p align="right">
  <a href="README_zh.md">
    <img src="https://img.shields.io/badge/Language-%E4%B8%AD%E6%96%87-blue?style=for-the-badge" alt="Switch to Chinese">
  </a>
</p>

# NeurIPS 2026 Smart Buildings — HVAC Sequential Control & Heat-Balance Dispatch

An independent engineering solution for the **NeurIPS 2026 Smart Buildings Control Competition**. For the closed-loop multi-zone commercial building control task—issuing fan speed, supply air temperature differential, static pressure, outside/return air damper ratio, hot water temperature, and terminal VAV damper/reheat commands every 5 minutes—we design an online heat-balance identification and discrete-regime enumeration dispatch controller (`HeatBalanceDispatchPolicy`) from first-principles thermodynamics.

---

## Key Results & Generalization Validation

| Policy Version | Public LB Loss (Lower is Better) | Cross-Climate / Building Validation |
|---|---|---|
| **`policy_v2b` (Sub `59529558`, 2026-12-08)** | **0.00948** | Zero conservative margin boundary tuning (`BASE_MARGIN = 0.0`), further reducing loss by 0.5% over `v2` |
| **`policy_v2` (Sub `59374750` / `59443956`)** | **0.00953** | Mean **0.00669** across 30 training scenarios; mean **0.00877** across 16 held-out weather scenarios |
| **4 Unseen Custom Building Generalization Scenarios** | — | Mean **0.01590** over 8,640 steps across four unseen building layouts with zero blowups, outperforming the official PID baseline (0.0564) |

---

## Original Three-Layer Physics Dispatch Architecture (`src/policy_v2b.py`, `src/policy_v2.py`)

1. **Per-Zone Online Heat-Balance Identification (`ZoneObserver`)**:
   - Updates a single-zone heat-balance model online at every control step from physical thermal capacitance, envelope thermal coupling, and estimated internal occupant heat gain, bridging one-step observation delay to accurately predict next-step temperature response.
2. **Per-AHU Closed-Form Discrete-Regime Optimization (`Dispatch`)**:
   - Converts electricity consumption and carbon emissions into unified gas-equivalent watt weights (`ELECTRIC_WEIGHT = 1.9`); enumerates AHU operating modes (off / combinations of static pressure, supply setpoint, and return air ratio), solves per-zone damper and terminal reheat valve minimum cost in closed form, and globally selects the lowest total-cost operating point.
3. **Occupancy Decay Sensing & Comfort Deadband Release (`OccupancySense`)**:
   - Dynamically tracks occupancy changes and attributes them to zones exhibiting single-occupant step temperature responses, decisively shutting down equipment during unoccupied periods to exploit zero-comfort-penalty windows.
4. **Automated Offline Evaluation & Private Notebook Packager (`src/evaluate_policy.py`, `src/package_submission.py`)**:
   - Supports automated offline-notebook builds (`submission.parquet`) without internet access and parallel multi-climate closed-loop simulation benchmarking.

---

## Repository Structure

```text
smart-buildings-control/
├── src/
│   ├── policy_v2b.py          # 0.00948 best heat-balance discrete dispatch controller (BASE_MARGIN=0.0)
│   ├── policy_v2.py           # 0.00953 baseline online heat-balance & AHU regime enumeration policy
│   ├── policy.py              # PID + worst-zone chilled-water reset reference wrapper
│   ├── evaluate_policy.py     # Multi-climate / multi-building closed-loop parallel evaluation harness
│   ├── package_submission.py  # Standalone dependency-free evaluation notebook packager
│   └── make_submission_nb.py  # Base inference notebook generator
├── requirements.txt
└── LICENSE
```

---

## Quick Start

```bash
pip install -r requirements.txt
python src/evaluate_policy.py --help
python src/package_submission.py src/policy_v2b.py HeatBalanceDispatchPolicy submission_pkg --owner local --slug sb-dispatch --title "Heat Balance Dispatch v2b"
```
