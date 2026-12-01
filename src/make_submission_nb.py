"""Build the Smart Buildings submission notebook + kernel metadata."""
import json, os

OUT = "submission"
os.makedirs(OUT, exist_ok=True)

cells = []

cells.append({
    "cell_type": "markdown", "metadata": {},
    "source": [
        "# Smart Buildings: PID + water-reset controller\n",
        "\n",
        "Uses the strongest baseline shipped with the competition kit (`PIDWaterResetPolicy`: PID -> worst-zone tracking -> economizer -> proportional reheat -> chilled-water reset) and serves it through the official inference server.\n"
    ]
})

code0 = '''import os, sys

CANDIDATES = [
    '/kaggle/input/competitions/neurips-2026-smart-buildings',
    '/kaggle/input/neurips-2026-smart-buildings',
]
DATA = next((p for p in CANDIDATES if os.path.isdir(p)), CANDIDATES[0])
sys.path.insert(0, DATA)
sys.path.insert(0, os.path.join(DATA, 'kaggle_evaluation'))

import numpy as np
from kaggle_evaluation import smart_buildings_inference_server
from smart_buildings.baselines.pid_plus import PIDWaterResetPolicy


class WaterResetPolicy(PIDWaterResetPolicy):
    """Only knob changed: hold the zone bands the baseline already derives."""

    def __init__(self, building_meta_data, action_spec):
        super().__init__(building_meta_data, action_spec)
        print('zones:', len(building_meta_data['zone_temp_indices']), flush=True)


smart_buildings_inference_server.SmartBuildingsInferenceServer(WaterResetPolicy).run(
    competition_data_folder=DATA,
)
'''
cells.append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": code0})

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open(os.path.join(OUT, "submission.ipynb"), "w", encoding="utf-8"), indent=1)

meta = {
    "id": "local/smart-buildings-pid-water-reset",
    "title": "Smart Buildings PID Water Reset",
    "code_file": "submission.ipynb",
    "language": "python",
    "kernel_type": "notebook",
    "is_private": True,
    "enable_gpu": False,
    "enable_tpu": False,
    "enable_internet": False,
    "keywords": [],
    "dataset_sources": [],
    "kernel_sources": [],
    "competition_sources": ["neurips-2026-smart-buildings"],
    "model_sources": [],
}
json.dump(meta, open(os.path.join(OUT, "kernel-metadata.json"), "w", encoding="utf-8"), indent=1)
print("written", OUT)
