import argparse
import sys
from pathlib import Path

from planwake.errors import PlanwakeError
from planwake.workload import DEFAULT_WORKLOAD, load_workload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="planwake", description="Compare PostgreSQL lab runs")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="validate a reviewed workload without PostgreSQL")
    check.add_argument("--workload", type=Path, default=DEFAULT_WORKLOAD)
    args = parser.parse_args(argv)
    try:
        workload = load_workload(args.workload)
        print(f"{workload.name} | {len(workload.cases)} cases | {workload.fingerprint[:12]}")
    except PlanwakeError as exc:
        print(f"planwake: {exc}", file=sys.stderr)
        return 2
    return 0
