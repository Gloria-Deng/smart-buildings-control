"""Evaluate one policy across held-out climate scenarios."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import chdir
import argparse
import csv
import importlib.util
import os
from pathlib import Path
import statistics
import sys
import time


def run(task):
    root, scenario, label, source, name, settings, max_steps = task
    import numpy as np
    from smart_buildings import evaluate

    if label == "pid":
        policy_class = evaluate.PIDWaterResetPolicy
    else:
        spec = importlib.util.spec_from_file_location("controller", source)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        policy_class = getattr(module, name)

    started = time.monotonic()
    with chdir(root):
        env = evaluate.load_hybrid_environment(scenario / "config.gin")
        env.metrics_path = None
        metadata = evaluate.create_building_meta_data(env, scenario)
        obs, _ = env.reset()
        policy = policy_class(metadata, env.action_spec(), **settings)
        score = 0.0
        occupied_score = 0.0
        occupied = 0
        occ_idx = metadata["observation_field_names"].index("num_occupants")
        for step in range(1, max_steps + 1):
            action = policy.get_action(obs)
            obs, reward, terminated, truncated, _ = env.step(action)
            if not np.isfinite(reward):
                raise ValueError(f"{label} {scenario} step {step}: {reward}")
            score -= reward
            if obs[occ_idx] > 0:
                occupied += 1
                occupied_score -= reward
            if terminated or truncated:
                break
        env.close()
    return (label, scenario.parent.name, scenario.name, step, score / step,
            occupied, occupied_score / step, time.monotonic() - started)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("current"))
    parser.add_argument("--scenarios", default="training_scenarios")
    parser.add_argument("--subset", choices=("pilot", "screen", "confirmation", "full"), default="full")
    parser.add_argument("--steps", type=int, default=9000)
    parser.add_argument("--weather", action="append", help="Only evaluate the named weather strip")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("policy", nargs="+", help="pid or label:path:class[:key=value,...]")
    args = parser.parse_args()

    root = args.root.resolve()
    sys.path.insert(0, str(root))
    import yaml
    from smart_buildings import evaluate

    print(f"Simulator: {evaluate.__file__}", flush=True)
    directory = root / "smart_buildings"
    if args.scenarios == "training_scenarios":
        pairs = yaml.safe_load((directory / "training_set.yaml").read_text())["scenarios"]
        if args.subset != "full":
            offsets = {"pilot": (0,), "screen": (0, 2), "confirmation": (1, 3, 4)}[args.subset]
            pairs = [pair for index, pair in enumerate(pairs) if (index % 5 - index // 5) % 5 in offsets]
        paths = [directory / args.scenarios / pair["building"] / pair["weather"] for pair in pairs]
    else:
        paths = [p.parent for p in sorted((directory / args.scenarios).glob("*/*/config.gin"))]
    if args.weather:
        paths = [path for path in paths if path.name in args.weather]

    policies = []
    for item in args.policy:
        if item == "pid":
            policies.append((item, None, None, {}))
            continue
        label, path, name, *options = item.split(":", 3)
        settings = dict(option.split("=") for option in options[0].split(",")) if options else {}
        policies.append((label, Path(path).resolve(), name, {k: float(v) for k, v in settings.items()}))

    tasks = [(root, path, *policy, args.steps) for path in paths for policy in policies]
    workers = min(len(tasks), int(os.environ.get("SLURM_CPUS_PER_TASK", "1")))
    totals = {label: [] for label, *_ in policies}
    print(f"{len(tasks)} scenarios and policies on {workers} CPUs", flush=True)
    with args.output.open("w", newline="") as output, ProcessPoolExecutor(workers) as pool:
        writer = csv.writer(output)
        writer.writerow(("policy", "building", "weather", "steps", "loss", "occupied_steps",
                         "occupied_loss", "seconds"))
        pending = {pool.submit(run, task): task for task in tasks}
        failed = False
        for future in as_completed(pending):
            try:
                row = future.result()
            except Exception as exc:
                print(f"ERROR: {pending[future][1:3]} {exc!r}", flush=True)
                failed = True
                continue
            writer.writerow(row)
            output.flush()
            totals[row[0]].append(row[4])
            print(f"{row[0]:20} {row[1]}/{row[2]}  {row[4]:.7f}  {row[-1]:.1f}s", flush=True)
        for label, losses in totals.items():
            if losses:
                print(f"{label:20} {len(losses)}/{len(paths)} mean {statistics.mean(losses):.7f}", flush=True)
        if failed:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
