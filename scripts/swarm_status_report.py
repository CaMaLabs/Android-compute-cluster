#!/usr/bin/env python3
"""Read-only research status report from owner-exported Compute Swarm JSON.

No network, task submission, secrets, or executable inputs. Linux memory is
reported as available, not merely free. Missing measurements remain unknown.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil


def summarize(document):
    items = document.get("experiments", [document])
    if not isinstance(items, list):
        raise ValueError("experiments must be a list")
    result = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("experiment must be an object")
        counts = {}
        for key in ("units", "queued", "leased", "done", "failed"):
            n = item.get(key)
            if type(n) is not int or n < 0:
                raise ValueError(f"invalid experiment count: {key}")
            counts[key] = n
        total = counts["units"]
        accounted = sum(counts[k] for k in ("queued", "leased", "done", "failed"))
        if accounted != total:
            state = "inconsistent_counts"
        elif not total:
            state = "empty"
        elif counts["queued"] or counts["leased"]:
            state = "in_progress"
        elif counts["failed"]:
            state = "completed_with_failures"
        else:
            state = "completed"
        result.append({
            "experiment_id": item.get("experiment_id"), "name": item.get("name"),
            **counts, "state": state,
            "success_percent": 100 * counts["done"] / total if total else None,
            "terminal_percent": 100 * (counts["done"] + counts["failed"]) / total if total else None,
            "worker_throughput": item.get("worker_throughput"),
        })
    return result


def resources(directory):
    usage = shutil.disk_usage(directory)
    memory = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, value = line.partition(":")
            if key in ("MemTotal", "MemAvailable"):
                memory[key] = int(value.split()[0]) * 1024
    except (OSError, ValueError, IndexError):
        memory = {}
    try:
        load = list(os.getloadavg())
    except (OSError, AttributeError):
        load = None
    return {
        "cpu_logical_count": os.cpu_count(),
        "load_1_5_15": load,
        "memory_total_bytes": memory.get("MemTotal"),
        "memory_available_bytes": memory.get("MemAvailable"),
        "disk_total_bytes": usage.total,
        "disk_available_bytes": usage.free,
        "disk_directory": str(Path(directory).resolve()),
        "gpu_metrics": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Saved experiment JSON response")
    parser.add_argument("--storage", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        document = json.loads(args.snapshot.read_text())
        if not isinstance(document, dict):
            raise ValueError("snapshot must be a JSON object")
        report = {
            "report_generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "experiment_source": "exported snapshot; not live",
            "resource_source": "local host running this report",
            "experiments": summarize(document),
            "resources": resources(args.storage),
        }
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"report error: {exc}\n")


if __name__ == "__main__":
    main()
