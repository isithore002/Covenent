"""Summarize the signed Phase 2 workload transcript and optionally write its metrics."""

import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import median


def load_metrics(path):
    operations = defaultdict(list)
    totals = {}
    run = None
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("METRIC "):
            record = json.loads(line[len("METRIC "):])
            if record["result"] != "OK":
                raise ValueError("Measured workload contains an unsuccessful transaction")
            operations[record["operation"]].append(record)
            cycle = record["cycle"]
            totals[cycle] = totals.get(cycle, 0) + record["storage_delta_bytes"]
        elif line.startswith("WORKLOAD "):
            run = json.loads(line[len("WORKLOAD "):])
    expected = {"CreateRound", "Propose", "ExecuteProposal", "ArchiveRound"}
    if run is None or set(operations) != expected:
        raise ValueError("Workload is incomplete")
    cycles = list(range(1, run["cycles"] + 1))
    for rows in operations.values():
        if [row["cycle"] for row in rows] != cycles:
            raise ValueError("Missing or repeated operation in a workload cycle")
    return operations, totals, run


def p95(values):
    return sorted(values)[math.ceil(len(values) * 0.95) - 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--tsv", type=Path)
    args = parser.parse_args()
    operations, totals, run = load_metrics(args.transcript)
    metrics = []
    for name, rows in operations.items():
        times = [row["client_seconds"] for row in rows]
        gas = [row["gas_used"] for row in rows]
        storage = [row["storage_delta_bytes"] for row in rows]
        print(f"{name}: n={len(rows)}, gas min/median/max={min(gas)}/{median(gas)}/{max(gas)}, "
              f"storage min/max={min(storage)}/{max(storage)} B, "
              f"client median/p95/max={median(times):.3f}/{p95(times):.3f}/{max(times):.3f} s")
        metrics.extend(rows)
    print("Workload:", json.dumps(run, sort_keys=True))
    print(f"Cycle storage net min/max/total: {min(totals.values())}/{max(totals.values())}/{sum(totals.values())} B")
    if args.tsv:
        with args.tsv.open("x", encoding="utf8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(metrics[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(metrics, key=lambda row: row["height"]))


if __name__ == "__main__":
    main()
