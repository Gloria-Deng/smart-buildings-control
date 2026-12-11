"""Package a selected HVAC controller as a private Kaggle notebook."""

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


COMPETITION = "neurips-2026-smart-buildings"


def code_cell(source, cell_id):
    return {"cell_type": "code", "id": cell_id, "metadata": {}, "execution_count": None,
            "outputs": [], "source": source.splitlines(keepends=True)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("policy_class")
    parser.add_argument("output", type=Path)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--credit", default="")
    parser.add_argument("--settings", default="{}")
    args = parser.parse_args()

    setup = f'''from pathlib import Path
import os
import sys

roots = (
    Path(os.environ.get("SMART_BUILDINGS_DATA", "/kaggle/input/competitions/{COMPETITION}")),
    Path("/kaggle/input/{COMPETITION}"),
)
data_root = next(root for root in roots if (root / "kaggle_evaluation").is_dir())
sys.path[:0] = [str(data_root / "kaggle_evaluation"), str(data_root)]
'''
    settings = json.loads(args.settings)
    start = f'''from kaggle_evaluation import smart_buildings_inference_server


class SubmissionPolicy({args.policy_class}, smart_buildings_inference_server.Policy):
    def __init__(self, building_meta_data, action_spec):
        super().__init__(building_meta_data, action_spec, **{settings!r})


smart_buildings_inference_server.SmartBuildingsInferenceServer(SubmissionPolicy).run(
    competition_data_folder=str(data_root),
)
'''
    cells = [
        {"cell_type": "markdown", "id": "about", "metadata": {},
         "source": [f"# {args.title}\n", f"\n{args.credit}\n"]},
        code_cell(setup, "setup"),
        code_cell(args.source.read_text(encoding="utf-8-sig"), "controller"),
        code_cell(start, "serve"),
    ]
    notebook = {
        "cells": cells,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    metadata = {
        "id": f"{args.owner}/{args.slug}", "title": args.title, "code_file": "submission.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": False, "enable_tpu": False, "enable_internet": False,
        "competition_sources": [COMPETITION], "dataset_sources": [], "kernel_sources": [],
        "model_sources": [],
    }
    args.output.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output.with_suffix(".zip"), "w", ZIP_DEFLATED) as archive:
        for name, content in (("submission.ipynb", notebook), ("kernel-metadata.json", metadata)):
            path = args.output / name
            path.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            archive.write(path, path.name)


if __name__ == "__main__":
    main()
