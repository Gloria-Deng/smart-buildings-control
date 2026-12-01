"""Clean PID + worst-zone tracking + chilled-water reset controller for NeurIPS 2026 Smart Buildings."""

import os
import sys
from pathlib import Path
from typing import Any


def resolve_data_root(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit
    for candidate in (
        Path("/kaggle/input/competitions/neurips-2026-smart-buildings"),
        Path("/kaggle/input/neurips-2026-smart-buildings"),
        Path("data"),
    ):
        if candidate.is_dir():
            return candidate
    return Path("data")


def build_policy_class():
    from smart_buildings.baselines.pid_plus import PIDWaterResetPolicy

    class WaterResetPolicy(PIDWaterResetPolicy):
        """Baseline-calibrated PID water-reset controller holding derived comfort bands."""

        def __init__(self, building_meta_data: dict[str, Any], action_spec: Any):
            super().__init__(building_meta_data, action_spec)
            self.n_zones = len(building_meta_data.get("zone_temp_indices", []))

    return WaterResetPolicy


def run_server(data_dir: Path | None = None):
    root = resolve_data_root(data_dir)
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(root / "kaggle_evaluation"))
    from kaggle_evaluation import smart_buildings_inference_server

    policy_cls = build_policy_class()
    smart_buildings_inference_server.SmartBuildingsInferenceServer(policy_cls).run(
        competition_data_folder=str(root),
    )


if __name__ == "__main__":
    run_server()
